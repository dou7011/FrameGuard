import ast
import errno
import hashlib
import json
import random
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import numpy as np
import pytest

from detectors.errors import ERROR_MESSAGES, ErrorCode
from detectors.video import iter_frames, probe_video
from experiments import frame_clips
from experiments.dataset import DatasetError
from experiments.edits import Deletion, Edit, Freeze
from experiments.generate_test import (
    generate_dataset,
    generate_designated_dataset,
    main,
)
from experiments.placement import choose_placement
from experiments.reasons import REASON_MESSAGES, Reason, ReasonCode
from experiments.sources import inspect_source, load_source_frames
from experiments.splits import assign_splits
from experiments.verification import verify_video
from tests.video_factory import (
    EARLY_WALK_END,
    paint_early_walker,
    paint_indexed_frame,
    paint_low_contrast_walker,
    paint_slow_grainy_walker,
    paint_small_walker,
    paint_soft_drifter,
    paint_static_frame,
    paint_walker_with_pause,
    read_frame_index,
    write_video,
)

DETECTORS_DIR = Path(__file__).parents[2] / "detectors"
VARIANT_FRAME_COUNTS = {
    "normal": 300,
    "deletion_5": 295,
    "deletion_15": 285,
    "deletion_30": 270,
    "freeze_15": 300,
    "freeze_30": 300,
    "freeze_60": 300,
}


def write_source(
    folder: Path,
    name: str = "clip.mp4",
    frame_count: int = 300,
    rate: Fraction = Fraction(30),
    size: tuple[int, int] = (320, 180),
    paint: Callable[[int, int, int], np.ndarray] = paint_indexed_frame,
) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    return write_video(folder / name, frame_count=frame_count, rate=rate, size=size, paint=paint)


def always_visible(start: int) -> bool:
    return True


def load_document(output: Path, name: str) -> dict:
    return json.loads((output / name).read_text(encoding="utf-8"))


def load_annotations(output: Path) -> dict[str, dict]:
    return {
        entry["variant"]: entry for entry in load_document(output, "annotations.json")["versions"]
    }


def generate(root: Path, tune_sources: int = 5) -> dict:
    generate_dataset(root / "original", root / "out", 42, tune_sources)
    return load_document(root / "out", "manifest.json")


def modified_versions(manifest: dict) -> dict[str, dict]:
    return {v["variant"]: v for v in manifest["versions"] if v["variant"] != "normal"}


def shown_indices(path: Path) -> list[int]:
    return [read_frame_index(frame.rgb) for frame in iter_frames(path)]


def check_answer(video: Path, original: Path, edit: Edit | None) -> Reason | None:
    return verify_video(video, load_source_frames(inspect_source(original)), edit).mismatch


