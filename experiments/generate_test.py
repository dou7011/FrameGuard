import argparse
import random
import shutil
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager, suppress
from functools import partial
from pathlib import Path

import numpy as np

from detectors.console import print_file_error, use_utf8_output
from detectors.video import iter_full_size_images
from experiments.dataset import (
    VARIANTS,
    Dataset,
    RejectedSource,
    SourceSelection,
    Variant,
    Version,
    VersionStatus,
)
from experiments.edits import source_indices
from experiments.encoding import encode_h264
from experiments.files import hash_file, write_json
from experiments.placement import Placement, choose_placement
from experiments.reasons import OUTPUT_FILE_ADVICE, Reason, ReasonCode
from experiments.sources import (
    Source,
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
DEFAULT_WORKERS = 1
VIDEOS_FOLDER = "videos"
MANIFEST_FILE = "manifest.json"
ANNOTATIONS_FILE = "annotations.json"
ANSWERS_FILE = "answers.csv"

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


def _create_source_versions(
    source: Source, split: Split, output_dir: Path, seed: int
) -> list[Version]:
    frames = load_source_frames(source)
    return [_create_version(frames, variant, split, output_dir, seed) for variant in VARIANTS]


def _build_dataset(
    selection: SourceSelection, output_dir: Path, seed: int, workers: int
) -> Dataset:
    sources = selection.sources
    splits = [selection.splits[source.source_id] for source in sources]
    create = partial(_create_source_versions, output_dir=output_dir, seed=seed)
    versions: list[Version] = []

    def collect(results: Iterable[list[Version]]) -> None:
        for number, (source, created) in enumerate(zip(sources, results, strict=True), start=1):
            versions.extend(created)
            print(
                f"完成來源 {number}/{len(sources)}：{source.path.name}",
                file=sys.stderr,
                flush=True,
            )

    if workers == 1:
        collect(map(create, sources, splits))
    else:
        with ProcessPoolExecutor(workers) as executor:
            collect(executor.map(create, sources, splits))
    return Dataset(seed, selection, versions)


def _remove_partial_output(output_dir: Path) -> None:
    shutil.rmtree(output_dir / VIDEOS_FOLDER, ignore_errors=True)
    for name in (MANIFEST_FILE, ANNOTATIONS_FILE, ANSWERS_FILE):
        with suppress(OSError):
            (output_dir / name).unlink()


@contextmanager
def discard_output_on_failure(output_dir: Path) -> Iterator[None]:
    try:
        yield
    except BaseException:
        _remove_partial_output(output_dir)
        raise


def find_source_files(input_dir: Path) -> list[Path]:
    paths = list_source_files(input_dir)
    if not any(is_supported_file(path) for path in paths):
        raise DatasetError(f"在 {input_dir.name} 找不到原始來源，請確認輸入資料夾內有 MP4 影片。")
    return paths


def require_empty_output(output_dir: Path) -> None:
    if not output_dir.exists():
        return
    if not output_dir.is_dir() or any(
        not path.name.startswith(".") for path in output_dir.iterdir()
    ):
        raise DatasetError(
            f"輸出資料夾 {output_dir} 已有內容，請先確認並清空，或指定新的資料夾，再重新執行。"
        )


def _select_automatically(paths: Sequence[Path], seed: int, tune_sources: int) -> SourceSelection:
    sources, rejected = inspect_sources(paths)
    return SourceSelection(
        sources,
        [RejectedSource(name, reason) for name, reason in rejected.items()],
        assign_splits((source.source_id for source in sources), seed, tune_sources),
        tune_sources,
    )


def _select_designated(groups: Mapping[Split, Sequence[Path]]) -> SourceSelection:
    selected: dict[str, Source] = {}
    splits: dict[str, Split] = {}
    rejected: list[RejectedSource] = []
    shared: list[str] = []
    for split, paths in groups.items():
        sources, unusable = inspect_sources(paths)
        rejected += [RejectedSource(name, reason, split) for name, reason in unusable.items()]
        for source in sources:
            if source.source_id in selected:
                shared.append(f"{selected[source.source_id].path.name} 與 {source.path.name}")
            selected[source.source_id] = source
            splits[source.source_id] = split
    if shared:
        raise DatasetError(
            f"同一部影片不能同時放在調參組與測試組，請從其中一組移除：{'、'.join(shared)}"
        )
    return SourceSelection(list(selected.values()), rejected, splits)


def generate_dataset(
    input_dir: Path,
    output_dir: Path,
    seed: int,
    tune_sources: int = DEFAULT_TUNE_SOURCES,
    workers: int = DEFAULT_WORKERS,
) -> Dataset:
    if tune_sources < 0:
        raise DatasetError("調參組來源數不可為負數，請指定 0 以上的整數。")
    paths = find_source_files(input_dir)
    require_empty_output(output_dir)
    selection = _select_automatically(paths, seed, tune_sources)
    return _write_dataset(selection, output_dir, seed, workers)


def generate_designated_dataset(
    tune_dir: Path,
    test_dir: Path,
    output_dir: Path,
    seed: int,
    workers: int = DEFAULT_WORKERS,
) -> Dataset:
    groups = {
        Split.TUNE: find_source_files(tune_dir),
        Split.TEST: find_source_files(test_dir),
    }
    require_empty_output(output_dir)
    return _write_dataset(_select_designated(groups), output_dir, seed, workers)


def _write_dataset(
    selection: SourceSelection, output_dir: Path, seed: int, workers: int
) -> Dataset:
    (output_dir / VIDEOS_FOLDER).mkdir(parents=True)
    with discard_output_on_failure(output_dir):
        dataset = _build_dataset(selection, output_dir, seed, workers)
        write_json(output_dir / MANIFEST_FILE, dataset.to_manifest())
        write_json(output_dir / ANNOTATIONS_FILE, dataset.to_annotations())
    return dataset


def print_rejected(sources: Iterable[RejectedSource]) -> None:
    for rejected in sources:
        print(f"未採用來源 {rejected.file_name}：{rejected.reason.message}")


def _print_summary(dataset: Dataset) -> None:
    print_rejected(dataset.selection.rejected)
    for version in dataset.versions:
        label = STATUS_LABELS[version.status]
        for notice in version.notices:
            print(f"{label} {version.source.source_id} {version.variant.name}：{notice}")
    sizes = dataset.split_sizes
    print(f"調參組 {sizes[Split.TUNE]} 個來源、測試組 {sizes[Split.TEST]} 個來源")
    counts = Counter(version.status for version in dataset.versions)
    print("、".join(f"{label} {counts[status]} 部" for status, label in STATUS_LABELS.items()))


def run_and_report(create_dataset: Callable[[], Dataset]) -> int:
    try:
        dataset = create_dataset()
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


def _parse_options(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="產生受控刪幀與凍結的測試資料")
    parser.add_argument("--input", type=Path, help="原始來源資料夾，自動分成調參組與測試組")
    parser.add_argument("--tune-input", type=Path, help="指定的調參來源資料夾")
    parser.add_argument("--test-input", type=Path, help="指定的測試來源資料夾")
    parser.add_argument("--output", type=Path, required=True, help="新的或空的輸出資料夾")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="隨機種子")
    parser.add_argument(
        "--tune-sources",
        type=int,
        help=f"自動分組時調參組的來源數，預設 {DEFAULT_TUNE_SOURCES}，最多為可用來源的一半",
    )
    parser.add_argument(
        "--workers", type=int, default=DEFAULT_WORKERS, help="同時處理的來源數，不影響產生結果"
    )
    options = parser.parse_args(argv)
    designated = (options.tune_input, options.test_input)
    if options.input and any(designated):
        parser.error("--input 不能和 --tune-input、--test-input 一起使用。")
    if not options.input and not all(designated):
        parser.error("請指定 --input，或同時指定 --tune-input 與 --test-input。")
    if options.tune_sources is not None and not options.input:
        parser.error("--tune-sources 只能和 --input 一起使用。")
    if options.workers < 1:
        parser.error("--workers 請指定 1 以上的整數。")
    return options


def _generate(options: argparse.Namespace) -> Dataset:
    if options.input:
        tune_sources = options.tune_sources
        if tune_sources is None:
            tune_sources = DEFAULT_TUNE_SOURCES
        return generate_dataset(
            options.input, options.output, options.seed, tune_sources, options.workers
        )
    return generate_designated_dataset(
        options.tune_input, options.test_input, options.output, options.seed, options.workers
    )


def main(argv: Sequence[str] | None = None) -> int:
    use_utf8_output()
    options = _parse_options(argv)
    return run_and_report(partial(_generate, options))


if __name__ == "__main__":
    raise SystemExit(main())
