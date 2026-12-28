import json
from collections.abc import Callable
from datetime import UTC, datetime

import pytest

import app
from config import JobConfig
from tests import analysis_doubles as doubles
from tests.api_harness import ApiHarness, open_upload, read_events

MakeApi = Callable[..., ApiHarness]
ReadLogs = Callable[[], list[dict[str, object]]]
JOB_ID_IN_LOGS = 8


def find_logs(logs: list[dict[str, object]], message: str) -> list[dict[str, object]]:
    return [entry for entry in logs if entry["message"] == message]


def test_finished_analysis_is_logged_with_job_outcome_and_duration(
    make_api: MakeApi, video: bytes, read_logs: ReadLogs
) -> None:
    api = make_api(analyze=doubles.work_silently)
    job_id = api.reserve()

    read_events(api.upload(job_id, video))

    [entry] = find_logs(read_logs(), "任務結束")
    assert entry["job_id"] == job_id[:JOB_ID_IN_LOGS]
    assert entry["outcome"] == "result"
    assert entry["elapsed_s"] >= 1
    assert datetime.fromisoformat(entry["logged_at"]).tzinfo == UTC


def test_each_request_is_logged_with_its_own_id_status_and_duration(
    make_api: MakeApi, read_logs: ReadLogs
) -> None:
    api = make_api()
    job_id = api.reserve()
    api.cancel(job_id)

    entries = find_logs(read_logs(), "請求完成")

    assert [entry["status"] for entry in entries] == [201, 204]
    assert [entry["route"] for entry in entries] == ["/api/jobs", "/api/jobs/<job_id>"]
    assert entries[1]["job_id"] == job_id[:JOB_ID_IN_LOGS]
    assert len({entry["request_id"] for entry in entries}) == 2
    assert all(entry["elapsed_s"] >= 0 for entry in entries)


def test_unexpected_failure_shares_the_request_id_with_its_request(
    make_api: MakeApi, monkeypatch: pytest.MonkeyPatch, read_logs: ReadLogs
) -> None:
    def fail() -> bool:
        raise OSError

    api = make_api()
    monkeypatch.setattr(app, "is_raft_cache_ready", fail)

    api.request("POST", "/api/jobs")

    [failure] = find_logs(read_logs(), "請求處理失敗")
    [request] = find_logs(read_logs(), "請求完成")
    assert failure["request_id"] == request["request_id"]
    assert "OSError" in failure["failure"]


def test_rejected_video_is_logged_with_its_code_and_original_cause(
    make_api: MakeApi, read_logs: ReadLogs
) -> None:
    response = make_api().analyze(b"not a video")

    [failure] = find_logs(read_logs(), "請求遭拒")
    [request] = [entry for entry in find_logs(read_logs(), "請求完成") if entry["status"] == 422]
    assert failure["code"] == response.json["code"] == "DECODE_FAILED"
    assert failure["request_id"] == request["request_id"]
    assert "VideoError" in failure["failure"]
    assert "InvalidDataError" in failure["failure"]


def test_failed_cleanup_is_logged_with_the_job(
    make_api: MakeApi, monkeypatch: pytest.MonkeyPatch, read_logs: ReadLogs
) -> None:
    api = make_api(config=JobConfig(cleanup_attempts=1))
    job_id = api.reserve()
    with monkeypatch.context() as patch:
        doubles.block_removal(patch)
        api.upload(job_id, b"x")

    [entry] = find_logs(read_logs(), "暫存目錄刪除失敗")
    assert entry["job_id"] == job_id[:JOB_ID_IN_LOGS]
    assert "PermissionError" in entry["failure"]
    assert doubles.SECRET not in json.dumps(read_logs())


def test_crashed_analysis_is_logged_with_its_exit_code(
    make_api: MakeApi, video: bytes, read_logs: ReadLogs
) -> None:
    read_events(make_api(analyze=doubles.crash).analyze(video))

    [entry] = find_logs(read_logs(), "任務結束")
    assert "結束碼 3" in entry["failure"]


def test_logs_of_a_real_server_hide_job_ids_uploads_results_and_paths(
    make_api: MakeApi, video: bytes, serve: Callable[[ApiHarness], int], read_logs: ReadLogs
) -> None:
    api = make_api(analyze=doubles.succeed)
    job_id = api.reserve()
    marked_video = video + doubles.SECRET.encode()
    with open_upload(serve(api), job_id, len(marked_video)) as connection:
        connection.sendall(marked_video)
        while connection.recv(65536):
            pass

    logs = json.dumps(read_logs(), ensure_ascii=False)
    assert find_logs(read_logs(), "請求完成")
    for private in (job_id, doubles.SECRET, str(api.temp_root), "pts_s", "none_detected"):
        assert private not in logs
