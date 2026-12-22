import re
import subprocess
import weakref
from collections.abc import Callable
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import av
import cv2
import numpy as np
import pytest

from detectors.errors import ERROR_MESSAGES, ErrorCode, VideoError
from detectors.video import iter_frames, probe_video
from tests.video_factory import packet_offsets, write_audio_only, write_video

NTSC = Fraction(30_000, 1001)


def drop_one_frame(frame_count: int, dropped: int, ticks: int) -> list[int]:
    return [(i if i < dropped else i + 1) * ticks for i in range(frame_count)]


@pytest.mark.parametrize("rate", [Fraction(30), NTSC, Fraction(25)])
def test_cfr_video_yields_one_increasing_timestamp_per_frame(
    tmp_path: Path, rate: Fraction
) -> None:
    path = write_video(tmp_path / "clip.mp4", frame_count=45, rate=rate)

    info = probe_video(path)
    frames = list(iter_frames(path))

    assert (info.width, info.height, info.frame_count) == (320, 180, 45)
    assert info.fps == pytest.approx(float(rate), abs=1e-9)
    assert info.duration_s == pytest.approx(float(45 / rate))
    assert info.pts_s[0] == 0
    assert info.pts_s == pytest.approx([float(i / rate) for i in range(45)])
    assert [frame.index for frame in frames] == list(range(45))
    assert tuple(frame.pts_s for frame in frames) == info.pts_s
    adjacent = list(pairwise(info.pts_s))
    assert len(adjacent) == 44
    assert all(previous < current for previous, current in adjacent)


def test_ntsc_timestamps_rounded_to_milliseconds_are_not_vfr(tmp_path: Path) -> None:
    path = write_video(
        tmp_path / "clip.mp4",
        frame_count=300,
        rate=NTSC,
        pts=[round(i * 1000 / NTSC) for i in range(300)],
        time_base=Fraction(1, 1000),
        timescale=1000,
    )

    info = probe_video(path)

    assert info.fps == pytest.approx(float(NTSC), abs=1e-9)
    assert info.frame_count == 300


def test_time_base_equal_to_frame_period_is_accepted(tmp_path: Path) -> None:
    path = write_video(tmp_path / "clip.mp4", timescale=30)

    assert probe_video(path).fps == 30


def test_timeline_starts_at_zero_when_first_pts_is_offset(tmp_path: Path) -> None:
    path = write_video(tmp_path / "clip.mp4", pts=range(15, 45))

    assert probe_video(path).pts_s == pytest.approx([i / 30 for i in range(30)])


def test_frames_are_yielded_in_display_order(tmp_path: Path) -> None:
    path = write_video(tmp_path / "clip.mp4", frame_count=40)

    brightness = [float(frame.gray[90:].mean()) for frame in iter_frames(path)]

    assert all(previous < current for previous, current in pairwise(brightness))


@pytest.mark.parametrize(
    ("options", "expected"),
    [
        pytest.param(
            {"pts": [i * 500 + (i % 2) * 200 for i in range(30)], "time_base": Fraction(1, 15_000)},
            ErrorCode.VFR_UNSUPPORTED,
            id="alternating_intervals",
        ),
        pytest.param(
            {"pts": drop_one_frame(30, 15, 1)}, ErrorCode.VFR_UNSUPPORTED, id="gap_in_middle"
        ),
        pytest.param({"pts": drop_one_frame(30, 29, 1)}, ErrorCode.VFR_UNSUPPORTED, id="gap_last"),
        pytest.param(
            {"frame_count": 300, "pts": drop_one_frame(300, 150, 1), "timescale": 30},
            ErrorCode.VFR_UNSUPPORTED,
            id="gap_with_coarse_time_base",
        ),
        pytest.param({"frame_count": 16}, ErrorCode.VIDEO_TOO_SHORT, id="sixteen_frames"),
        pytest.param(
            {"frame_count": 1201, "rate": Fraction(10), "size": (64, 64)},
            ErrorCode.VIDEO_TOO_LONG,
            id="over_120_seconds",
        ),
        pytest.param({"codec": "mpeg4"}, ErrorCode.UNSUPPORTED_FORMAT, id="mpeg4_codec"),
        pytest.param({"codec": "libx265"}, ErrorCode.UNSUPPORTED_FORMAT, id="hevc_codec"),
        pytest.param({"delayed_packet": 10}, ErrorCode.TIMESTAMP_INVALID, id="duplicate_pts"),
    ],
)
def test_unsupported_video_is_rejected_with_matching_code(
    tmp_path: Path, options: dict, expected: ErrorCode
) -> None:
    path = write_video(tmp_path / "clip.mp4", **options)

    with pytest.raises(VideoError) as caught:
        probe_video(path)

    assert caught.value.code == expected


@pytest.mark.parametrize("name", ["clip.mkv", "clip.mov"])
def test_non_mp4_container_is_rejected_even_when_renamed(tmp_path: Path, name: str) -> None:
    path = write_video(tmp_path / name).rename(tmp_path / "renamed.mp4")

    with pytest.raises(VideoError) as caught:
        probe_video(path)

    assert caught.value.code == ErrorCode.UNSUPPORTED_FORMAT


