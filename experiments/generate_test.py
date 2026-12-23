import argparse
import json
import random
import shutil
import sys
from collections import Counter
from collections.abc import Iterable, Iterator, Sequence
from contextlib import suppress
from pathlib import Path

import numpy as np

from detectors.console import print_file_error, use_utf8_output
from detectors.video import iter_full_size_images
from experiments.dataset import VARIANTS, Dataset, Variant, Version, VersionStatus
from experiments.edits import source_indices
from experiments.encoding import encode_h264
from experiments.files import hash_file
from experiments.placement import Placement, choose_placement
from experiments.reasons import OUTPUT_FILE_ADVICE, Reason, ReasonCode
from experiments.sources import (
    SourceFrames,
    inspect_sources,
    is_supported_file,
    list_source_files,
    load_source_frames,
)
from experiments.splits import Split, assign_splits
from experiments.verification import verify_video

DEFAULT_SEED = 42
DEFAULT_TUNE_SOURCES = 5
VIDEOS_FOLDER = "videos"
MANIFEST_FILE = "manifest.json"
ANNOTATIONS_FILE = "annotations.json"

STATUS_LABELS = {
    VersionStatus.GENERATED: "已產生",
    VersionStatus.NOT_GENERATED: "未產生",
    VersionStatus.VERIFICATION_FAILED: "驗證失敗",
}


class DatasetError(Exception):
    pass


def _pick_images(images: Iterable[np.ndarray], indices: Sequence[int]) -> Iterator[np.ndarray]:
    numbered = enumerate(images)
    position, image = next(numbered)
    for index in indices:
        while position < index:
            position, image = next(numbered)
        yield image


def _place_edit(frames: SourceFrames, variant: Variant, seed: int) -> Placement | None:
    return choose_placement(
        frames.active_pairs,
        variant.length,
        random.Random(f"{seed}:{frames.source.source_id}:{variant.name}"),
        lambda start: variant.edit_type(start, variant.length).is_visible_in(frames.grays),
    )


def _create_version(
    frames: SourceFrames, variant: Variant, split: Split, output_dir: Path, seed: int
) -> Version:
    source = frames.source
    edit = placement_issue = None
    if variant.edit_type:
        placement = _place_edit(frames, variant, seed)
        if placement is None:
            reason = Reason.of(ReasonCode.SOURCE_TOO_SHORT)
            return Version(source, split, variant, VersionStatus.NOT_GENERATED, reason=reason)
        edit = variant.edit_type(placement.start_frame, variant.length)
        placement_issue = placement.issue

    indices = source_indices(source.info.frame_count, edit)
    file_name = f"{VIDEOS_FOLDER}/{source.source_id}_{variant.name}.mp4"
    path = output_dir / file_name
    images = _pick_images(iter_full_size_images(source.path), indices)
    encode_h264(path, images, source.info.nominal_rate)
    verification = verify_video(path, frames, edit)
    return Version(
        source,
        split,
        variant,
        VersionStatus.VERIFICATION_FAILED if verification.mismatch else VersionStatus.GENERATED,
        file=file_name,
        frame_count=len(indices),
        sha256=hash_file(path),
        edit=edit,
        placement_issue=placement_issue,
        is_position_confirmed=verification.is_position_confirmed,
        reason=verification.mismatch,
    )


def _write_json(path: Path, document: dict[str, object]) -> None:
    text = json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


def _build_dataset(
    paths: Sequence[Path], output_dir: Path, seed: int, tune_sources: int
) -> Dataset:
    sources, rejected = inspect_sources(paths)
    splits = assign_splits((source.source_id for source in sources), seed, tune_sources)
    versions: list[Version] = []
    for number, source in enumerate(sources, start=1):
        print(f"處理來源 {number}/{len(sources)}：{source.path.name}", file=sys.stderr, flush=True)
        frames = load_source_frames(source)
        split = splits[source.source_id]
        versions += [
            _create_version(frames, variant, split, output_dir, seed) for variant in VARIANTS
        ]
    return Dataset(seed, tune_sources, sources, rejected, splits, versions)


def _remove_partial_output(output_dir: Path) -> None:
    shutil.rmtree(output_dir / VIDEOS_FOLDER, ignore_errors=True)
    for name in (MANIFEST_FILE, ANNOTATIONS_FILE):
        with suppress(OSError):
            (output_dir / name).unlink()


def generate_dataset(
    input_dir: Path, output_dir: Path, seed: int, tune_sources: int = DEFAULT_TUNE_SOURCES
) -> Dataset:
    if tune_sources < 0:
        raise DatasetError("調參組來源數不可為負數，請指定 0 以上的整數。")
    paths = list_source_files(input_dir)
    if not any(is_supported_file(path) for path in paths):
        raise DatasetError("找不到原始來源，請確認輸入資料夾內有 MP4 影片。")
    if output_dir.exists() and (not output_dir.is_dir() or any(output_dir.iterdir())):
        raise DatasetError("輸出資料夾已有內容，請指定新的或空的資料夾。")
    (output_dir / VIDEOS_FOLDER).mkdir(parents=True)
    try:
        dataset = _build_dataset(paths, output_dir, seed, tune_sources)
        _write_json(output_dir / MANIFEST_FILE, dataset.to_manifest())
        _write_json(output_dir / ANNOTATIONS_FILE, dataset.to_annotations())
    except BaseException:
        _remove_partial_output(output_dir)
        raise
    return dataset


def _print_summary(dataset: Dataset) -> None:
    for file_name, reason in dataset.rejected.items():
        print(f"未採用來源 {file_name}：{reason.message}")
    for version in dataset.versions:
        label = STATUS_LABELS[version.status]
        for notice in version.notices:
            print(f"{label} {version.source.source_id} {version.variant.name}：{notice}")
    sizes = dataset.split_sizes
    print(f"調參組 {sizes[Split.TUNE]} 個來源、測試組 {sizes[Split.TEST]} 個來源")
    counts = Counter(version.status for version in dataset.versions)
    print("、".join(f"{label} {counts[status]} 部" for status, label in STATUS_LABELS.items()))


def main(argv: Sequence[str] | None = None) -> int:
    use_utf8_output()
    parser = argparse.ArgumentParser(description="產生受控刪幀與凍結的測試資料")
    parser.add_argument("--input", type=Path, required=True, help="原始來源資料夾")
    parser.add_argument("--output", type=Path, required=True, help="新的或空的輸出資料夾")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="隨機種子")
    parser.add_argument(
        "--tune-sources",
        type=int,
        default=DEFAULT_TUNE_SOURCES,
        help="調參組的來源數，最多為可用來源的一半",
    )
    args = parser.parse_args(argv)
    try:
        dataset = generate_dataset(args.input, args.output, args.seed, args.tune_sources)
    except DatasetError as error:
        print(str(error), file=sys.stderr)
        return 1
    except OSError as error:
        print_file_error(error, OUTPUT_FILE_ADVICE)
        return 1

    _print_summary(dataset)
    statuses = {version.status for version in dataset.versions}
    has_output = VersionStatus.GENERATED in statuses
    return 0 if has_output and VersionStatus.VERIFICATION_FAILED not in statuses else 1


if __name__ == "__main__":
    raise SystemExit(main())
