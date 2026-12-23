import json
import multiprocessing
import os
import re
import shutil
import socket
import threading
import time
from collections.abc import Callable
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

import pytest
import torch

import app
from config import BYTES_PER_MIB, DEFAULT_JOB_CONFIG, JobConfig
from tests import analysis_doubles as doubles
from tests.api_harness import (
    TERMINAL_TYPES,
    ApiHarness,
    open_upload,
    read_events,
    wait_until,
)
from tests.video_factory import paint_textured_walker, write_video
from workspace import Workspace

MakeApi = Callable[..., ApiHarness]
ReadLogs = Callable[[], list[dict[str, object]]]
QUICK = JobConfig(
    cancel_grace_s=1,
    cleanup_deadline_s=5,
    heartbeat_interval_s=0.2,
    cleanup_attempts=2,
    cleanup_retry_delay_s=0.01,
)
WERKZEUG_DISCARD_BYTES = 10_000_000


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def assert_error(response: object, status: int, code: str) -> None:
    assert response.status_code == status
    assert response.mimetype == "application/json"
    assert response.headers["Cache-Control"] == "no-store"
    assert set(response.json) == {"code", "message"}
    assert response.json["code"] == code
    assert response.json["message"]


def has_stored_upload(api: ApiHarness) -> bool:
    return any(path.stat().st_size for path in api.temp_root.glob("*/job-*/video"))


def assert_stopped_and_cleaned(api: ApiHarness) -> None:
    assert multiprocessing.active_children() == []
    assert api.job_directories() == []
    api.reserve()


def wait_for_progress(response: object) -> dict[str, object]:
    for line in response.iter_encoded():
        event = json.loads(line)
        if event["type"] == "progress" and event["completed_pairs"]:
            return event
    raise AssertionError("串流結束前沒有收到分析進度")


def test_reserving_returns_the_job_and_its_limits(make_api: MakeApi) -> None:
    response = make_api().request("POST", "/api/jobs")

    assert response.status_code == 201
    assert response.headers["Cache-Control"] == "no-store"
    assert set(response.json) == {"job_id", "device", "limits"}
    assert response.json["device"] in {"cpu", "cuda"}
    assert response.json["limits"] == {
        "max_upload_bytes": 209_715_200,
        "max_duration_s": 120,
        "min_frame_count": 17,
        "reservation_timeout_s": 60,
    }


def test_every_reservation_gets_a_different_long_id(make_api: MakeApi) -> None:
    api = make_api()
    job_ids = set()
    for _ in range(5):
        job_ids.add(job_id := api.reserve())
        api.cancel(job_id)

    assert len(job_ids) == 5
    assert min(map(len, job_ids)) >= 32


def test_second_reservation_is_busy(make_api: MakeApi) -> None:
    api = make_api()
    api.reserve()

    assert_error(api.request("POST", "/api/jobs"), 409, "JOB_BUSY")


def test_missing_model_rejects_reservation_without_taking_the_slot(
    make_api: MakeApi, monkeypatch: pytest.MonkeyPatch
) -> None:
    api = make_api()
    with monkeypatch.context() as patch:
        patch.setattr(app, "is_raft_cache_ready", lambda: False)
        assert_error(api.request("POST", "/api/jobs"), 503, "MODEL_NOT_READY")

    api.reserve()


def test_cancelling_a_reservation_frees_the_slot_and_can_be_repeated(make_api: MakeApi) -> None:
    api = make_api()
    job_id = api.reserve()

    responses = [api.cancel(job_id), api.cancel(job_id)]

    assert [response.status_code for response in responses] == [204, 204]
    assert [response.data for response in responses] == [b"", b""]
    assert {response.headers["Cache-Control"] for response in responses} == {"no-store"}
    api.reserve()


def test_reservation_is_released_after_the_timeout(make_api: MakeApi, video: bytes) -> None:
    clock = FakeClock()
    api = make_api(clock=clock)
    job_id = api.reserve()

    clock.now += DEFAULT_JOB_CONFIG.reservation_timeout_s - 1
    assert_error(api.request("POST", "/api/jobs"), 409, "JOB_BUSY")
    clock.now += 1

    assert_error(api.upload(job_id, video), 404, "JOB_NOT_FOUND")
    assert_error(api.cancel(job_id), 404, "JOB_NOT_FOUND")
    api.reserve()