@pytest.mark.parametrize("read", [probe_video, lambda path: list(iter_frames(path))])
def test_audio_only_file_reports_no_video_stream(
    tmp_path: Path, read: Callable[[Path], object]
) -> None:
    path = write_audio_only(tmp_path / "audio.mp4")

    with pytest.raises(VideoError) as caught:
        read(path)

    assert caught.value.code == ErrorCode.NO_VIDEO_STREAM


def corrupt_header(data: bytes, offsets: list[int]) -> bytes:
    return b"not a video" * 100


def empty(data: bytes, offsets: list[int]) -> bytes:
    return b""


def truncate_inside_packet(data: bytes, offsets: list[int]) -> bytes:
    return data[: offsets[30] + 5]


def truncate_between_packets(data: bytes, offsets: list[int]) -> bytes:
    return data[: offsets[30]]


def erase_packets(data: bytes, offsets: list[int]) -> bytes:
    start, stop = offsets[20], offsets[30]
    return data[:start] + bytes(stop - start) + data[stop:]


@pytest.mark.parametrize("read", [probe_video, lambda path: list(iter_frames(path))])
@pytest.mark.parametrize(
    "damage",
    [corrupt_header, empty, truncate_inside_packet, truncate_between_packets, erase_packets],
)
def test_damaged_file_reports_decode_failed(
    tmp_path: Path,
    damage: Callable[[bytes, list[int]], bytes],
    read: Callable[[Path], object],
) -> None:
    source = write_video(tmp_path / "source.mp4", frame_count=60)
    path = tmp_path / "damaged.mp4"
    path.write_bytes(damage(source.read_bytes(), packet_offsets(source)))

    with pytest.raises(VideoError) as caught:
        read(path)

    assert caught.value.code == ErrorCode.DECODE_FAILED
    assert str(tmp_path) not in str(caught.value)
    assert path.name not in str(caught.value)


def test_missing_file_is_not_reported_as_damaged_video(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        probe_video(tmp_path / "missing.mp4")


@pytest.mark.parametrize(
    ("frame_count", "rate"), [(17, Fraction(30)), (1200, Fraction(10))], ids=["17_frames", "120_s"]
)
def test_video_at_accepted_limit_is_not_rejected(
    tmp_path: Path, frame_count: int, rate: Fraction
) -> None:
    path = write_video(tmp_path / "clip.mp4", frame_count=frame_count, rate=rate, size=(64, 64))

    assert probe_video(path).frame_count == frame_count


@pytest.mark.parametrize(
    ("size", "expected_shape"),
    [
        ((640, 360), (180, 320)),
        ((360, 640), (320, 180)),
        ((200, 100), (100, 200)),
        ((1000, 26), (8, 320)),
    ],
)
def test_frames_are_scaled_to_long_edge_320_without_enlarging(
    tmp_path: Path, size: tuple[int, int], expected_shape: tuple[int, int]
) -> None:
    path = write_video(tmp_path / "clip.mp4", size=size)

    frames = list(iter_frames(path))

    assert (probe_video(path).width, probe_video(path).height) == size
    for frame in frames:
        assert frame.rgb.shape == (*expected_shape, 3)
        assert frame.rgb.dtype == frame.gray.dtype == np.uint8
        np.testing.assert_array_equal(frame.gray, cv2.cvtColor(frame.rgb, cv2.COLOR_RGB2GRAY))
    red, green, blue = frames[0].rgb[0, 0].astype(int)
    assert red > 200 and green < 60 and blue < 60


@pytest.mark.parametrize("rotation", [90, 180, 270])
def test_rotated_video_matches_ffmpeg_display_orientation(tmp_path: Path, rotation: int) -> None:
    source = write_video(tmp_path / "source.mp4")
    rotated, upright = tmp_path / "rotated.mp4", tmp_path / "upright.mp4"
    ffmpeg = ["ffmpeg", "-v", "error"]
    subprocess.run(
        [*ffmpeg, "-display_rotation", str(rotation), "-i", source, "-c", "copy", rotated],
        check=True,
    )
    subprocess.run([*ffmpeg, "-i", rotated, upright], check=True)
    with av.open(str(upright)) as container:
        expected = next(container.decode(video=0)).to_ndarray(format="rgb24")

    info = probe_video(rotated)
    frame = next(iter_frames(rotated))

    assert (info.height, info.width) == expected.shape[:2]
    assert frame.rgb.shape == expected.shape
    assert np.abs(frame.rgb.astype(int) - expected).mean() < 5


def test_iter_frames_does_not_accumulate_frames(tmp_path: Path) -> None:
    path = write_video(tmp_path / "clip.mp4", frame_count=40)
    references: list[weakref.ref] = []
    peak = 0

    for frame in iter_frames(path):
        references.append(weakref.ref(frame.rgb))
        peak = max(peak, sum(reference() is not None for reference in references))

    assert len(references) == 40
    assert peak <= 2


def test_closing_iterator_early_releases_file(tmp_path: Path) -> None:
    path = write_video(tmp_path / "clip.mp4")
    frames = iter_frames(path)
    next(frames)

    frames.close()
    path.unlink()

    assert not path.exists()


def test_every_error_code_has_chinese_message_without_path() -> None:
    assert set(ERROR_MESSAGES) == set(ErrorCode)
    for message in ERROR_MESSAGES.values():
        assert re.search(r"[\u4e00-\u9fff]", message)
        assert "\\" not in message and ":/" not in message