@pytest.fixture(scope="module")
def generated_dataset(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("dataset")
    write_source(root / "original")
    generate_dataset(root / "original", root / "generated", seed=42)
    return root / "generated"


@pytest.fixture
def dataset(generated_dataset: Path, tmp_path: Path) -> Path:
    return shutil.copytree(generated_dataset, tmp_path / "generated")


def test_long_source_yields_seven_versions_with_expected_frame_counts(dataset: Path) -> None:
    annotations = load_annotations(dataset)

    decoded = {
        name: probe_video(dataset / entry["file"]).frame_count
        for name, entry in annotations.items()
    }

    assert decoded == VARIANT_FRAME_COUNTS
    assert {name: entry["frame_count"] for name, entry in annotations.items()} == decoded


def test_annotations_identify_the_content_of_each_video(dataset: Path) -> None:
    for entry in load_annotations(dataset).values():
        content = (dataset / entry["file"]).read_bytes()
        assert entry["sha256"] == hashlib.sha256(content).hexdigest()


@pytest.mark.parametrize("length", [5, 15, 30])
def test_deletion_joins_the_frames_around_the_removed_range(dataset: Path, length: int) -> None:
    entry = load_annotations(dataset)[f"deletion_{length}"]
    (event,) = entry["events"]
    junction = event["frame"]

    assert event["kind"] == "deletion"
    assert event["start_s"] == event["end_s"] == pytest.approx(junction / 30)
    assert shown_indices(dataset / entry["file"]) == [
        *range(junction),
        *range(junction + length, 300),
    ]


@pytest.mark.parametrize("length", [15, 30, 60])
def test_freeze_repeats_the_first_frame_of_the_range(dataset: Path, length: int) -> None:
    entry = load_annotations(dataset)[f"freeze_{length}"]
    (event,) = entry["events"]
    start, end = event["start_frame"], event["end_frame_exclusive"]
    frames = list(iter_frames(dataset / entry["file"]))

    assert (event["kind"], end - start) == ("freeze", length)
    assert event["end_s"] - event["start_s"] == pytest.approx(length / 30)
    assert [read_frame_index(frame.rgb) for frame in frames] == [
        *range(start),
        *[start] * length,
        *range(end, 300),
    ]
    differences = [
        np.abs(previous.gray.astype(int) - current.gray).mean()
        for previous, current in pairwise(frames[start:end])
    ]
    assert max(differences) < 0.5


def test_normal_version_has_no_events_and_keeps_every_frame(dataset: Path) -> None:
    entry = load_annotations(dataset)["normal"]

    assert entry["events"] == []
    assert shown_indices(dataset / entry["file"]) == list(range(300))


def test_manifest_records_seed_source_and_version_details(dataset: Path) -> None:
    manifest = load_document(dataset, "manifest.json")
    (source,) = manifest["sources"]

    assert manifest["seed"] == 42
    assert manifest["encoder"]["codec"] == "libx264"
    assert (source["file_name"], source["frame_count"], source["fps"]) == ("clip.mp4", 300, 30.0)
    assert {version["source_id"] for version in manifest["versions"]} == {source["source_id"]}
    assert {version["status"] for version in manifest["versions"]} == {"generated"}
    assert str(dataset.parent) not in json.dumps(manifest)


def test_same_seed_produces_identical_documents(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=120)

    for name in ("first", "second"):
        generate_dataset(tmp_path / "original", tmp_path / name, seed=42)

    for document in ("annotations.json", "manifest.json"):
        first, second = (tmp_path / name / document for name in ("first", "second"))
        assert first.read_bytes() == second.read_bytes()


def test_versions_longer_than_the_source_allows_are_skipped_with_reason(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=60)

    manifest = generate(tmp_path)

    skipped = {v["variant"]: v for v in manifest["versions"] if v["status"] == "not_generated"}
    assert set(skipped) == {"deletion_30", "freeze_30", "freeze_60"}
    for version in skipped.values():
        assert version["reason"]["code"] == ReasonCode.SOURCE_TOO_SHORT
        assert "影格" in version["reason"]["message"]
        assert version["file"] is None
    assert set(load_annotations(tmp_path / "out")).isdisjoint(skipped)
    assert len(list((tmp_path / "out" / "videos").iterdir())) == 4


def test_static_source_versions_are_marked_low_discernibility(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=100, paint=paint_static_frame)

    manifest = generate(tmp_path)

    assert {version["status"] for version in manifest["versions"]} == {"generated"}
    marks = {
        name: entry["is_low_discernibility"]
        for name, entry in load_annotations(tmp_path / "out").items()
    }
    assert marks.pop("normal") is False
    assert set(marks.values()) == {True}


@pytest.mark.parametrize("length", [5, 60])
def test_placement_keeps_fifteen_pairs_on_both_sides(length: int) -> None:
    frame_count = 100
    active = [True] * (frame_count - 1)

    starts = {
        choose_placement(active, length, random.Random(seed), always_visible).start_frame
        for seed in range(500)
    }

    assert min(starts) == 16
    assert max(starts) == frame_count - length - 16


@pytest.mark.parametrize(("frame_count", "expected"), [(47, 16), (46, None)])
def test_placement_requires_minimum_length(frame_count: int, expected: int | None) -> None:
    placement = choose_placement([True] * (frame_count - 1), 15, random.Random(0), always_visible)

    assert (placement.start_frame if placement else None) == expected


def test_placement_prefers_positions_with_activity_on_both_sides() -> None:
    active = [80 <= pair < 140 for pair in range(299)]

    placements = [
        choose_placement(active, 15, random.Random(seed), always_visible) for seed in range(100)
    ]

    assert {placement.issue for placement in placements} == {None}
    assert all(84 <= placement.start_frame <= 122 for placement in placements)


@pytest.fixture(scope="module", params=[paint_indexed_frame, paint_small_walker])
def generated_short_dataset(
    request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
) -> Path:
    root = tmp_path_factory.mktemp("short")
    write_source(root / "original", frame_count=80, paint=request.param)
    generate_dataset(root / "original", root / "generated", seed=1)
    return root


@pytest.fixture
def short_dataset(generated_short_dataset: Path, tmp_path: Path) -> tuple[Path, Path]:
    root = shutil.copytree(generated_short_dataset, tmp_path / "short")
    return root / "original" / "clip.mp4", root / "generated"


@pytest.mark.parametrize("edit_type", [Deletion, Freeze])
@pytest.mark.parametrize("shift", [-1, 1])
def test_verification_rejects_answer_shifted_by_one_frame(
    short_dataset: tuple[Path, Path], edit_type: type[Edit], shift: int
) -> None:
    source, output = short_dataset
    entry = load_annotations(output)[f"{edit_type.kind}_15"]
    start = entry["events"][0]["frame" if edit_type is Deletion else "start_frame"]
    video = output / entry["file"]

    assert check_answer(video, source, edit_type(start, 15)) is None
    shifted = check_answer(video, source, edit_type(start + shift, 15))
    assert shifted == Reason.of(ReasonCode.CONTENT_MISMATCH)


def test_verification_rejects_wrong_frame_count(tmp_path: Path) -> None:
    source = write_source(tmp_path, frame_count=80)

    result = check_answer(source, source, Deletion(30, 5))

    assert result == Reason.of(ReasonCode.FRAME_COUNT_MISMATCH)


def test_verification_rejects_different_resolution(tmp_path: Path) -> None:
    source = write_source(tmp_path, frame_count=40)
    resized = write_source(tmp_path, "resized.mp4", frame_count=40, size=(160, 90))

    result = check_answer(resized, source, None)

    assert result == Reason.of(ReasonCode.STREAM_MISMATCH)


def test_verification_keeps_the_original_decode_error(tmp_path: Path) -> None:
    source = write_source(tmp_path, frame_count=40)
    broken = tmp_path / "broken.mp4"
    broken.write_bytes(b"not a video")

    result = check_answer(broken, source, None)

    assert result == Reason("DECODE_FAILED", ERROR_MESSAGES[ErrorCode.DECODE_FAILED])


def test_verification_rejects_freeze_with_remaining_motion(tmp_path: Path) -> None:
    edit = Freeze(20, 15)
    source = write_source(tmp_path, frame_count=60)

    def paint_flickering_freeze(index: int, width: int, height: int) -> np.ndarray:
        is_frozen = edit.start_frame <= index < edit.end_frame
        image = paint_indexed_frame(edit.start_frame if is_frozen else index, width, height)
        if is_frozen and index % 2:
            image[height - 20 : height - 4, width - 20 : width - 4] = 255
        return image

    video = write_source(tmp_path, "flicker.mp4", frame_count=60, paint=paint_flickering_freeze)

    result = check_answer(video, source, edit)

    assert result == Reason.of(ReasonCode.FREEZE_NOT_STATIC)


def test_failed_verification_is_reported_and_left_out_of_answers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_source(tmp_path / "original", frame_count=60)
    monkeypatch.setattr(
        "experiments.generate_test.encode_h264",
        lambda path, images, rate: write_video(path, frame_count=20),
    )

    exit_code = main(["--input", str(tmp_path / "original"), "--output", str(tmp_path / "out")])

    manifest = load_document(tmp_path / "out", "manifest.json")
    assert exit_code == 1
    assert "verification_failed" in {version["status"] for version in manifest["versions"]}
    assert load_annotations(tmp_path / "out") == {}


def test_versions_of_one_source_stay_in_one_split(tmp_path: Path) -> None:
    for number in range(4):
        write_source(tmp_path / "original", f"{number}.mp4", frame_count=50 + number)

    manifest = generate(tmp_path, tune_sources=2)

    splits: dict[str, set[str]] = {}
    for version in manifest["versions"]:
        splits.setdefault(version["source_id"], set()).add(version["split"])
    assert all(len(names) == 1 for names in splits.values())
    assert sorted(name for names in splits.values() for name in names) == [
        "test",
        "test",
        "tune",
        "tune",
    ]


def test_unusable_and_duplicate_sources_are_skipped_with_reason(tmp_path: Path) -> None:
    original = write_source(tmp_path / "original", "a.mp4", frame_count=50)
    shutil.copyfile(original, tmp_path / "original" / "b.mp4")
    (tmp_path / "original" / "c.mp4").write_bytes(b"not a video")

    manifest = generate(tmp_path)

    reasons = {
        source["file_name"]: source["reason"] and source["reason"]["code"]
        for source in manifest["sources"]
    }
    assert reasons == {"a.mp4": None, "b.mp4": "DUPLICATE_SOURCE", "c.mp4": "DECODE_FAILED"}
    assert len({version["source_id"] for version in manifest["versions"]}) == 1


def test_rotated_ntsc_source_keeps_display_size_and_rate(tmp_path: Path) -> None:
    rate = Fraction(30_000, 1001)
    upright = write_source(tmp_path, "upright.mp4", frame_count=60, rate=rate, size=(480, 270))
    (tmp_path / "original").mkdir()
    subprocess.run(
        ["ffmpeg", "-v", "error", "-display_rotation", "90", "-i", upright]
        + ["-c", "copy", tmp_path / "original" / "rotated.mp4"],
        check=True,
    )

    manifest = generate(tmp_path)

    generated = [version for version in manifest["versions"] if version["file"]]
    assert len(generated) == 4
    for version in generated:
        info = probe_video(tmp_path / "out" / version["file"])
        assert (info.width, info.height) == (270, 480)
        assert info.fps == pytest.approx(float(rate), abs=1e-9)
        assert version["status"] == "generated"


def test_non_empty_output_folder_is_refused_and_left_untouched(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=50)
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "keep.txt").write_text("keep", encoding="utf-8")

    with pytest.raises(DatasetError, match="輸出資料夾"):
        generate_dataset(tmp_path / "original", tmp_path / "out", seed=42)

    assert [item.name for item in (tmp_path / "out").iterdir()] == ["keep.txt"]


