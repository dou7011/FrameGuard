from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import ClassVar

import cv2
import numpy as np

from detectors.events import EventKind

CHANGED_GRAY_LEVEL = 15
ACTIVE_PIXEL_RATIO = 0.001
EVENT_NAMES = {EventKind.DELETION: "刪幀", EventKind.FREEZE: "凍結"}


def has_visible_change(previous: np.ndarray, current: np.ndarray) -> bool:
    changed = cv2.absdiff(previous, current) > CHANGED_GRAY_LEVEL
    return bool(changed.mean() >= ACTIVE_PIXEL_RATIO)


@dataclass(frozen=True)
class Edit(ABC):
    kind: ClassVar[EventKind]
    start_frame: int
    length: int

    @property
    def end_frame(self) -> int:
        return self.start_frame + self.length

    def start_s(self, rate: Fraction) -> float:
        return float(self.start_frame / rate)

    @property
    @abstractmethod
    def replacement_indices(self) -> list[int]: ...

    @property
    @abstractmethod
    def static_range(self) -> range: ...

    @abstractmethod
    def is_visible_in(self, grays: Sequence[np.ndarray]) -> bool: ...

    @abstractmethod
    def to_event(self, rate: Fraction) -> dict[str, object]: ...

    @abstractmethod
    def describe_position(self, rate: Fraction) -> str: ...


@dataclass(frozen=True)
class Deletion(Edit):
    kind = EventKind.DELETION

    @property
    def replacement_indices(self) -> list[int]:
        return []

    @property
    def static_range(self) -> range:
        return range(0)

    def is_visible_in(self, grays: Sequence[np.ndarray]) -> bool:
        return has_visible_change(grays[self.start_frame - 1], grays[self.end_frame])

    def to_event(self, rate: Fraction) -> dict[str, object]:
        junction_s = self.start_s(rate)
        return {
            "kind": str(self.kind),
            "frame": self.start_frame,
            "start_s": junction_s,
            "end_s": junction_s,
        }

    def describe_position(self, rate: Fraction) -> str:
        frames = f"第 {self.start_frame - 1}、{self.start_frame} 幀之間"
        return f"{frames}（{self.start_s(rate):.3f} 秒）"


@dataclass(frozen=True)
class Freeze(Edit):
    kind = EventKind.FREEZE

    @property
    def replacement_indices(self) -> list[int]:
        return [self.start_frame] * self.length

    @property
    def static_range(self) -> range:
        return range(self.start_frame, self.end_frame)

    def is_visible_in(self, grays: Sequence[np.ndarray]) -> bool:
        replaced = grays[self.start_frame + 1 : self.end_frame]
        return any(has_visible_change(grays[self.start_frame], gray) for gray in replaced)

    def end_s(self, rate: Fraction) -> float:
        return float(self.end_frame / rate)

    def to_event(self, rate: Fraction) -> dict[str, object]:
        return {
            "kind": str(self.kind),
            "start_frame": self.start_frame,
            "end_frame_exclusive": self.end_frame,
            "start_s": self.start_s(rate),
            "end_s": self.end_s(rate),
        }

    def describe_position(self, rate: Fraction) -> str:
        frames = f"第 {self.start_frame}～{self.end_frame - 1} 幀"
        return f"{frames}（{self.start_s(rate):.3f}～{self.end_s(rate):.3f} 秒）"


def source_indices(frame_count: int, edit: Edit | None) -> list[int]:
    indices = list(range(frame_count))
    if edit is None:
        return indices
    return indices[: edit.start_frame] + edit.replacement_indices + indices[edit.end_frame :]
