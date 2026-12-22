from dataclasses import dataclass
from enum import StrEnum

from detectors.errors import VideoError

OUTPUT_FILE_ADVICE = "請確認磁碟空間與資料夾權限後再執行；若輸出資料夾仍有內容，請改用新的資料夾。"


class ReasonCode(StrEnum):
    SOURCE_TOO_SHORT = "SOURCE_TOO_SHORT"
    DUPLICATE_SOURCE = "DUPLICATE_SOURCE"
    ODD_DIMENSIONS = "ODD_DIMENSIONS"
    LIMITED_ACTIVITY = "LIMITED_ACTIVITY"
    NO_VISIBLE_CHANGE = "NO_VISIBLE_CHANGE"
    POSITION_UNCONFIRMED = "POSITION_UNCONFIRMED"
    STREAM_MISMATCH = "STREAM_MISMATCH"
    FRAME_COUNT_MISMATCH = "FRAME_COUNT_MISMATCH"
    CONTENT_MISMATCH = "CONTENT_MISMATCH"
    FREEZE_NOT_STATIC = "FREEZE_NOT_STATIC"


RETRY_ADVICE = "請先將來源重新轉成固定幀率 H.264 MP4 再產生；仍失敗請改用其他來源。"

REASON_MESSAGES: dict[ReasonCode, str] = {
    ReasonCode.SOURCE_TOO_SHORT: ("來源影格不足，無法在修改位置前後保留活動區，請改用較長的影片。"),
    ReasonCode.DUPLICATE_SOURCE: (
        "與另一個來源檔案內容相同，只採用其中一個，請移除重複檔案或換成另一段影片。"
    ),
    ReasonCode.ODD_DIMENSIONS: (
        "畫面寬或高為奇數，無法以相同解析度重新編碼，請先轉成寬高皆為偶數的 H.264 MP4。"
    ),
    ReasonCode.LIMITED_ACTIVITY: (
        "沒有兩側活動都足夠的位置，已改選看得出變化的位置；需要前後活動時請改用動作持續的影片。"
    ),
    ReasonCode.NO_VISIBLE_CHANGE: (
        "所有位置修改後都看不出變化，已列為低可辨識度；需要可辨識的案例時請改用有動作的影片。"
    ),
    ReasonCode.POSITION_UNCONFIRMED: (
        "修改位置附近的畫面變化太小，無法從畫面核對答案是否差一幀，請人工確認或改用有動作的影片。"
    ),
    ReasonCode.STREAM_MISMATCH: f"重新解碼後的解析度或幀率與來源不一致，{RETRY_ADVICE}",
    ReasonCode.FRAME_COUNT_MISMATCH: f"重新解碼後的影格數與答案不一致，{RETRY_ADVICE}",
    ReasonCode.CONTENT_MISMATCH: f"重新解碼後的畫面順序與答案不一致，{RETRY_ADVICE}",
    ReasonCode.FREEZE_NOT_STATIC: f"重新解碼後的凍結區間仍有畫面變化，{RETRY_ADVICE}",
}


@dataclass(frozen=True)
class Reason:
    code: str
    message: str

    @classmethod
    def of(cls, code: ReasonCode) -> "Reason":
        return cls(str(code), REASON_MESSAGES[code])

    @classmethod
    def from_video_error(cls, error: VideoError) -> "Reason":
        return cls(str(error.code), error.message)
