import json
import math
import re
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest

import app
from api_errors import ERRORS
from config import JobConfig
from detectors.errors import ERROR_MESSAGES, ErrorCode
from tests import analysis_doubles as doubles
from tests.api_harness import TERMINAL_TYPES, ApiHarness, read_events
from tests.video_factory import write_video

CONTRACT_PATH = Path(__file__).parents[2] / "docs" / "ai" / "contracts" / "CT-001.json"
CONTRACT = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
CASES = {case["name"]: case for case in CONTRACT["cases"]}
ERROR_CODES = {entry["code"]: entry for entry in CONTRACT["error_codes"]}
STAGES = ["validating", "preparing_model", "analysis", "summarizing", "cleaning"]
CHINESE = re.compile(r"[\u4e00-\u9fff]")
SUCCESS_CASE = "進度與心跳後接成功結果"
RENAMED_FIELD_CASE = "必填欄位改名負例"
WRAPPED_ERROR_CASE = "錯誤物件格式負例"
CONSUMER_ONLY_CASES = {"缺少終止事件", "結果含 NaN"}

MakeApi = Callable[..., ApiHarness]
Response = object


def is_number(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool) and math.isfinite(value)


def check_error(error: dict[str, object], is_in_stream: bool) -> None:
    assert set(error) == {"code", "message"}
    assert error["code"] in ERROR_CODES
    assert isinstance(error["message"], str) and CHINESE.search(error["message"])
    assert not is_in_stream or ERROR_CODES[error["code"]]["in_stream"]


def check_http_error(response: Response) -> None:
    assert response.mimetype == "application/json"
    check_error(response.json, is_in_stream=False)
    assert response.status_code == ERROR_CODES[response.json["code"]]["http_status"]


def check_progress(event: dict[str, object]) -> None:
    assert set(event) >= {
        "type",
        "stage",
        "completed_pairs",
        "total_pairs",
        "elapsed_s",
        "device",
    }
    assert event["stage"] in STAGES
    assert event["device"] in {"cpu", "cuda"}
    assert isinstance(event["completed_pairs"], int) and event["completed_pairs"] >= 0
    assert is_number(event["elapsed_s"]) and event["elapsed_s"] >= 0
    if event["stage"] == "validating":
        assert event["total_pairs"] is None
    else:
        assert isinstance(event["total_pairs"], int)


def check_same_fields(actual: object, documented: object) -> None:
    if isinstance(documented, dict):
        assert isinstance(actual, dict)
        assert set(actual) >= set(documented)
        for key, value in documented.items():
            check_same_fields(actual[key], value)
    elif isinstance(documented, list):
        assert isinstance(actual, list)
    elif isinstance(documented, str):
        assert isinstance(actual, str)
    else:
        assert actual is None or is_number(actual)


def check_result(event: dict[str, object]) -> None:
    check_same_fields(event, CASES[SUCCESS_CASE]["response"]["lines"][-1])
    data = event["data"]
    assert data["status"] in {"suspected", "none_detected", "insufficient_evidence"}
    frame_count = data["video"]["frame_count"]
    pts_s = data["video"]["pts_s"]
    assert len(pts_s) == frame_count
    assert pts_s == sorted(set(pts_s))
    series = [data["shared"]["diff"], data["shared"]["ssim"]]
    series += [method["motion"] for method in data["methods"].values()]
    for values in series:
        assert len(values) == frame_count - 1
        assert all(map(is_number, values))


def check_stream(response: Response) -> list[dict[str, object]]:
    assert response.status_code == 200
    assert response.mimetype == "application/x-ndjson"
    events = read_events(response)
    for event in events:
        if event["type"] == "progress":
            check_progress(event)
        elif event["type"] == "result":
            check_result(event)
        elif event["type"] == "error":
            check_error({key: event[key] for key in event if key != "type"}, is_in_stream=True)
        else:
            assert event in ({"type": "heartbeat"}, {"type": "cancelled"})
    terminal = [event for event in events if event["type"] in TERMINAL_TYPES]
    assert terminal == [events[-1]]
    stages = [STAGES.index(event["stage"]) for event in events if event["type"] == "progress"]
    assert stages == sorted(stages)
    return events