def test_finished_job_is_forgotten_after_the_retention_time(make_api: MakeApi) -> None:
    clock = FakeClock()
    api = make_api(clock=clock)
    job_id = api.reserve()
    api.cancel(job_id)

    clock.now += DEFAULT_JOB_CONFIG.terminal_retention_s - 1
    assert api.cancel(job_id).status_code == 204
    clock.now += 1

    assert_error(api.cancel(job_id), 404, "JOB_NOT_FOUND")


def test_unknown_job_is_not_found(make_api: MakeApi, video: bytes) -> None:
    api = make_api()

    assert_error(api.upload("unknown", video), 404, "JOB_NOT_FOUND")
    assert_error(api.cancel("unknown"), 404, "JOB_NOT_FOUND")


@pytest.mark.parametrize(
    ("method", "path", "status", "code"),
    [
        ("GET", "/api/unknown", 404, "ROUTE_NOT_FOUND"),
        ("GET", "/api/", 404, "ROUTE_NOT_FOUND"),
        ("POST", "/api/jobs/", 404, "ROUTE_NOT_FOUND"),
        ("POST", "/api//jobs", 404, "ROUTE_NOT_FOUND"),
        ("GET", "/api/jobs", 405, "METHOD_NOT_ALLOWED"),
        ("OPTIONS", "/api/jobs", 405, "METHOD_NOT_ALLOWED"),
        ("GET", "/api/jobs/some-id", 405, "METHOD_NOT_ALLOWED"),
    ],
)
def test_unknown_routes_and_methods_return_the_error_object(
    make_api: MakeApi, method: str, path: str, status: int, code: str
) -> None:
    assert_error(make_api().request(method, path), status, code)


def test_unexpected_exception_returns_the_error_object_without_details(
    make_api: MakeApi, monkeypatch: pytest.MonkeyPatch, read_logs: ReadLogs
) -> None:
    def fail() -> bool:
        raise OSError(f"{doubles.SECRET} C:/private/path")

    api = make_api()
    monkeypatch.setattr(app, "is_raft_cache_ready", fail)

    response = api.request("POST", "/api/jobs")

    assert_error(response, 500, "INTERNAL_ERROR")
    logs = json.dumps(read_logs(), ensure_ascii=False)
    assert doubles.SECRET not in response.get_data(as_text=True) + logs
    assert "OSError" in logs


@pytest.mark.parametrize(
    "headers",
    [
        {"Origin": "http://example.com"},
        {"Origin": "http://localhost:9999"},
        {"Origin": "https://localhost"},
        {"Origin": "null"},
        {"Sec-Fetch-Site": "cross-site"},
        {"Sec-Fetch-Site": "same-site"},
        {"Host": "example.com", "Origin": "http://example.com"},
    ],
)
def test_cross_origin_requests_are_rejected_without_side_effects(
    make_api: MakeApi, headers: dict[str, str]
) -> None:
    api = make_api()

    assert_error(api.request("POST", "/api/jobs", headers=headers), 403, "CROSS_ORIGIN_FORBIDDEN")

    job_id = api.reserve()
    for method, path in [
        ("POST", f"/api/jobs/{job_id}/analyze"),
        ("DELETE", f"/api/jobs/{job_id}"),
    ]:
        assert_error(api.request(method, path, headers=headers), 403, "CROSS_ORIGIN_FORBIDDEN")
    assert api.request("POST", "/api/jobs").status_code == 409


@pytest.mark.parametrize("host", ["127.0.0.1:8765", "localhost:8765"])
def test_same_origin_requests_are_accepted(make_api: MakeApi, host: str) -> None:
    headers = {"Host": host, "Origin": f"http://{host}", "Sec-Fetch-Site": "same-origin"}

    assert make_api().request("POST", "/api/jobs", headers=headers).status_code == 201


def test_page_is_served_without_caching(make_api: MakeApi) -> None:
    response = make_api().request("GET", "/")

    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert response.headers["Cache-Control"] == "no-store"


