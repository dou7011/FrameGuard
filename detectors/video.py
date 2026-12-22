from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import av
import cv2
import numpy as np
from av.stream import Disposition

from detectors.errors import ErrorCode, VideoError
from detectors.limits import MAX_DURATION_S, MIN_ANALYSIS_SHORT_EDGE, MIN_FRAME_COUNT
from detectors.mp4 import is_missing_fragment_index

ANALYSIS_LONG_EDGE = 320
MP4_FORMAT_NAME = "mp4"
QUICKTIME_BRAND = "qt"
H264_CODEC_NAME = "h264"
QUARTER_TURN_DEGREES = 90
ROUNDING_TOLERANCE_TICKS = 1
MILLISECOND = Fraction(1, 1000)
MIN_PERIOD_PER_TOLERANCE = 4
MAX_NOMINAL_RATE_DENOMINATOR = 1001


@dataclass(frozen=True)
class VideoInfo:
    width: int
    height: int
    fps: float
    frame_count: int
    duration_s: float
    pts_s: tuple[float, ...]

    @property
    def nominal_rate(self) -> Fraction:
        return Fraction(self.fps).limit_denominator(MAX_NOMINAL_RATE_DENOMINATOR)


@dataclass(frozen=True)
class Frame:
    index: int
    pts_s: float
    rgb: np.ndarray
    gray: np.ndarray


def _select_h264_stream(container: av.container.InputContainer) -> av.VideoStream:
    brand = container.metadata.get("major_brand", "").strip()
    if MP4_FORMAT_NAME not in container.format.name.split(",") or brand == QUICKTIME_BRAND:
        raise VideoError(ErrorCode.UNSUPPORTED_FORMAT)
    stream = container.streams.best("video")
    if stream is None or stream.disposition & Disposition.attached_pic:
        raise VideoError(ErrorCode.NO_VIDEO_STREAM)
    if stream.codec_context is None or stream.codec_context.name != H264_CODEC_NAME:
        raise VideoError(ErrorCode.UNSUPPORTED_FORMAT)
    return stream


@contextmanager
def _open_video(path: Path) -> Iterator[av.VideoStream]:
    try:
        with av.open(
            str(path), options={"protocol_whitelist": "file"}, metadata_errors="replace"
        ) as container:
            stream = _select_h264_stream(container)
            if is_missing_fragment_index(path):
                raise VideoError(ErrorCode.FRAGMENTS_INCOMPLETE)
            stream.thread_type = "AUTO"
            yield stream
    except (OSError, MemoryError):
        raise
    except av.error.FFmpegError as error:
        raise VideoError(ErrorCode.DECODE_FAILED) from error


def _quarter_turns(frame: av.VideoFrame) -> int:
    turns, remainder = divmod(frame.rotation, QUARTER_TURN_DEGREES)
    if remainder:
        raise VideoError(ErrorCode.ROTATION_UNSUPPORTED)
    return turns


def _display_size(frame: av.VideoFrame) -> tuple[int, int]:
    size = (frame.width, frame.height)
    return size[::-1] if _quarter_turns(frame) % 2 else size


def _upright_rgb(frame: av.VideoFrame) -> np.ndarray:
    rgb = frame.to_ndarray(format="rgb24")
    return np.ascontiguousarray(np.rot90(rgb, _quarter_turns(frame)))


def _ends_before_declared_duration(
    stream: av.VideoStream, frame_count: int, mean_frame_ticks: Fraction
) -> bool:
    missing_ticks = (stream.duration or 0) - frame_count * mean_frame_ticks
    return missing_ticks > mean_frame_ticks / 2


def _decode_frames(stream: av.VideoStream) -> Iterator[av.VideoFrame]:
    packet_count = packet_ticks = frame_count = 0
    previous_pts: int | None = None
    first_layout: tuple[int, int, int] | None = None
    for packet in stream.container.demux(stream):
        if packet.size:
            packet_count += 1
            packet_ticks += packet.duration or 0
        for frame in packet.decode():
            if frame.is_corrupt:
                raise VideoError(ErrorCode.DECODE_FAILED)
            if frame.pts is None or (previous_pts is not None and frame.pts <= previous_pts):
                raise VideoError(ErrorCode.TIMESTAMP_INVALID)
            layout = (frame.width, frame.height, _quarter_turns(frame))
            first_layout = first_layout or layout
            if layout != first_layout:
                raise VideoError(ErrorCode.RESOLUTION_CHANGED)
            previous_pts = frame.pts
            frame_count += 1
            yield frame
    if not packet_count:
        raise VideoError(ErrorCode.DECODE_FAILED)
    mean_frame_ticks = Fraction(packet_ticks, packet_count)
    if packet_count < stream.frames and _ends_before_declared_duration(
        stream, frame_count, mean_frame_ticks
    ):
        raise VideoError(ErrorCode.DECODE_FAILED)