def test_command_reports_missing_sources_in_chinese(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "empty").mkdir()

    exit_code = main(["--input", str(tmp_path / "empty"), "--output", str(tmp_path / "out")])

    assert exit_code == 1
    assert "找不到" in capsys.readouterr().err


def test_correct_versions_of_slow_grainy_source_pass_verification(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=80, paint=paint_slow_grainy_walker)

    manifest = generate(tmp_path)

    failed = [v["variant"] for v in manifest["versions"] if v["status"] == "verification_failed"]
    assert failed == []


def test_placement_without_visible_edit_reports_no_visible_change() -> None:
    placement = choose_placement([True] * 99, 15, random.Random(0), lambda start: False)

    assert placement.issue == ReasonCode.NO_VISIBLE_CHANGE


def test_placement_without_activity_still_picks_a_visible_position() -> None:
    placements = [
        choose_placement([False] * 99, 15, random.Random(seed), lambda start: start in (20, 40))
        for seed in range(50)
    ]

    assert {placement.start_frame for placement in placements} == {20, 40}
    assert {placement.issue for placement in placements} == {ReasonCode.LIMITED_ACTIVITY}


def test_edits_that_only_fit_inside_a_pause_are_marked_low_discernibility(tmp_path: Path) -> None:
    def paint_long_pause(index: int, width: int, height: int) -> np.ndarray:
        moving_index = index if index < 12 else max(12, index - 76)
        return paint_indexed_frame(moving_index, width, height)

    write_source(tmp_path / "original", frame_count=100, paint=paint_long_pause)

    versions = modified_versions(generate(tmp_path))

    assert {version["is_low_discernibility"] for version in versions.values()} == {True}