def test_page_shows_the_configured_upload_limit(make_api: MakeApi) -> None:
    api = make_api(config=JobConfig(max_upload_bytes=5 * BYTES_PER_MIB))

    page = api.request("GET", "/").get_data(as_text=True)

    assert f'data-max-upload-bytes="{5 * BYTES_PER_MIB}"' in page
    assert "、5 MiB 以內、" in page


def test_oversized_upload_error_names_the_configured_limit(make_api: MakeApi) -> None:
    api = make_api(config=JobConfig(max_upload_bytes=BYTES_PER_MIB))

    declared = api.analyze(b"x" * (BYTES_PER_MIB + 1))
    streamed = upload_without_length(api, api.reserve(), ChunkedUpload(lambda count: None))

    for response in (declared, streamed):
        assert_error(response, 413, "FILE_TOO_LARGE")
        assert "超過 1 MiB" in response.json["message"]


def test_page_resources_are_all_served_locally(make_api: MakeApi) -> None:
    api = make_api()
    page = api.request("GET", "/").get_data(as_text=True)

    resources = re.findall(r'(?:src|href)="(?!data:)([^"]+)"', page)

    assert len(resources) == 3
    for resource in resources:
        assert resource.startswith("/static/")
        assert api.request("GET", resource).status_code == 200


def test_successful_stream_ends_with_one_result_after_the_files_are_gone(
    make_api: MakeApi, video: bytes
) -> None:
    api = make_api(analyze=doubles.succeed)
    job_id = api.reserve()

    response = api.upload(job_id, video)
    events = []
    for line in response.iter_encoded():
        events.append(json.loads(line))
        if events[-1]["type"] == "result":
            assert api.job_directories() == []
            assert api.cancel(job_id).status_code == 204
            api.reserve()

    assert response.status_code == 200
    assert response.mimetype == "application/x-ndjson"
    assert response.headers["Cache-Control"] == "no-store"
    assert [event["type"] for event in events if event["type"] in TERMINAL_TYPES] == ["result"]
    assert events[-1] == {"type": "result", "data": doubles.make_result_data()}


def test_stages_arrive_in_order_and_counts_never_go_back(make_api: MakeApi, video: bytes) -> None:
    events = read_events(make_api(analyze=doubles.succeed).analyze(video))

    progress = [event for event in events if event["type"] == "progress"]
    assert list(dict.fromkeys(event["stage"] for event in progress)) == [
        "validating",
        "preparing_model",
        "analysis",
        "summarizing",
        "cleaning",
    ]
    for key in ("completed_pairs", "elapsed_s"):
        values = [event[key] for event in progress]
        assert values == sorted(values)
    assert progress[-1]["completed_pairs"] == progress[-1]["total_pairs"] == doubles.PAIR_COUNT


def test_heartbeats_are_sent_while_the_analysis_is_silent(make_api: MakeApi, video: bytes) -> None:
    api = make_api(analyze=doubles.work_silently, config=QUICK)

    started = time.monotonic()
    events = read_events(api.analyze(video))
    elapsed_s = time.monotonic() - started

    heartbeats = events.count({"type": "heartbeat"})
    assert 5 <= heartbeats <= elapsed_s / QUICK.heartbeat_interval_s
    assert events[-1]["type"] == "result"


@pytest.mark.parametrize(
    ("analyze", "code"),
    [
        (doubles.fail_flow, "ANALYSIS_FAILED"),
        (doubles.lose_model, "MODEL_NOT_READY"),
        (doubles.run_out_of_memory, "INTERNAL_ERROR"),
        (doubles.reject_frame_rate, "VFR_UNSUPPORTED"),
        (doubles.crash, "INTERNAL_ERROR"),
        (doubles.return_nan, "INTERNAL_ERROR"),
    ],
)
def test_failed_analysis_ends_with_one_error_without_details(
    make_api: MakeApi,
    video: bytes,
    read_logs: ReadLogs,
    analyze: Callable,
    code: str,
) -> None:
    api = make_api(analyze=analyze)

    response = api.analyze(video)
    events = read_events(response)

    assert response.status_code == 200
    terminal = [event for event in events if event["type"] in TERMINAL_TYPES]
    assert terminal == [events[-1]]
    assert set(terminal[0]) == {"type", "code", "message"}
    assert terminal[0]["code"] == code
    output = json.dumps([events, read_logs()], ensure_ascii=False)
    assert doubles.SECRET not in output
    assert str(api.temp_root) not in output
    assert api.job_directories() == []
    api.reserve()


