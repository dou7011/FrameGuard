from dataclasses import dataclass
from enum import StrEnum
from http import HTTPStatus

from config import BYTES_PER_MIB, DEFAULT_JOB_CONFIG
from detectors.errors import ERROR_MESSAGES as VIDEO_ERROR_MESSAGES
from detectors.errors import ErrorCode


class ApiErrorCode(StrEnum):
    CROSS_ORIGIN_FORBIDDEN = "CROSS_ORIGIN_FORBIDDEN"
    ROUTE_NOT_FOUND = "ROUTE_NOT_FOUND"
    METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
    JOB_NOT_FOUND = "JOB_NOT_FOUND"
    JOB_BUSY = "JOB_BUSY"
    JOB_ALREADY_STARTED = "JOB_ALREADY_STARTED"
    EMPTY_UPLOAD = "EMPTY_UPLOAD"
    UNSUPPORTED_CONTENT_TYPE = "UNSUPPORTED_CONTENT_TYPE"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    MODEL_NOT_READY = "MODEL_NOT_READY"
    ANALYSIS_FAILED = "ANALYSIS_FAILED"
    CLEANUP_FAILED = "CLEANUP_FAILED"
    INTERNAL_ERROR = "INTERNAL_ERROR"


def _file_too_large_message(max_bytes: int) -> str:
    return f"影片超過 {max_bytes // BYTES_PER_MIB} MiB，請剪短或壓縮後再試。"


@dataclass(frozen=True)
class ErrorEntry:
    http_status: HTTPStatus | None
    message: str


def _video_error_entry(code: ErrorCode) -> ErrorEntry:
    is_format_error = code is ErrorCode.UNSUPPORTED_FORMAT
    return ErrorEntry(
        HTTPStatus.UNSUPPORTED_MEDIA_TYPE if is_format_error else HTTPStatus.UNPROCESSABLE_ENTITY,
        VIDEO_ERROR_MESSAGES[code],
    )


ERRORS: dict[str, ErrorEntry] = {
    **{code: _video_error_entry(code) for code in ErrorCode},
    ApiErrorCode.CROSS_ORIGIN_FORBIDDEN: ErrorEntry(
        HTTPStatus.FORBIDDEN, "只接受本機頁面的請求，請從程式顯示的網址操作。"
    ),
    ApiErrorCode.ROUTE_NOT_FOUND: ErrorEntry(
        HTTPStatus.NOT_FOUND, "找不到這個功能，請重新整理頁面後再試。"
    ),
    ApiErrorCode.METHOD_NOT_ALLOWED: ErrorEntry(
        HTTPStatus.METHOD_NOT_ALLOWED, "這個功能不支援此操作方式，請重新整理頁面後再試。"
    ),
    ApiErrorCode.JOB_NOT_FOUND: ErrorEntry(
        HTTPStatus.NOT_FOUND, "找不到這次分析，可能已結束或逾時，請重新開始分析。"
    ),
    ApiErrorCode.JOB_BUSY: ErrorEntry(
        HTTPStatus.CONFLICT, "已有一部影片正在準備或分析，請等待完成或先取消後再試。"
    ),
    ApiErrorCode.JOB_ALREADY_STARTED: ErrorEntry(
        HTTPStatus.CONFLICT, "這次分析已開始或結束，請勿重複上傳；需要時請重新開始分析。"
    ),
    ApiErrorCode.EMPTY_UPLOAD: ErrorEntry(
        HTTPStatus.BAD_REQUEST, "上傳的檔案沒有內容，請重新選擇影片。"
    ),
    ApiErrorCode.UNSUPPORTED_CONTENT_TYPE: ErrorEntry(
        HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "上傳格式不正確，請重新整理頁面後再選擇影片。"
    ),
    ApiErrorCode.FILE_TOO_LARGE: ErrorEntry(
        HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
        _file_too_large_message(DEFAULT_JOB_CONFIG.max_upload_bytes),
    ),
    ApiErrorCode.MODEL_NOT_READY: ErrorEntry(
        HTTPStatus.SERVICE_UNAVAILABLE,
        "找不到可用的 RAFT 權重，請先執行 python -m scripts.prepare_model；"
        "若仍失敗，請刪除 TorchVision 快取中的 RAFT Small 權重檔後再執行一次。",
    ),
    ApiErrorCode.ANALYSIS_FAILED: ErrorEntry(
        None, "光流計算失敗，分析未完成。請關閉其他佔用記憶體的程式後重試。"
    ),
    ApiErrorCode.CLEANUP_FAILED: ErrorEntry(
        HTTPStatus.INTERNAL_SERVER_ERROR,
        "暫存影片無法刪除，請關閉可能佔用檔案的程式，再重新啟動 FrameGuard 以清除。",
    ),
    ApiErrorCode.INTERNAL_ERROR: ErrorEntry(
        HTTPStatus.INTERNAL_SERVER_ERROR, "發生未預期的錯誤，請確認磁碟與記憶體空間後重試。"
    ),
}


class ApiError(Exception):
    def __init__(self, code: ApiErrorCode, message: str | None = None) -> None:
        self.code = code
        self.message = message or ERRORS[code].message
        super().__init__(self.message)


class FileTooLargeError(ApiError):
    def __init__(self, max_bytes: int) -> None:
        super().__init__(ApiErrorCode.FILE_TOO_LARGE, _file_too_large_message(max_bytes))


def error_body(code: ErrorCode | ApiErrorCode, message: str | None = None) -> dict[str, str]:
    return {"code": code, "message": message or ERRORS[code].message}