def test_pause_between_movements_does_not_hide_visible_edits(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=125, paint=paint_walker_with_pause)

    versions = modified_versions(generate(tmp_path))

    assert versions["deletion_5"]["placement_issue"] is None
    assert versions["deletion_30"]["placement_issue"]["code"] == "LIMITED_ACTIVITY"
    assert versions["deletion_30"]["is_low_discernibility"] is False


def test_source_with_odd_dimensions_is_skipped_with_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_source(tmp_path / "original", frame_count=20)
    monkeypatch.setattr(
        "experiments.sources.probe_video", lambda path: replace(probe_video(path), width=321)
    )

    manifest = generate(tmp_path)

    assert [source["reason"]["code"] for source in manifest["sources"]] == ["ODD_DIMENSIONS"]
    assert manifest["versions"] == []


def test_files_other_than_mp4_are_listed_as_skipped(tmp_path: Path) -> None:
    write_source(tmp_path / "original", "a.mp4", frame_count=50)
    (tmp_path / "original" / "b.mov").write_bytes(b"movie")
    (tmp_path / "original" / ".DS_Store").write_bytes(b"system")

    manifest = generate(tmp_path)

    reasons = {s["file_name"]: s["reason"] and s["reason"]["code"] for s in manifest["sources"]}
    assert reasons == {"a.mp4": None, "b.mov": "UNSUPPORTED_FORMAT"}


