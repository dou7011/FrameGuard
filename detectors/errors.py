from enum import StrEnum

from detectors.limits import MAX_DURATION_S, MIN_ANALYSIS_SHORT_EDGE, MIN_FRAME_COUNT


class ErrorCode(StrEnum):
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    NO_VIDEO_STREAM = "NO_VIDEO_STREAM"
    ROTATION_UNSUPPORTED = "ROTATION_UNSUPPORTED"
    RESOLUTION_CHANGED = "RESOLUTION_CHANGED"
    TIMESTAMP_INVALID = "TIMESTAMP_INVALID"
    VFR_UNSUPPORTED = "VFR_UNSUPPORTED"
    VIDEO_TOO_LONG = "VIDEO_TOO_LONG"
    VIDEO_TOO_SHORT = "VIDEO_TOO_SHORT"
    FRAME_TOO_NARROW = "FRAME_TOO_NARROW"
    FRAGMENTS_INCOMPLETE = "FRAGMENTS_INCOMPLETE"
    DECODE_FAILED = "DECODE_FAILED"


ERROR_MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.UNSUPPORTED_FORMAT: "僅支援 H.264 編碼的 MP4 影片，請先轉成固定幀率 H.264 MP4。",
    ErrorCode.NO_VIDEO_STREAM: "檔案中沒有視訊內容，請選擇含有畫面的 MP4 影片。",
    ErrorCode.ROTATION_UNSUPPORTED: "僅支援旋轉 90 度倍數的影片，請先將畫面轉正並重新輸出。",
    ErrorCode.RESOLUTION_CHANGED: "影片中途改變畫面尺寸或方向，請先轉成單一尺寸的 H.264 MP4。",
    ErrorCode.TIMESTAMP_INVALID: "影片時間戳缺漏或未依序遞增，請先轉成固定幀率 H.264 MP4。",
    ErrorCode.VFR_UNSUPPORTED: "不支援可變幀率影片，請先轉成固定幀率 H.264 MP4。",
    ErrorCode.VIDEO_TOO_LONG: f"影片超過 {MAX_DURATION_S} 秒，請剪短後再試。",
    ErrorCode.VIDEO_TOO_SHORT: f"影片有效影格少於 {MIN_FRAME_COUNT} 幀，請選擇較長的影片。",
    ErrorCode.FRAME_TOO_NARROW: (
        f"影片畫面過於狹長，縮小分析後短邊不足 {MIN_ANALYSIS_SHORT_EDGE} 像素，"
        "請裁切或改用長寬比較接近的影片。"
    ),
    ErrorCode.FRAGMENTS_INCOMPLETE: (
        "分段式 MP4 缺少結尾資訊，檔案可能不完整，請重新取得檔案，或先轉成固定幀率 H.264 MP4。"
    ),
    ErrorCode.DECODE_FAILED: "影片無法解碼，檔案可能已損毀或不完整，請重新取得檔案後再試。",
}


class VideoError(Exception):
    def __init__(self, code: ErrorCode) -> None:
        self.code = code
        self.message = ERROR_MESSAGES[code]
        super().__init__(self.message)
