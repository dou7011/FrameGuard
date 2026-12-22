import subprocess
from collections.abc import Callable, Sequence
from fractions import Fraction
from pathlib import Path

import av
import cv2
import numpy as np

INDEX_BITS = 10
PAUSE_START = 40
PAUSE_END = 85
EARLY_WALK_END = 60


def paint_frame(index: int, width: int, height: int) -> np.ndarray:
    image = np.zeros((height, width, 3), dtype=np.uint8)
    image[:, :] = (40 + index * 2 % 160,) * 3
    image[: height // 4, : width // 4] = (255, 0, 0)
    return image


def paint_indexed_frame(index: int, width: int, height: int) -> np.ndarray:
    image = np.full((height, width, 3), 90, dtype=np.uint8)
    cell = width // INDEX_BITS
    for bit in range(INDEX_BITS):
        if index >> bit & 1:
            image[: height // 6, bit * cell : (bit + 1) * cell] = 220
    left = index * 3 % (width - 20)
    image[height // 2 : height // 2 + 40, left : left + 20] = (200, 60, 60)
    return image


def read_frame_index(rgb: np.ndarray) -> int:
    height, width = rgb.shape[:2]
    cell = width // INDEX_BITS
    row = rgb[height // 12].mean(axis=1)
    return sum(int(row[bit * cell + cell // 2] > 155) << bit for bit in range(INDEX_BITS))


def paint_static_frame(index: int, width: int, height: int) -> np.ndarray:
    return paint_indexed_frame(0, width, height)


def gray_to_rgb(gray: np.ndarray) -> np.ndarray:
    return np.repeat(gray.clip(0, 255).astype(np.uint8)[:, :, None], 3, axis=2)


def grainy_background(index: int, width: int, height: int) -> np.ndarray:
    noise = np.random.default_rng(index).normal(0, 3, (height, width))
    texture = np.random.default_rng(0).integers(70, 130, (height // 10 + 1, width // 10 + 1))
    return np.kron(texture, np.ones((10, 10)))[:height, :width] + noise


def paint_small_walker(index: int, width: int, height: int) -> np.ndarray:
    gray = grainy_background(index, width, height)
    left = 20 + index % (width - 40)
    gray[height // 2 : height // 2 + 16, left : left + 7] = 185
    return gray_to_rgb(gray)


def paint_textured_walker(index: int, width: int, height: int) -> np.ndarray:
    gray = grainy_background(index, width, height)
    texture = np.random.default_rng(5).integers(150, 230, (height // 3, width // 10))
    left = 5 + index * 3 // 2
    gray[height // 3 : height // 3 * 2, left : left + width // 10] = texture
    return gray_to_rgb(gray)


def paint_slow_grainy_walker(index: int, width: int, height: int) -> np.ndarray:
    gray = grainy_background(index, width, height)
    left = 20 + index // 5
    gray[80:120, left : left + 20] = 200
    return gray_to_rgb(gray)


def paint_walker_with_pause(index: int, width: int, height: int) -> np.ndarray:
    image = np.full((height, width, 3), 90, dtype=np.uint8)
    moved = min(index, PAUSE_START) + max(0, index - PAUSE_END)
    left = moved * 3 % (width - 20)
    image[height // 2 : height // 2 + 40, left : left + 20] = 220
    return image


def paint_soft_drifter(index: int, width: int, height: int) -> np.ndarray:
    rows, columns = np.mgrid[:height, :width]
    distance = (columns - 60 - index) ** 2 + (rows - height / 2) ** 2
    return gray_to_rgb(90 + 100 * np.exp(-distance / 800))


def paint_early_walker(index: int, width: int, height: int) -> np.ndarray:
    gray = np.full((height, width), 90.0)
    left = 20 + min(index, EARLY_WALK_END) * 3
    gray[80:120, left : left + 20] = 220
    return gray_to_rgb(gray)


def paint_low_contrast_walker(index: int, width: int, height: int) -> np.ndarray:
    gray = np.full((height, width), 90.0)
    left = 10 + index % (width - 40)
    gray[80:120, left : left + 20] = 102
    return gray_to_rgb(gray)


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
    paint: Callable[[int, int, int], np.ndarray] = paint_frame,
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
            frame = av.VideoFrame.from_ndarray(paint(index, width, height), format="rgb24")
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


def decode_full_size(path: Path) -> list[np.ndarray]:
    with av.open(str(path)) as container:
        return [frame.to_ndarray(format="rgb24") for frame in container.decode(video=0)]