class ChunkedUpload:
    def __init__(self, on_read: Callable[[int], None] = lambda count: None) -> None:
        self.read_count = 0
        self.on_read = on_read

    def read(self, size: int = -1) -> bytes:
        self.read_count += 1
        self.on_read(self.read_count)
        return b"x" * size if self.read_count <= 100 else b""


def upload_without_length(api: ApiHarness, job_id: str, upload: ChunkedUpload) -> object:
    return api.upload(
        job_id, b"", environ_overrides={"wsgi.input": upload, "wsgi.input_terminated": True}
    )


def test_oversized_upload_without_a_length_is_never_stored_in_full(make_api: MakeApi) -> None:
    api = make_api(config=JobConfig(max_upload_bytes=3 * 1024 * 1024))
    stored_bytes = []

    def record_stored_size(count: int) -> None:
        stored_bytes.extend(path.stat().st_size for path in api.temp_root.glob("*/job-*/video"))

    response = upload_without_length(api, api.reserve(), ChunkedUpload(record_stored_size))

    assert_error(response, 413, "FILE_TOO_LARGE")
    assert 0 < max(stored_bytes) <= api.config.max_upload_bytes
    assert api.job_directories() == []
    api.reserve()


@pytest.mark.parametrize(
    ("body", "content_type", "status", "code"),
    [
        (b"x", "multipart/form-data; boundary=x", 415, "UNSUPPORTED_CONTENT_TYPE"),
        (b"x", None, 415, "UNSUPPORTED_CONTENT_TYPE"),
        (b"", "application/octet-stream", 400, "EMPTY_UPLOAD"),
        (bytes(range(256)) * 40, "application/octet-stream", 422, "DECODE_FAILED"),
    ],
)
def test_invalid_upload_is_rejected_and_releases_the_job(
    make_api: MakeApi, body: bytes, content_type: str | None, status: int, code: str
) -> None:
    api = make_api()

    response = api.upload(api.reserve(), body, content_type=content_type)

    assert_error(response, status, code)
    assert api.job_directories() == []
    api.reserve()


def test_mkv_is_rejected_before_the_stream_starts(make_api: MakeApi, mkv: bytes) -> None:
    api = make_api()

    assert_error(api.upload(api.reserve(), mkv), 415, "UNSUPPORTED_FORMAT")

    assert api.job_directories() == []


def test_uploading_twice_does_not_disturb_the_first_upload(make_api: MakeApi, video: bytes) -> None:
    api = make_api(analyze=doubles.run_until_cancelled)
    job_id = api.reserve()
    first = api.upload(job_id, video)
    wait_for_progress(first)

    assert_error(api.upload(job_id, video), 409, "JOB_ALREADY_STARTED")
    assert_error(api.request("POST", "/api/jobs"), 409, "JOB_BUSY")

    assert len(api.job_directories()) == 1
    assert api.cancel(job_id).status_code == 202
    assert read_events(first)[-1] == {"type": "cancelled"}


def test_cancelling_during_analysis_cleans_up_and_frees_the_slot(
    make_api: MakeApi, video: bytes
) -> None:
    api = make_api(analyze=doubles.run_until_cancelled)
    job_id = api.reserve()
    stream = api.upload(job_id, video)
    wait_for_progress(stream)

    responses = [api.cancel(job_id), api.cancel(job_id)]

    assert responses[0].status_code == 202
    assert responses[0].data == b""
    assert responses[0].headers["Cache-Control"] == "no-store"
    events = read_events(stream)
    assert [event["type"] for event in events if event["type"] in TERMINAL_TYPES] == ["cancelled"]
    assert api.cancel(job_id).status_code == 204
    assert_stopped_and_cleaned(api)