def test_manifest_records_requested_and_actual_split_sizes(tmp_path: Path) -> None:
    for number in range(3):
        write_source(tmp_path / "original", f"{number}.mp4", frame_count=20 + number)

    manifest = generate(tmp_path)

    assert manifest["splits"] == {"requested_tune": 5, "tune": 1, "test": 2}


def write_designated_sources(root: Path) -> None:
    write_source(root / "tune", "first.mp4", frame_count=50)
    write_source(root / "tune", "second.mp4", frame_count=51)
    write_source(root / "tune", "third.mp4", frame_count=52)
    write_source(root / "test", "first.mp4", frame_count=53)


def designated_command(root: Path) -> list[str]:
    return [
        *("--tune-input", str(root / "tune")),
        *("--test-input", str(root / "test")),
        *("--output", str(root / "out")),
    ]


def test_designated_sources_stay_in_their_group(tmp_path: Path) -> None:
    write_designated_sources(tmp_path)

    assert main(designated_command(tmp_path)) == 0

    manifest = load_document(tmp_path / "out", "manifest.json")
    annotations = load_document(tmp_path / "out", "annotations.json")
    sources = [(source["split"], source["frame_count"]) for source in manifest["sources"]]
    groups = {source["source_id"]: source["split"] for source in manifest["sources"]}
    assert sources == [("tune", 50), ("tune", 51), ("tune", 52), ("test", 53)]
    assert manifest["splits"] == {"requested_tune": None, "tune": 3, "test": 1}
    assert annotations["versions"]
    for version in manifest["versions"] + annotations["versions"]:
        assert version["split"] == groups[version["source_id"]]


def test_same_video_in_both_groups_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_designated_sources(tmp_path)
    shutil.copy(tmp_path / "tune" / "second.mp4", tmp_path / "test" / "renamed.mp4")

    exit_code = main(designated_command(tmp_path))

    message = capsys.readouterr().err
    assert exit_code == 1
    assert "second.mp4" in message
    assert "renamed.mp4" in message
    assert "first.mp4" not in message
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("empty_group", ["tune", "test"])
def test_designated_group_without_videos_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], empty_group: str
) -> None:
    write_designated_sources(tmp_path)
    shutil.rmtree(tmp_path / empty_group)

    assert main(designated_command(tmp_path)) == 1

    assert "找不到" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


