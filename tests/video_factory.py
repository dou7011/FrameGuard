from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path

import av
import numpy as np


def paint_frame(index: int, width: int, height: int) -> np.ndarray:
    image = np.zeros((height, width, 3), dtype=np.uint8)
    image[:, :] = (40 + index * 2 % 160,) * 3
    image[: height // 4, : width // 4] = (255, 0, 0)
    return image


def write_video(
    path: Path,
    frame_count: int = 30,
    rate: Fraction = Fraction(30),
    size: tuple[int, int] = (320, 180),
    codec: str = "libx264",
    pts: Sequence[int] | None = None,
    time_base: Fraction | None = None,
    timescale: int | None = None,
    delayed_packet: int | None = None,
) -> Path:
    width, height = size
    base = time_base or 1 / rate
    muxer_options = {"movflags": "faststart"}
    if timescale is not None:
        muxer_options["video_track_timescale"] = str(timescale)
    with av.open(str(path), "w", options=muxer_options) as container:
        stream = container.add_stream(codec, rate=rate)
        stream.width, stream.height, stream.pix_fmt = width, height, "yuv420p"
        stream.codec_context.time_base = base
        if delayed_packet is not None:
            stream.codec_context.max_b_frames = 0
        packets = []
        for index in range(frame_count):
            frame = av.VideoFrame.from_ndarray(paint_frame(index, width, height), format="rgb24")
            frame.pts = index if pts is None else pts[index]
            frame.time_base = base
            packets.extend(stream.encode(frame))
        packets.extend(stream.encode())
        if delayed_packet is not None:
            packets[delayed_packet].pts = packets[delayed_packet + 1].pts
        for packet in packets:
            container.mux(packet)
    return path


def write_audio_only(path: Path) -> Path:
    sample_rate = 44_100
    with av.open(str(path), "w") as container:
        stream = container.add_stream("aac", rate=sample_rate)
        silence = np.zeros((1, sample_rate), dtype=np.float32)
        frame = av.AudioFrame.from_ndarray(silence, format="fltp", layout="mono")
        frame.sample_rate = sample_rate
        frame.pts = 0
        for packet in [*stream.encode(frame), *stream.encode()]:
            container.mux(packet)
    return path


def packet_offsets(path: Path) -> list[int]:
    with av.open(str(path)) as container:
        return [packet.pos for packet in container.demux(video=0) if packet.size]