def test_cancelling_an_unresponsive_analysis_stops_it_after_the_grace_time(
    make_api: MakeApi, video: bytes
) -> None:
    api = make_api(analyze=doubles.ignore_cancellation, config=QUICK)
    job_id = api.reserve()
    stream = api.upload(job_id, video)
    wait_for_progress(stream)

    started = time.monotonic()
    assert api.cancel(job_id).status_code == 202
    assert time.monotonic() - started < QUICK.cancel_notice_s
    reader = threading.Thread(target=read_events, args=(stream,))
    reader.start()
    api.wait_until_cleaned(job_id, QUICK.cleanup_deadline_s)
    assert_stopped_and_cleaned(api)
    reader.join()

    assert time.monotonic() - started >= QUICK.cancel_grace_s


def test_cancelling_during_upload_ends_with_cancelled(make_api: MakeApi) -> None:
    api = make_api(analyze=doubles.succeed)
    job_id = api.reserve()
    statuses = []

    def cancel_on_third_read(count: int) -> None:
        if count == 3:
            assert len(api.job_directories()) == 1
            statuses.append(api.cancel(job_id).status_code)

    events = read_events(upload_without_length(api, job_id, ChunkedUpload(cancel_on_third_read)))

    assert statuses == [202]
    assert events[-1] == {"type": "cancelled"}
    assert api.cancel(job_id).status_code == 204
    assert api.job_directories() == []


def test_disconnect_during_upload_releases_the_job(make_api: MakeApi) -> None:
    def drop(count: int) -> None:
        if count == 3:
            raise ConnectionResetError

    api = make_api()
    upload_without_length(api, api.reserve(), ChunkedUpload(drop))

    assert api.job_directories() == []
    api.reserve()


def test_disconnect_that_closes_the_stream_cleans_up(make_api: MakeApi, video: bytes) -> None:
    without_fallback = replace(QUICK, max_missed_heartbeats=1000)
    api = make_api(analyze=doubles.run_until_cancelled, config=without_fallback)
    stream = api.analyze(video)
    wait_for_progress(stream)

    stream.close()

    wait_until(lambda: not api.job_directories(), 10)
    assert_stopped_and_cleaned(api)


def test_disconnect_is_assumed_after_three_missed_heartbeats(
    make_api: MakeApi, video: bytes
) -> None:
    api = make_api(analyze=doubles.run_until_cancelled, config=QUICK)
    stream = api.analyze(video)
    wait_for_progress(stream)
    stalled_at = time.monotonic()

    wait_until(lambda: not api.job_directories())

    assert time.monotonic() - stalled_at >= QUICK.disconnect_timeout_s
    api.reserve()


def send_slowly(connection: socket.socket, is_done: threading.Event) -> None:
    with suppress(OSError):
        while not is_done.wait(0.1):
            connection.sendall(b"x" * 100)


@pytest.mark.parametrize("is_still_sending", [False, True])
def test_cancelling_a_stalled_or_slow_upload_cleans_up_within_the_deadline(
    make_api: MakeApi, serve: Callable[[ApiHarness], int], is_still_sending: bool
) -> None:
    api = make_api(config=QUICK)
    job_id = api.reserve()
    is_done = threading.Event()
    with open_upload(serve(api), job_id, 50_000_000) as connection:
        connection.sendall(b"x" * 200_000)
        wait_until(lambda: has_stored_upload(api))
        if is_still_sending:
            threading.Thread(target=send_slowly, args=(connection, is_done)).start()
        try:
            assert api.cancel(job_id).status_code == 202
            api.wait_until_cleaned(job_id, QUICK.cleanup_deadline_s)
        finally:
            is_done.set()
        assert_stopped_and_cleaned(api)