def check_case(name: str, response: Response) -> None:
    documented = CASES[name]["response"]
    assert response.status_code == documented["status"]
    assert response.headers["Cache-Control"] == "no-store"
    content_type = documented.get("headers", {}).get("Content-Type")
    assert content_type is None or response.mimetype == content_type
    if "lines" in documented:
        last_event = check_stream(response)[-1]
        documented_event = documented["lines"][-1]
        assert last_event["type"] == documented_event["type"]
        assert last_event.get("code") == documented_event.get("code")
    elif documented["body"] is None:
        assert response.data == b""
    elif documented["status"] >= 400:
        check_http_error(response)
        assert response.json["code"] == documented["body"]["code"]
    else:
        assert response.json.keys() == documented["body"].keys()
        check_same_fields(response.json, documented["body"])


def send(api: ApiHarness, name: str, job_id: str = "unknown", **options: object) -> Response:
    request = CASES[name]["request"]
    path = re.sub(r"\{\w+\}", job_id, request["path"])
    headers = {"Content-Type": "application/octet-stream", **request.get("headers", {})}
    if not path.endswith("/analyze"):
        headers = request.get("headers", {})
    return api.request(request["method"], path, headers=headers, **options)


REQUESTS_WITHOUT_A_JOB = [
    "保留任務成功",
    "跨源請求被拒",
    "不存在的 API 路徑",
    "不允許的方法",
    "找不到任務",
    "取消未知任務",
]
ANALYSES = {
    SUCCESS_CASE: doubles.succeed,
    "串流中影片錯誤": doubles.reject_frame_rate,
    "串流中錯誤": doubles.lose_model,
    "光流方法失敗": doubles.fail_flow,
    "未預期錯誤": doubles.run_out_of_memory,
}
UPLOADS = {
    "上傳類型錯誤": b"x",
    "空上傳": b"",
    "檔案超過上限": b"x" * 101,
}
OTHER_CASES = {
    "忙碌時拒絕保留",
    "重複上傳",
    "不支援的容器",
    "取消事件",
    "取消清理中",
    "取消已清理",
    "清理失敗",
}


def test_every_contract_case_is_verified_here_or_by_the_consumer() -> None:
    verified = {*REQUESTS_WITHOUT_A_JOB, *ANALYSES, *UPLOADS, *OTHER_CASES}
    negative = {RENAMED_FIELD_CASE, WRAPPED_ERROR_CASE}

    assert verified | negative | CONSUMER_ONLY_CASES == set(CASES)


def test_error_table_matches_the_provider_exactly() -> None:
    assert {code: entry["http_status"] for code, entry in ERROR_CODES.items()} == {
        code: entry.http_status for code, entry in ERRORS.items()
    }


def test_error_table_covers_every_video_error_with_the_same_message() -> None:
    assert set(ErrorCode) <= set(ERROR_CODES)
    assert {code: ERRORS[code].message for code in ErrorCode} == ERROR_MESSAGES


@pytest.mark.parametrize("name", REQUESTS_WITHOUT_A_JOB)
def test_request_without_a_job_gets_the_documented_response(make_api: MakeApi, name: str) -> None:
    check_case(name, send(make_api(), name))


def test_reservation_limits_equal_the_documented_values(make_api: MakeApi) -> None:
    response = send(make_api(), "保留任務成功")

    assert response.json["limits"] == CASES["保留任務成功"]["response"]["body"]["limits"]
    assert not set(response.json["job_id"]) & set("/\\")


