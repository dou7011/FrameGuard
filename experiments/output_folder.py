import shutil
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path

from experiments.dataset import DatasetError

VIDEOS_FOLDER = "videos"
MANIFEST_FILE = "manifest.json"
ANNOTATIONS_FILE = "annotations.json"
ANSWERS_FILE = "answers.csv"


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


def require_empty_output(output_dir: Path) -> None:
    if not output_dir.exists():
        return
    if not output_dir.is_dir() or any(
        not path.name.startswith(".") for path in output_dir.iterdir()
    ):
        raise DatasetError(
            f"輸出資料夾 {output_dir} 已有內容，請先確認並清空，或指定新的資料夾，再重新執行。"
        )