def test_stalled_upload_that_nobody_cancels_is_released_after_the_timeout(
    make_api: MakeApi,
    serve: Callable[[ApiHarness], int],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(app.RequestHandler, "timeout", 0.5)
    api = make_api(config=QUICK)
    with open_upload(serve(api), api.reserve(), 50_000_000) as connection:
        connection.sendall(b"x" * 200_000)
        wait_until(lambda: has_stored_upload(api))

        wait_until(lambda: not api.job_directories(), 5)

        api.reserve()


def test_client_of_a_cancelled_stalled_upload_is_told_it_was_cancelled(
    make_api: MakeApi, serve: Callable[[ApiHarness], int]
) -> None:
    api = make_api(config=QUICK)
    job_id = api.reserve()
    with open_upload(serve(api), job_id, 50_000_000) as connection:
        connection.sendall(b"x" * 200_000)
        wait_until(lambda: has_stored_upload(api))
        api.cancel(job_id)
        response = b"".join(iter(lambda: connection.recv(4096), b""))

    assert response.startswith(b"HTTP/1.1 200 ")
    assert response.count(b'{"type":"cancelled"}\n') == 1


def test_closing_during_an_upload_leaves_nothing_behind(
    make_api: MakeApi, serve: Callable[[ApiHarness], int]
) -> None:
    api = make_api(config=QUICK)
    with open_upload(serve(api), api.reserve(), 50_000_000) as connection:
        connection.sendall(b"x" * 200_000)
        wait_until(lambda: has_stored_upload(api))

        api.jobs.close()

        assert list(api.temp_root.iterdir()) == []


def test_upload_for_an_unknown_job_is_rejected_without_being_read(make_api: MakeApi) -> None:
    upload = ChunkedUpload()

    assert_error(upload_without_length(make_api(), "unknown", upload), 404, "JOB_NOT_FOUND")

    assert upload.read_count == 0


def test_disconnect_of_a_real_connection_is_noticed_by_the_failed_write(
    make_api: MakeApi, video: bytes, serve: Callable[[ApiHarness], int]
) -> None:
    without_fallback = replace(QUICK, max_missed_heartbeats=1000)
    api = make_api(analyze=doubles.run_until_cancelled, config=without_fallback)
    port = serve(api)
    job_id = api.reserve()
    with open_upload(port, job_id, len(video)) as connection:
        connection.sendall(video)
        received = b""
        while b'"completed_pairs":1' not in received:
            received += connection.recv(4096)
        assert len(api.job_directories()) == 1

    wait_until(lambda: not api.job_directories(), 10)
    assert_stopped_and_cleaned(api)


def test_oversized_upload_over_a_real_connection_receives_the_reason(
    make_api: MakeApi, serve: Callable[[ApiHarness], int]
) -> None:
    api = make_api(config=JobConfig(max_upload_bytes=1024 * 1024))
    chunk = b"x" * WERKZEUG_DISCARD_BYTES
    chunk_count = 3
    with open_upload(serve(api), api.reserve(), len(chunk) * chunk_count) as connection:
        for _ in range(chunk_count):
            connection.sendall(chunk)
            time.sleep(0.2)
        response = b"".join(iter(lambda: connection.recv(4096), b""))

    assert response.startswith(b"HTTP/1.1 413 ")
    assert b'"FILE_TOO_LARGE"' in response
    api.reserve()


def test_failed_cleanup_replaces_the_result(
    make_api: MakeApi, video: bytes, monkeypatch: pytest.MonkeyPatch
) -> None:
    api = make_api(analyze=doubles.succeed, config=QUICK)
    job_id = api.reserve()
    with monkeypatch.context() as patch:
        doubles.block_removal(patch)
        events = read_events(api.upload(job_id, video))

    assert [event["type"] for event in events if event["type"] in TERMINAL_TYPES] == ["error"]
    assert events[-1]["code"] == "CLEANUP_FAILED"
    assert doubles.SECRET not in json.dumps(events)
    assert_error(api.cancel(job_id), 500, "CLEANUP_FAILED")
    api.reserve()


def test_failed_cleanup_replaces_an_upload_error(
    make_api: MakeApi, monkeypatch: pytest.MonkeyPatch
) -> None:
    api = make_api(config=QUICK)
    job_id = api.reserve()
    with monkeypatch.context() as patch:
        doubles.block_removal(patch)
        assert_error(api.upload(job_id, b"not a video"), 500, "CLEANUP_FAILED")


def test_cleanup_is_retried_while_the_file_is_in_use(
    make_api: MakeApi, video: bytes, monkeypatch: pytest.MonkeyPatch
) -> None:
    api = make_api(analyze=doubles.succeed, config=QUICK)
    remove_tree = shutil.rmtree
    attempts = []

    def fail_once(path: Path, *arguments: object, **options: object) -> None:
        attempts.append(path)
        if len(attempts) == 1:
            raise PermissionError
        remove_tree(path, *arguments, **options)

    monkeypatch.setattr(shutil, "rmtree", fail_once)

    assert read_events(api.analyze(video))[-1]["type"] == "result"
    assert api.job_directories() == []


def leave_abandoned_workspace(temp_root: Path) -> None:
    (Workspace(temp_root).create_directory() / "video").write_bytes(b"abandoned")
    os._exit(0)


def test_startup_removes_only_abandoned_directories(tmp_path: Path) -> None:
    temp_root = tmp_path / "temp"
    temp_root.mkdir()
    running = Workspace(temp_root)
    (running.create_directory() / "video").write_bytes(b"running")
    process = multiprocessing.get_context("spawn").Process(
        target=leave_abandoned_workspace, args=(temp_root,)
    )
    process.start()
    process.join()
    stored = [path.read_bytes() for path in temp_root.glob("*/job-*/video")]
    assert sorted(stored) == [b"abandoned", b"running"]
    foreign_directory = temp_root / "frameguard-notes"
    foreign_directory.mkdir()
    foreign_file = temp_root / "other-program.tmp"
    foreign_file.write_bytes(b"keep")

    started = Workspace(temp_root)

    remaining = {path.name for path in temp_root.iterdir()}
    assert remaining == {
        running.path.name,
        started.path.name,
        foreign_directory.name,
        foreign_file.name,
    }
    assert [path.read_bytes() for path in running.path.glob("job-*/video")] == [b"running"]
    running.close()
    started.close()


def test_closing_stops_the_analysis_and_leaves_nothing_behind(
    make_api: MakeApi, video: bytes
) -> None:
    api = make_api(analyze=doubles.run_until_cancelled)
    stream = api.analyze(video)
    wait_for_progress(stream)

    api.jobs.close()

    assert list(api.temp_root.iterdir()) == []


@pytest.fixture
def use_real_raft_on_cpu(raft_weights: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "-1")
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)


