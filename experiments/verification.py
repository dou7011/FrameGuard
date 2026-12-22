from collections.abc import Sequence
from dataclasses import dataclass, replace
from itertools import pairwise
from pathlib import Path

import cv2
import numpy as np

from detectors.errors import VideoError
from detectors.video import probe_video
from experiments.edits import CHANGED_GRAY_LEVEL, Edit, has_visible_change, source_indices
from experiments.reasons import Reason, ReasonCode
from experiments.sources import SourceFrames, load_grays

MAX_REENCODE_DIFF = 6.0
GRAIN_KERNEL = (3, 3)
MIN_DISTINCT_PIXELS = 8
MIN_WRONG_FRAME_ERROR_RATIO = 2.0


@dataclass(frozen=True)
class Verification:
    mismatch: Reason | None = None
    is_position_confirmed: bool | None = None


@dataclass(frozen=True)
class GrayFrames:
    raw: Sequence[np.ndarray]
    smooth: Sequence[np.ndarray]

    @classmethod
    def of(cls, grays: Sequence[np.ndarray]) -> "GrayFrames":
        return cls(grays, [cv2.GaussianBlur(gray, GRAIN_KERNEL, 0) for gray in grays])


def _is_clearly_other_frame(output: np.ndarray, expected: np.ndarray, other: np.ndarray) -> bool:
    distinct = cv2.absdiff(expected, other) > CHANGED_GRAY_LEVEL
    if np.count_nonzero(distinct) < MIN_DISTINCT_PIXELS:
        return False
    expected_error = cv2.absdiff(output, expected)[distinct].mean()
    other_error = cv2.absdiff(output, other)[distinct].mean()
    return bool(expected_error > other_error * MIN_WRONG_FRAME_ERROR_RATIO)


def _has_expected_content(outputs: GrayFrames, sources: GrayFrames, edit: Edit | None) -> bool:
    frame_count = len(sources.raw)
    shifts = {1, edit.length} if edit else {1}
    for position, index in enumerate(source_indices(frame_count, edit)):
        if cv2.absdiff(outputs.raw[position], sources.raw[index]).mean() > MAX_REENCODE_DIFF:
            return False
        others = {index + shift for shift in shifts} | {index - shift for shift in shifts}
        if any(
            _is_clearly_other_frame(
                outputs.smooth[position], sources.smooth[index], sources.smooth[other]
            )
            for other in others
            if 0 <= other < frame_count
        ):
            return False
    return True


def _rejects_neighboring_answers(outputs: GrayFrames, sources: GrayFrames, edit: Edit) -> bool:
    neighbors = [replace(edit, start_frame=edit.start_frame + shift) for shift in (-1, 1)]
    return not any(_has_expected_content(outputs, sources, neighbor) for neighbor in neighbors)


def verify_video(path: Path, frames: SourceFrames, edit: Edit | None) -> Verification:
    expected = frames.source.info
    try:
        info = probe_video(path)
        grays = load_grays(path)
    except VideoError as error:
        return Verification(Reason.from_video_error(error))
    if (info.width, info.height, info.nominal_rate) != (
        expected.width,
        expected.height,
        expected.nominal_rate,
    ):
        return Verification(Reason.of(ReasonCode.STREAM_MISMATCH))
    if len(grays) != len(source_indices(expected.frame_count, edit)):
        return Verification(Reason.of(ReasonCode.FRAME_COUNT_MISMATCH))
    outputs, sources = GrayFrames.of(grays), GrayFrames.of(frames.grays)
    if not _has_expected_content(outputs, sources, edit):
        return Verification(Reason.of(ReasonCode.CONTENT_MISMATCH))
    if edit is None:
        return Verification()
    frozen = [grays[position] for position in edit.static_range]
    if any(has_visible_change(*pair) for pair in pairwise(frozen)):
        return Verification(Reason.of(ReasonCode.FREEZE_NOT_STATIC))
    return Verification(is_position_confirmed=_rejects_neighboring_answers(outputs, sources, edit))
