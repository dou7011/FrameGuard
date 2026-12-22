import subprocess
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path

import av
import cv2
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
    duplicate_pts_at: int | None = None,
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
        if duplicate_pts_at is not None:
            stream.codec_context.max_b_frames = 0
        packets = []
        for index in range(frame_count):
            frame = av.VideoFrame.from_ndarray(paint_frame(index, width, height), format="rgb24")
            frame.pts = index if pts is None else pts[index]
            frame.time_base = base
            packets.extend(stream.encode(frame))
        packets.extend(stream.encode())
        if duplicate_pts_at is not None:
            packets[duplicate_pts_at].pts = packets[duplicate_pts_at + 1].pts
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


def run_ffmpeg(*arguments: str | Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", *arguments], check=True)


def remux(source: Path, target: Path, *output_options: str) -> Path:
    run_ffmpeg("-i", source, "-c", "copy", *output_options, target)
    return target


def remux_through_mkv(source: Path, target: Path) -> Path:
    return remux(remux(source, source.with_suffix(".mkv")), target)


def write_fragmented(source: Path, target: Path) -> Path:
    fragments = ("-movflags", "frag_keyframe+empty_moov", "-frag_duration", "500000")
    return remux(source, target, *fragments)


def join_videos(parts: Sequence[Path], target: Path) -> Path:
    streams = [remux(part, part.with_suffix(".ts")) for part in parts]
    listing = target.with_suffix(".txt")
    listing.write_text("".join(f"file '{stream.name}'\n" for stream in streams), encoding="utf-8")
    run_ffmpeg("-f", "concat", "-i", listing, "-c", "copy", target)
    return target


def write_audio_with_cover(path: Path) -> Path:
    audio = write_audio_only(path.with_suffix(".m4a"))
    cover = path.with_suffix(".png")
    cover.write_bytes(cv2.imencode(".png", paint_frame(0, 64, 64))[1].tobytes())
    mapping = ("-map", "0", "-map", "1", "-c", "copy", "-disposition:v:0", "attached_pic")
    run_ffmpeg("-i", audio, "-i", cover, *mapping, path)
    return path


def shorten_edit_list(source: Path, target: Path, duration_ms: int) -> Path:
    data = bytearray(source.read_bytes())
    duration_offset = data.index(b"elst") + 12
    data[duration_offset : duration_offset + 4] = duration_ms.to_bytes(4)
    target.write_bytes(data)
    return target


def packet_offsets(path: Path) -> list[int]:
    with av.open(str(path)) as container:
        return [packet.pos for packet in container.demux(video=0) if packet.size]
