from enum import StrEnum


class ErrorCode(StrEnum):
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    NO_VIDEO_STREAM = "NO_VIDEO_STREAM"
    TIMESTAMP_INVALID = "TIMESTAMP_INVALID"
    VFR_UNSUPPORTED = "VFR_UNSUPPORTED"
    VIDEO_TOO_LONG = "VIDEO_TOO_LONG"
    VIDEO_TOO_SHORT = "VIDEO_TOO_SHORT"
    DECODE_FAILED = "DECODE_FAILED"


ERROR_MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.UNSUPPORTED_FORMAT: "僅支援 H.264 編碼的 MP4 影片，請先轉成固定幀率 H.264 MP4。",
    ErrorCode.NO_VIDEO_STREAM: "檔案中沒有視訊內容，請選擇含有畫面的 MP4 影片。",
    ErrorCode.TIMESTAMP_INVALID: "影片時間戳缺漏或未依序遞增，請先轉成固定幀率 H.264 MP4。",
    ErrorCode.VFR_UNSUPPORTED: "不支援可變幀率影片，請先轉成固定幀率 H.264 MP4。",
    ErrorCode.VIDEO_TOO_LONG: "影片超過 120 秒，請剪短後再試。",
    ErrorCode.VIDEO_TOO_SHORT: "影片有效影格少於 17 幀，請選擇較長的影片。",
    ErrorCode.DECODE_FAILED: "影片無法解碼，檔案可能已損毀或不完整，請重新取得檔案後再試。",
}


class VideoError(Exception):
    def __init__(self, code: ErrorCode) -> None:
        self.code = code
        self.message = ERROR_MESSAGES[code]
        super().__init__(self.message)