def test_unusable_files_with_one_name_are_listed_for_each_group(tmp_path: Path) -> None:
    write_designated_sources(tmp_path)
    for group in ("tune", "test"):
        (tmp_path / group / "broken.mp4").write_bytes(b"broken")

    generate_designated_dataset(tmp_path / "tune", tmp_path / "test", tmp_path / "out", 42)

    sources = load_document(tmp_path / "out", "manifest.json")["sources"]
    rejected = [source["split"] for source in sources if source["file_name"] == "broken.mp4"]
    assert rejected == ["tune", "test"]


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["--tune-input", "tune"],
        ["--test-input", "test"],
        ["--input", "original", "--tune-input", "tune", "--test-input", "test"],
        ["--tune-input", "tune", "--test-input", "test", "--tune-sources", "3"],
        ["--input", "original", "--workers", "0"],
    ],
)
def test_conflicting_source_arguments_are_refused(tmp_path: Path, arguments: list[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        main([*arguments, "--output", str(tmp_path / "out")])

    assert stopped.value.code == 2
    assert not (tmp_path / "out").exists()


def test_automatic_groups_do_not_change() -> None:
    splits = assign_splits("abcdef", 42, 2)

    assert {name for name, split in splits.items() if split == "tune"} == {"c", "f"}


def test_group_choice_does_not_change_the_generated_videos(tmp_path: Path) -> None:
    write_designated_sources(tmp_path)
    generate_dataset(tmp_path / "tune", tmp_path / "automatic", 42)
    generate_designated_dataset(tmp_path / "tune", tmp_path / "test", tmp_path / "out", 42)

    automatic = load_document(tmp_path / "automatic", "annotations.json")["versions"]
    designated = load_document(tmp_path / "out", "annotations.json")["versions"]
    hashes = {version["file"]: version["sha256"] for version in designated}
    assert automatic
    assert {version["file"]: version["sha256"] for version in automatic}.items() <= hashes.items()


def test_worker_count_does_not_change_the_dataset(tmp_path: Path) -> None:
    write_designated_sources(tmp_path)
    folders = (tmp_path / "tune", tmp_path / "test")

    generate_designated_dataset(*folders, tmp_path / "single", 42)
    generate_designated_dataset(*folders, tmp_path / "parallel", 42, workers=2)

    for name in ("manifest.json", "annotations.json"):
        single = (tmp_path / "single" / name).read_bytes()
        assert (tmp_path / "parallel" / name).read_bytes() == single


def test_negative_tune_source_count_is_refused(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=20)

    with pytest.raises(DatasetError, match="調參組"):
        generate_dataset(tmp_path / "original", tmp_path / "out", 42, -1)

    assert not (tmp_path / "out").exists()


ALLOWED_ACCESS = {"mp4.py": ["open"], "analyzer.py": ["json"]}


def answer_access(source: str) -> list[str]:
    forbidden_modules = {"experiments", "json", "csv", "pickle"}
    forbidden_calls = {"open", "read_text", "read_bytes", "imread", "FileStorage"}
    forbidden_calls |= {
        "load",
        "loads",
        "JSONDecoder",
        "loadtxt",
        "genfromtxt",
        "fromfile",
        "memmap",
    }
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [f"{node.module}.{alias.name}" for alias in node.names]
        else:
            names = []
        found += [name for name in names if name.split(".")[0] in forbidden_modules]
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            found += [word for word in ("annotation", "manifest") if word in node.value.lower()]
        if isinstance(node, ast.Call):
            function = node.func
            if isinstance(function, ast.Name) and function.id in forbidden_calls:
                found.append(function.id)
            if isinstance(function, ast.Attribute) and function.attr in forbidden_calls:
                owner = function.value.id if isinstance(function.value, ast.Name) else ""
                if owner != "av":
                    found.append(function.attr)
    return found


@pytest.mark.parametrize(
    "path",
    sorted(DETECTORS_DIR.rglob("*.py")),
    ids=lambda path: path.relative_to(DETECTORS_DIR).name,
)
def test_detectors_have_no_access_to_answers(path: Path) -> None:
    allowed = ALLOWED_ACCESS.get(path.name, [])
    assert answer_access(path.read_text(encoding="utf-8")) == allowed


@pytest.mark.parametrize(
    "source",
    [
        "import json",
        "from json import loads",
        "json.loads(text)",
        "json.JSONDecoder()",
        "from experiments.generate_test import Edit",
        "path / 'annotations.json'",
        "open(path)",
        "path.read_text()",
        "np.load(path)",
        "cv2.FileStorage(path, 0)",
    ],
)
def test_answer_access_check_catches_violations(source: str) -> None:
    assert answer_access(source)


def test_visible_edits_of_slowly_moving_source_are_not_low_discernibility(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=120, paint=paint_soft_drifter)

    versions = modified_versions(generate(tmp_path))

    assert {version["is_low_discernibility"] for version in versions.values()} == {False}
    assert {version["placement_issue"]["code"] for version in versions.values()} == {
        "LIMITED_ACTIVITY"
    }


def test_fallback_placement_keeps_the_edit_visible(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=200, paint=paint_early_walker)

    version = modified_versions(generate(tmp_path))["freeze_60"]

    (event,) = load_annotations(tmp_path / "out")["freeze_60"]["events"]
    assert event["start_frame"] < EARLY_WALK_END
    assert version["is_low_discernibility"] is False
    assert version["placement_issue"]["code"] == "LIMITED_ACTIVITY"


def test_manifest_explains_low_discernibility_and_unconfirmed_position(tmp_path: Path) -> None:
    write_source(tmp_path / "original", frame_count=100, paint=paint_static_frame)

    versions = modified_versions(generate(tmp_path))

    for version in versions.values():
        assert version["placement_issue"]["code"] == "NO_VISIBLE_CHANGE"
        assert version["is_position_confirmed"] is False


def test_clear_source_has_confirmed_positions_without_placement_issue(dataset: Path) -> None:
    versions = modified_versions(load_document(dataset, "manifest.json"))

    assert {version["placement_issue"] for version in versions.values()} == {None}
    assert {version["is_position_confirmed"] for version in versions.values()} == {True}


def test_unconfirmed_positions_of_low_contrast_source_are_reported(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_source(tmp_path / "original", frame_count=100, paint=paint_low_contrast_walker)

    main(["--input", str(tmp_path / "original"), "--output", str(tmp_path / "out")])

    versions = modified_versions(load_document(tmp_path / "out", "manifest.json"))
    assert {version["is_position_confirmed"] for version in versions.values()} == {False}
    assert capsys.readouterr().out.count("無法從畫面核對答案") == len(versions)


def test_disk_error_is_reported_and_same_command_can_run_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    write_source(tmp_path / "original", frame_count=50)
    command = ["--input", str(tmp_path / "original"), "--output", str(tmp_path / "out")]
    written: list[Path] = []

    def fill_disk_on_second_video(path: Path, images: object, rate: Fraction) -> None:
        written.append(path)
        path.write_bytes(b"partial")
        if len(written) == 2:
            raise OSError(errno.ENOSPC, "No space left on device")

    with monkeypatch.context() as patch:
        patch.setattr("experiments.generate_test.encode_h264", fill_disk_on_second_video)
        failed = main(command)
    message = capsys.readouterr().err

    assert failed == 1
    assert "No space left on device" in message
    assert "請確認磁碟空間" in message
    assert list((tmp_path / "out").iterdir()) == []
    assert main(command) == 0


def test_frame_clip_command_reports_disk_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    blocked = tmp_path / "file"
    blocked.write_bytes(b"")

    exit_code = frame_clips.main(["--output", str(blocked)])

    assert exit_code == 1
    assert "請確認磁碟空間" in capsys.readouterr().err


@pytest.mark.parametrize("code", list(ReasonCode))
def test_every_reason_tells_the_operator_what_to_do(code: ReasonCode) -> None:
    assert "請" in REASON_MESSAGES[code]
