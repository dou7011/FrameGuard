import json
import threading
from collections import deque
from collections.abc import Callable, Iterator
from dataclasses import asdict, dataclass
from enum import StrEnum

from api_errors import ApiErrorCode, error_body
from detectors.analyzer import Progress
from detectors.errors import ErrorCode

CLEANING_STAGE = "cleaning"
PENDING_LINE_LIMIT = 256


class EventType(StrEnum):
    PROGRESS = "progress"
    HEARTBEAT = "heartbeat"
    RESULT = "result"
    CANCELLED = "cancelled"
    ERROR = "error"


def _encode(event_type: EventType, **fields: object) -> bytes:
    event = {"type": event_type, **fields}
    text = json.dumps(event, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return text.encode() + b"\n"


@dataclass(frozen=True)
class Outcome:
    type: EventType
    line: bytes
    code: ErrorCode | ApiErrorCode | None = None
    failure: str | None = None

    @classmethod
    def result(cls, data: dict[str, object]) -> "Outcome":
        return cls(EventType.RESULT, _encode(EventType.RESULT, data=data))

    @classmethod
    def cancelled(cls, failure: str | None = None) -> "Outcome":
        return cls(EventType.CANCELLED, _encode(EventType.CANCELLED), failure=failure)

    @classmethod
    def error(cls, code: ErrorCode | ApiErrorCode, failure: str | None = None) -> "Outcome":
        return cls(EventType.ERROR, _encode(EventType.ERROR, **error_body(code)), code, failure)

    @property
    def label(self) -> str:
        return self.code or self.type


class PendingLines:
    def __init__(self, clock: Callable[[], float]) -> None:
        self._lines: deque[bytes] = deque(maxlen=PENDING_LINE_LIMIT)
        self._changed = threading.Condition()
        self._clock = clock
        self._is_complete = False
        self._requested_at = clock()

    @property
    def is_drained(self) -> bool:
        with self._changed:
            return self._is_complete and not self._lines

    @property
    def unread_s(self) -> float:
        return self._clock() - self._requested_at

    def put(self, line: bytes, is_last: bool = False) -> None:
        with self._changed:
            self._lines.append(line)
            self._is_complete = is_last
            self._changed.notify()

    def take(self, timeout_s: float) -> bytes | None:
        with self._changed:
            self._requested_at = self._clock()
            self._changed.wait_for(lambda: self._lines, timeout_s)
            return self._lines.popleft() if self._lines else None


class ProgressRelay:
    def __init__(self, lines: PendingLines, clock: Callable[[], float], first: Progress) -> None:
        self._lines = lines
        self._clock = clock
        self.send(first)

    def send(self, progress: Progress) -> None:
        self._latest = progress
        self._sent_at = self._clock()
        self._lines.put(_encode(EventType.PROGRESS, **asdict(progress)))

    def send_cleaning(self) -> None:
        elapsed_s = self._latest.elapsed_s + self._clock() - self._sent_at
        fields = {**asdict(self._latest), "stage": CLEANING_STAGE, "elapsed_s": elapsed_s}
        self._lines.put(_encode(EventType.PROGRESS, **fields))


class JobStream(Iterator[bytes]):
    def __init__(
        self,
        lines: PendingLines,
        cancelled: threading.Event,
        heartbeat_interval_s: float,
        clock: Callable[[], float],
    ) -> None:
        self._lines = lines
        self._cancelled = cancelled
        self._interval_s = heartbeat_interval_s
        self._clock = clock
        self._next_heartbeat_at = clock() + heartbeat_interval_s

    def __next__(self) -> bytes:
        if self._lines.is_drained:
            raise StopIteration
        remaining_s = self._next_heartbeat_at - self._clock()
        line = self._lines.take(remaining_s) if remaining_s > 0 else None
        if line is None:
            self._next_heartbeat_at = self._clock() + self._interval_s
            return _encode(EventType.HEARTBEAT)
        return line

    def close(self) -> None:
        if not self._lines.is_drained:
            self._cancelled.set()
