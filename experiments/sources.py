from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

import numpy as np

from detectors.errors import ErrorCode, VideoError
from detectors.video import VideoInfo, iter_frames, probe_video
from experiments.edits import has_visible_change
from experiments.files import hash_file
from experiments.reasons import Reason, ReasonCode

SOURCE_ID_LENGTH = 12
VIDEO_SUFFIX = ".mp4"
SYSTEM_FILE_NAMES = {"thumbs.db", "desktop.ini"}


@dataclass(frozen=True)
class Source:
    path: Path
    source_id: str
    info: VideoInfo


@dataclass(frozen=True)
class SourceFrames:
    source: Source
    grays: Sequence[np.ndarray]
    active_pairs: Sequence[bool]


def load_grays(path: Path) -> list[np.ndarray]:
    return [frame.gray for frame in iter_frames(path)]


def probe_source(path: Path) -> VideoInfo:
    if not is_supported_file(path):
        raise VideoError(ErrorCode.UNSUPPORTED_FORMAT)
    return probe_video(path)


def inspect_source(path: Path) -> Source:
    info = probe_source(path)
    return Source(path, hash_file(path)[:SOURCE_ID_LENGTH], info)


def load_source_frames(source: Source) -> SourceFrames:
    grays = load_grays(source.path)
    return SourceFrames(source, grays, [has_visible_change(*pair) for pair in pairwise(grays)])


def list_source_files(input_dir: Path) -> list[Path]:
    if not input_dir.is_dir():
        return []
    return sorted(
        path
        for path in input_dir.iterdir()
        if path.is_file()
        and not path.name.startswith(".")
        and path.name.lower() not in SYSTEM_FILE_NAMES
    )


def is_supported_file(path: Path) -> bool:
    return path.suffix.lower() == VIDEO_SUFFIX


def inspect_sources(paths: Sequence[Path]) -> tuple[list[Source], dict[str, Reason]]:
    accepted: dict[str, Source] = {}
    rejected: dict[str, Reason] = {}
    for path in paths:
        try:
            source = inspect_source(path)
        except VideoError as error:
            rejected[path.name] = Reason.from_video_error(error)
            continue
        if source.source_id in accepted:
            rejected[path.name] = Reason.of(ReasonCode.DUPLICATE_SOURCE)
        elif source.info.width % 2 or source.info.height % 2:
            rejected[path.name] = Reason.of(ReasonCode.ODD_DIMENSIONS)
        else:
            accepted[source.source_id] = source
    return list(accepted.values()), rejected