@pytest.mark.real_raft
def test_real_analysis_streams_progress_then_one_result(
    make_api: MakeApi, video: bytes, use_real_raft_on_cpu: None
) -> None:
    api = make_api()

    events = read_events(api.analyze(video))

    assert [event["type"] for event in events if event["type"] in TERMINAL_TYPES] == ["result"]
    data = events[-1]["data"]
    assert data["video"]["frame_count"] == 17
    assert {method["device"] for method in data["methods"].values()} == {"cpu"}
    completed = [event["completed_pairs"] for event in events if event.get("stage") == "analysis"]
    assert completed == list(range(17))
    assert api.job_directories() == []


@pytest.mark.real_raft
def test_real_cpu_analysis_is_cancelled_within_the_deadline(
    make_api: MakeApi,
    tmp_path: Path,
    use_real_raft_on_cpu: None,
    record_property: Callable[[str, object], None],
) -> None:
    path = write_video(tmp_path / "long.mp4", 60, size=(320, 180), paint=paint_textured_walker)
    api = make_api()
    job_id = api.reserve()
    stream = api.upload(job_id, path.read_bytes())
    wait_for_progress(stream)

    started = time.monotonic()
    first = api.cancel(job_id)
    api.wait_until_cleaned(job_id, DEFAULT_JOB_CONFIG.cleanup_deadline_s)
    elapsed_s = time.monotonic() - started
    assert_stopped_and_cleaned(api)

    record_property("cancel_elapsed_s", elapsed_s)
    print(f"取消到清理完成：{elapsed_s:.2f} 秒")
    assert (first.status_code, first.data) == (202, b"")
    assert elapsed_s <= DEFAULT_JOB_CONFIG.cleanup_deadline_s
    assert read_events(stream)[-1] == {"type": "cancelled"}