def _is_rounded_to_milliseconds(offsets: Sequence[int], millisecond_ticks: Fraction) -> bool:
    return all(
        abs(offset - round(offset / millisecond_ticks) * millisecond_ticks)
        <= ROUNDING_TOLERANCE_TICKS
        for offset in offsets
    )


def _timestamp_tolerance(
    offsets: Sequence[int], time_base: Fraction, period: Fraction
) -> Fraction | int:
    millisecond_ticks = MILLISECOND / time_base
    remux_tolerance = millisecond_ticks + ROUNDING_TOLERANCE_TICKS
    if (
        millisecond_ticks > 1
        and period >= MIN_PERIOD_PER_TOLERANCE * remux_tolerance
        and _is_rounded_to_milliseconds(offsets, millisecond_ticks)
    ):
        return remux_tolerance
    if period >= MIN_PERIOD_PER_TOLERANCE * ROUNDING_TOLERANCE_TICKS:
        return ROUNDING_TOLERANCE_TICKS
    return 0


def _resolve_frame_rate(
    pts: Sequence[int], time_base: Fraction, declared_rates: Sequence[Fraction | None]
) -> Fraction:
    offsets = [value - pts[0] for value in pts]
    measured_period = Fraction(offsets[-1], len(offsets) - 1)
    tolerance = _timestamp_tolerance(offsets, time_base, measured_period)

    def matches(period: Fraction) -> bool:
        return all(abs(value - index * period) <= tolerance for index, value in enumerate(offsets))

    if not matches(measured_period):
        raise VideoError(ErrorCode.VFR_UNSUPPORTED)
    for rate in declared_rates:
        if rate and matches(1 / (rate * time_base)):
            return rate
    return 1 / (measured_period * time_base)


def _analysis_size(width: int, height: int) -> tuple[int, int]:
    scale = min(1, ANALYSIS_LONG_EDGE / max(width, height))
    return max(1, round(width * scale)), max(1, round(height * scale))


def check_container(path: Path) -> None:
    with _open_video(path):
        pass


def probe_video(path: Path, on_frame: Callable[[], None] = lambda: None) -> VideoInfo:
    pts: list[int] = []
    width = height = 0
    with _open_video(path) as stream:
        time_base = stream.time_base
        declared_rates = (stream.guessed_rate, stream.average_rate)
        for frame in _decode_frames(stream):
            on_frame()
            if not pts:
                width, height = _display_size(frame)
                if min(_analysis_size(width, height)) < MIN_ANALYSIS_SHORT_EDGE:
                    raise VideoError(ErrorCode.FRAME_TOO_NARROW)
            pts.append(frame.pts)
            if (pts[-1] - pts[0]) * time_base >= MAX_DURATION_S:
                raise VideoError(ErrorCode.VIDEO_TOO_LONG)
    if len(pts) < MIN_FRAME_COUNT:
        raise VideoError(ErrorCode.VIDEO_TOO_SHORT)

    rate = _resolve_frame_rate(pts, time_base, declared_rates)
    duration = len(pts) / rate
    if duration > MAX_DURATION_S:
        raise VideoError(ErrorCode.VIDEO_TOO_LONG)
    return VideoInfo(
        width=width,
        height=height,
        fps=float(rate),
        frame_count=len(pts),
        duration_s=float(duration),
        pts_s=tuple(float((value - pts[0]) * time_base) for value in pts),
    )


def _scaled_rgb(frame: av.VideoFrame) -> np.ndarray:
    rgb = _upright_rgb(frame)
    height, width = rgb.shape[:2]
    size = _analysis_size(width, height)
    if size == (width, height):
        return rgb
    return cv2.resize(rgb, size, interpolation=cv2.INTER_AREA)


def iter_full_size_images(path: Path) -> Iterator[np.ndarray]:
    with _open_video(path) as stream:
        for frame in _decode_frames(stream):
            yield _upright_rgb(frame)


def iter_frames(path: Path) -> Iterator[Frame]:
    with _open_video(path) as stream:
        first_pts = 0
        for index, frame in enumerate(_decode_frames(stream)):
            if index == 0:
                first_pts = frame.pts
            rgb = _scaled_rgb(frame)
            yield Frame(
                index=index,
                pts_s=float((frame.pts - first_pts) * stream.time_base),
                rgb=rgb,
                gray=cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY),
            )