def test_second_reservation_is_rejected_as_documented(make_api: MakeApi) -> None:
    api = make_api()
    api.reserve()

    check_case("忙碌時拒絕保留", send(api, "忙碌時拒絕保留"))


@pytest.mark.parametrize("name", UPLOADS)
def test_invalid_upload_gets_the_documented_error_and_leaves_no_files(
    make_api: MakeApi, name: str
) -> None:
    api = make_api(config=JobConfig(max_upload_bytes=100))

    check_case(name, send(api, name, api.reserve(), data=UPLOADS[name]))

    assert api.job_directories() == []


def test_unsupported_container_uses_the_video_error_message(make_api: MakeApi, mkv: bytes) -> None:
    api = make_api()

    response = send(api, "不支援的容器", api.reserve(), data=mkv)

    check_case("不支援的容器", response)
    assert response.json == CASES["不支援的容器"]["response"]["body"]


@pytest.mark.parametrize("name", ANALYSES)
def test_analysis_stream_ends_as_documented_and_leaves_no_files(
    make_api: MakeApi, video: bytes, name: str
) -> None:
    api = make_api(analyze=ANALYSES[name])

    check_case(name, send(api, name, api.reserve(), data=video))

    assert api.job_directories() == []


@pytest.mark.real_raft
def test_real_analysis_matches_the_documented_result(make_api: MakeApi, video: bytes) -> None:
    api = make_api()

    check_case(SUCCESS_CASE, send(api, SUCCESS_CASE, api.reserve(), data=video))


def test_real_variable_rate_video_reports_the_video_error_in_the_stream(
    make_api: MakeApi, tmp_path: Path
) -> None:
    pts = [index + (index >= 10) * 5 for index in range(30)]
    path = write_video(tmp_path / "variable.mp4", 30, size=(160, 96), pts=pts)
    api = make_api()

    check_case("串流中影片錯誤", send(api, "串流中影片錯誤", api.reserve(), data=path.read_bytes()))


def test_repeated_upload_is_rejected_and_cancellation_ends_as_documented(
    make_api: MakeApi, video: bytes
) -> None:
    api = make_api(analyze=doubles.run_until_cancelled)
    job_id = api.reserve()
    stream = send(api, "取消事件", job_id, data=video)

    check_case("重複上傳", send(api, "重複上傳", job_id, data=video))
    check_case("取消清理中", send(api, "取消清理中", job_id))
    check_case("取消事件", stream)
    check_case("取消已清理", send(api, "取消已清理", job_id))


def test_failed_cleanup_is_reported_instead_of_cancelled(
    make_api: MakeApi, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*arguments: object, **options: object) -> None:
        raise PermissionError

    api = make_api(config=JobConfig(cleanup_attempts=1))
    job_id = api.reserve()
    with monkeypatch.context() as patch:
        patch.setattr(shutil, "rmtree", refuse)
        check_http_error(api.upload(job_id, b"x"))

    check_case("清理失敗", send(api, "清理失敗", job_id))


def test_renamed_result_field_is_caught(make_api: MakeApi, video: bytes) -> None:
    api = make_api(analyze=doubles.rename_deletion_events)

    response = send(api, SUCCESS_CASE, api.reserve(), data=video)

    with pytest.raises(AssertionError):
        check_case(SUCCESS_CASE, response)


def test_wrapped_error_is_caught(make_api: MakeApi, monkeypatch: pytest.MonkeyPatch) -> None:
    def wrap(code: str) -> tuple[dict[str, object], int]:
        documented = CASES[WRAPPED_ERROR_CASE]["response"]
        return documented["body"], documented["status"]

    api = make_api()
    api.reserve()
    monkeypatch.setattr(app, "_error_response", wrap)

    with pytest.raises(AssertionError):
        check_case("忙碌時拒絕保留", send(api, "忙碌時拒絕保留"))
    with pytest.raises(AssertionError):
        check_http_error(send(api, "忙碌時拒絕保留"))
