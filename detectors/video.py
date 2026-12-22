from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import av
import cv2
import numpy as np

from detectors.errors import ErrorCode, VideoError

MAX_DURATION_S = 120
MIN_FRAME_COUNT = 17
ANALYSIS_LONG_EDGE = 320
MP4_FORMAT_NAME = "mp4"
QUICKTIME_BRAND = "qt"
H264_CODEC_NAME = "h264"
QUANTIZATION_TOLERANCE_TICKS = 1
MIN_PERIOD_TICKS_FOR_TOLERANCE = 4


@dataclass(frozen=True)
class VideoInfo:
    width: int
    height: int
    fps: float
    frame_count: int
    duration_s: float
    pts_s: tuple[float, ...]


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
    if stream is None:
        raise VideoError(ErrorCode.NO_VIDEO_STREAM)
    if stream.codec_context.name != H264_CODEC_NAME:
        raise VideoError(ErrorCode.UNSUPPORTED_FORMAT)
    return stream


@contextmanager
def _open_video(path: Path) -> Iterator[tuple[av.container.InputContainer, av.VideoStream]]:
    try:
        with av.open(str(path), options={"protocol_whitelist": "file"}) as container:
            stream = _select_h264_stream(container)
            stream.thread_type = "AUTO"
            yield container, stream
    except (av.error.FileNotFoundError, av.error.PermissionError):
        raise
    except av.error.FFmpegError as error:
        raise VideoError(ErrorCode.DECODE_FAILED) from error


def _decode_frames(
    container: av.container.InputContainer, stream: av.VideoStream
) -> Iterator[av.VideoFrame]:
    packet_count = 0
    previous_pts: int | None = None
    for packet in container.demux(stream):
        if packet.size:
            packet_count += 1
        for frame in packet.decode():
            if frame.is_corrupt:
                raise VideoError(ErrorCode.DECODE_FAILED)
            if frame.pts is None or (previous_pts is not None and frame.pts <= previous_pts):
                raise VideoError(ErrorCode.TIMESTAMP_INVALID)
            if frame.rotation % 90:
                raise VideoError(ErrorCode.UNSUPPORTED_FORMAT)
            previous_pts = frame.pts
            yield frame
    if packet_count < stream.frames:
        raise VideoError(ErrorCode.DECODE_FAILED)


def _resolve_frame_rate(
    pts: Sequence[int], time_base: Fraction, declared_rates: Sequence[Fraction | None]
) -> Fraction:
    measured_period = Fraction(pts[-1] - pts[0], len(pts) - 1)
    tolerance = (
        QUANTIZATION_TOLERANCE_TICKS if measured_period >= MIN_PERIOD_TICKS_FOR_TOLERANCE else 0
    )

    def matches(period: Fraction) -> bool:
        return all(
            abs(value - pts[0] - index * period) <= tolerance for index, value in enumerate(pts)
        )

    if not matches(measured_period):
        raise VideoError(ErrorCode.VFR_UNSUPPORTED)
    for rate in declared_rates:
        if rate and matches(1 / (rate * time_base)):
            return rate
    return 1 / (measured_period * time_base)


def probe_video(path: Path) -> VideoInfo:
    pts: list[int] = []
    width = height = 0
    with _open_video(path) as (container, stream):
        time_base = stream.time_base
        declared_rates = (stream.guessed_rate, stream.average_rate)
        for frame in _decode_frames(container, stream):
            if not pts:
                width, height = frame.width, frame.height
                if frame.rotation % 180:
                    width, height = height, width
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
    rgb = frame.to_ndarray(format="rgb24")
    scale = ANALYSIS_LONG_EDGE / max(frame.width, frame.height)
    if scale < 1:
        size = (max(1, round(frame.width * scale)), max(1, round(frame.height * scale)))
        rgb = cv2.resize(rgb, size, interpolation=cv2.INTER_AREA)
    return np.ascontiguousarray(np.rot90(rgb, frame.rotation // 90))


def iter_frames(path: Path) -> Iterator[Frame]:
    with _open_video(path) as (container, stream):
        first_pts = 0
        for index, frame in enumerate(_decode_frames(container, stream)):
            if index == 0:
                first_pts = frame.pts
            rgb = _scaled_rgb(frame)
            yield Frame(
                index=index,
                pts_s=float((frame.pts - first_pts) * stream.time_base),
                rgb=rgb,
                gray=cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY),
            )
