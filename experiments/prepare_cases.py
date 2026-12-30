import argparse
import csv
import sys
import tempfile
from collections.abc import Sequence
from functools import partial
from itertools import islice
from pathlib import Path

import cv2
import numpy as np

from detectors.console import use_utf8_output
from detectors.errors import VideoError
from detectors.video import iter_full_size_images
from experiments.dataset import Dataset, DatasetError, RejectedSource, Version, VersionStatus
from experiments.edits import EVENT_NAMES
from experiments.encoding import encode_h264
from experiments.generate_test import (
    DEFAULT_SEED,
    find_source_files,
    generate_dataset,
    print_rejected,
    run_and_report,
)
from experiments.output_folder import (
    ANSWERS_FILE,
    discard_output_on_failure,
    require_empty_output,
)
from experiments.reasons import Reason
from experiments.sources import probe_source

CASES_DIR = Path(__file__).resolve().parents[1] / "datasets" / "cases"
DOWNLOAD_DIR = CASES_DIR / "download"
OUTPUT_DIR = CASES_DIR / "output"
ANSWER_COLUMNS = ("影片檔名", "原始影片", "修改內容", "正確位置", "備註")
UNMODIFIED_LABEL = "沒有修改"
INVISIBLE_EDIT_NOTE = "畫面看不出變化，不適合用來核對"
CLIP_START_S = 2
CLIP_LENGTH_S = 10
CLIP_SHORT_EDGE = 720
MAX_WORKERS = 3


def _shrink_to_clip_size(image: np.ndarray) -> np.ndarray:
    height, width = image.shape[:2]
    scale = min(1, CLIP_SHORT_EDGE / min(width, height))
    size = (round(width * scale) // 2 * 2, round(height * scale) // 2 * 2)
    if size == (width, height):
        return image
    return cv2.resize(image, size, interpolation=cv2.INTER_AREA)


def write_clip(source: Path, target: Path) -> None:
    info = probe_source(source)
    rate = info.nominal_rate
    length = round(CLIP_LENGTH_S * rate)
    start = min(round(CLIP_START_S * rate), max(0, info.frame_count - length))
    images = islice(iter_full_size_images(source), start, start + length)
    encode_h264(target, map(_shrink_to_clip_size, images), rate)


def _write_clips(paths: Sequence[Path], folder: Path) -> list[RejectedSource]:
    rejected = []
    for path in paths:
        print(f"剪輯影片：{path.name}", file=sys.stderr, flush=True)
        try:
            write_clip(path, folder / path.name)
        except VideoError as error:
            rejected.append(RejectedSource(path.name, Reason.from_video_error(error)))
    return rejected


def _answer_row(version: Version) -> tuple[str, ...]:
    names = (Path(version.file).name, version.source.path.name)
    edit = version.edit
    if edit is None:
        return (*names, UNMODIFIED_LABEL, "", "")
    return (
        *names,
        f"{EVENT_NAMES[edit.kind]}（{edit.length} 幀）",
        edit.describe_position(version.source.info.nominal_rate),
        INVISIBLE_EDIT_NOTE if version.is_low_discernibility else "",
    )


def _write_answers(dataset: Dataset, path: Path) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(ANSWER_COLUMNS)
        writer.writerows(
            _answer_row(version)
            for version in dataset.versions
            if version.status == VersionStatus.GENERATED
        )


def prepare_cases(input_dir: Path, output_dir: Path) -> Dataset:
    paths = find_source_files(input_dir)
    require_empty_output(output_dir)
    with tempfile.TemporaryDirectory() as folder:
        rejected = _write_clips(paths, Path(folder))
        print_rejected(rejected)
        clip_count = len(paths) - len(rejected)
        if not clip_count:
            raise DatasetError("沒有可用的影片，請依上方原因更換後再執行。")
        dataset = generate_dataset(
            Path(folder),
            output_dir,
            DEFAULT_SEED,
            tune_sources=0,
            workers=min(MAX_WORKERS, clip_count),
        )
    with discard_output_on_failure(output_dir):
        _write_answers(dataset, output_dir / ANSWERS_FILE)
    return dataset


def main(argv: Sequence[str] | None = None) -> int:
    use_utf8_output()
    parser = argparse.ArgumentParser(description="把下載的影片做成測試影片與答案")
    parser.add_argument("--input", type=Path, default=DOWNLOAD_DIR, help="下載影片的資料夾")
    parser.add_argument("--output", type=Path, default=OUTPUT_DIR, help="輸出資料夾")
    options = parser.parse_args(argv)
    exit_code = run_and_report(partial(prepare_cases, options.input, options.output))
    if exit_code == 0:
        print(f"測試影片與答案（{ANSWERS_FILE}）在 {options.output}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
