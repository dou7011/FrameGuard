import csv
import errno
import json
import shutil
from pathlib import Path

import pytest

from detectors.errors import ERROR_MESSAGES, ErrorCode, VideoError
from detectors.video import iter_frames, probe_video
from experiments.prepare_cases import main, write_clip
from tests.video_factory import (
    paint_indexed_frame,
    paint_static_frame,
    read_frame_index,
    write_video,
)

CLIP_FRAMES = 300
CLIP_FIRST_FRAME = 60


def run_command(root: Path) -> int:
    return main(["--input", str(root / "download"), "--output", str(root / "output")])


def make_folders(root: Path) -> None:
    for name in ("download", "output"):
        (root / name).mkdir()
        (root / name / ".gitkeep").touch()


def read_answers(output: Path) -> list[dict[str, str]]:
    with (output / "answers.csv").open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def read_answer(output: Path, variant: str) -> tuple[dict[str, str], list[dict]]:
    document = json.loads((output / "annotations.json").read_text(encoding="utf-8"))
    [entry] = [entry for entry in document["versions"] if entry["variant"] == variant]
    file_name = Path(entry["file"]).name
    [answer] = [answer for answer in read_answers(output) if answer["影片檔名"] == file_name]
    return answer, entry["events"]


@pytest.fixture(scope="module")
def prepared_cases(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("cases")
    make_folders(root)
    write_video(root / "download/62217-502889166.mp4", frame_count=480, paint=paint_indexed_frame)
    (root / "download/notes.mov").write_bytes(b"not a video")
    assert run_command(root) == 0
    return root / "output"


def test_one_command_creates_seven_videos_from_an_unrenamed_download(prepared_cases: Path) -> None:
    assert len(list((prepared_cases / "videos").glob("*.mp4"))) == 7


def test_clip_is_ten_seconds_starting_at_the_second_second(prepared_cases: Path) -> None:
    normal = next((prepared_cases / "videos").glob("*_normal.mp4"))
    indices = [read_frame_index(frame.rgb) for frame in iter_frames(normal)]
    assert indices == list(range(CLIP_FIRST_FRAME, CLIP_FIRST_FRAME + CLIP_FRAMES))


def test_answer_table_lists_every_video_with_its_original_name(prepared_cases: Path) -> None:
    answers = read_answers(prepared_cases)
    videos = {path.name for path in (prepared_cases / "videos").glob("*.mp4")}
    assert {answer["影片檔名"] for answer in answers} == videos
    assert {answer["原始影片"] for answer in answers} == {"62217-502889166.mp4"}


def test_answer_of_unmodified_video_has_no_position(prepared_cases: Path) -> None:
    answer, events = read_answer(prepared_cases, "normal")
    assert events == []
    assert (answer["修改內容"], answer["正確位置"]) == ("沒有修改", "")


@pytest.mark.parametrize("length", [5, 15, 30])
def test_deletion_answer_names_the_frames_around_the_junction(
    prepared_cases: Path, length: int
) -> None:
    answer, [event] = read_answer(prepared_cases, f"deletion_{length}")
    frame = event["frame"]
    assert answer["修改內容"] == f"刪幀（{length} 幀）"
    assert answer["正確位置"] == f"第 {frame - 1}、{frame} 幀之間（{event['start_s']:.3f} 秒）"


@pytest.mark.parametrize("length", [15, 30, 60])
def test_freeze_answer_names_the_first_and_last_frozen_frames(
    prepared_cases: Path, length: int
) -> None:
    answer, [event] = read_answer(prepared_cases, f"freeze_{length}")
    first, last = event["start_frame"], event["end_frame_exclusive"] - 1
    seconds = f"{event['start_s']:.3f}～{event['end_s']:.3f} 秒"
    assert answer["修改內容"] == f"凍結（{length} 幀）"
    assert answer["正確位置"] == f"第 {first}～{last} 幀（{seconds}）"


def test_output_folder_with_content_is_refused_and_kept(
    prepared_cases: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    make_folders(tmp_path)
    shutil.copy(next((prepared_cases / "videos").glob("*_normal.mp4")), tmp_path / "download")
    kept = tmp_path / "output/annotations.json"
    kept.write_text("既有答案", encoding="utf-8")
    assert run_command(tmp_path) == 1
    message = capsys.readouterr().err
    assert str(tmp_path / "output") in message
    assert "清空" in message
    assert kept.read_text(encoding="utf-8") == "既有答案"


def test_empty_download_folder_is_reported(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    make_folders(tmp_path)
    assert run_command(tmp_path) == 1
    assert "找不到原始來源" in capsys.readouterr().err


def test_only_unusable_videos_are_reported_with_reason(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    make_folders(tmp_path)
    (tmp_path / "download/broken.mp4").write_bytes(b"not a video")
    assert run_command(tmp_path) == 1
    printed = capsys.readouterr()
    assert "未採用來源 broken.mp4" in printed.out
    assert "沒有可用的影片" in printed.err


def test_file_other_than_mp4_is_refused(tmp_path: Path) -> None:
    source = tmp_path / "clip.mov"
    source.write_bytes(b"not a video")
    with pytest.raises(VideoError, match=ERROR_MESSAGES[ErrorCode.UNSUPPORTED_FORMAT]):
        write_clip(source, tmp_path / "clip.mp4")


@pytest.mark.parametrize(
    ("size", "expected"),
    [((1920, 1080), (1280, 720)), ((1080, 1920), (720, 1280)), ((640, 360), (640, 360))],
)
def test_clip_is_reduced_to_720p_but_never_enlarged(
    tmp_path: Path, size: tuple[int, int], expected: tuple[int, int]
) -> None:
    source = write_video(tmp_path / "source.mp4", frame_count=20, size=size)
    write_clip(source, tmp_path / "clip.mp4")
    info = probe_video(tmp_path / "clip.mp4")
    assert (info.width, info.height) == expected


@pytest.mark.parametrize(("frame_count", "first"), [(310, 10), (120, 0)])
def test_short_video_uses_as_many_frames_as_possible(
    tmp_path: Path, frame_count: int, first: int
) -> None:
    source = write_video(
        tmp_path / "source.mp4", frame_count=frame_count, paint=paint_indexed_frame
    )
    write_clip(source, tmp_path / "clip.mp4")
    indices = [read_frame_index(frame.rgb) for frame in iter_frames(tmp_path / "clip.mp4")]
    assert indices == list(range(first, frame_count))


def test_failed_answer_table_leaves_nothing_and_same_command_can_run_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    make_folders(tmp_path)
    write_video(tmp_path / "download/clip.mp4", frame_count=50, paint=paint_indexed_frame)

    def fill_disk(dataset: object, path: Path) -> None:
        path.write_bytes(b"partial")
        raise OSError(errno.ENOSPC, "No space left on device")

    with monkeypatch.context() as patch:
        patch.setattr("experiments.prepare_cases._write_answers", fill_disk)
        failed = run_command(tmp_path)

    assert failed == 1
    assert "請確認磁碟空間" in capsys.readouterr().err
    assert [path.name for path in (tmp_path / "output").iterdir()] == [".gitkeep"]
    assert run_command(tmp_path) == 0
    assert (tmp_path / "output/answers.csv").exists()


def test_answer_table_marks_edits_that_cannot_be_seen(tmp_path: Path) -> None:
    make_folders(tmp_path)
    write_video(tmp_path / "download/still.mp4", frame_count=120, paint=paint_static_frame)
    assert run_command(tmp_path) == 0
    notes = {answer["修改內容"]: answer["備註"] for answer in read_answers(tmp_path / "output")}
    assert notes.pop("沒有修改") == ""
    assert notes
    assert all("看不出變化" in note for note in notes.values())
