import logging
import shutil
import sys
import tempfile
import time
from pathlib import Path
from typing import BinaryIO

from structured_log import describe_failure, log_event

DIRECTORY_PREFIX = "frameguard-"
JOB_PREFIX = "job-"
LOCK_NAME = "owner.lock"

logger = logging.getLogger("frameguard.workspace")

if sys.platform == "win32":
    import msvcrt

    def _lock(file: BinaryIO) -> None:
        msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)

else:
    import fcntl

    def _lock(file: BinaryIO) -> None:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)


def remove_directory(directory: Path, attempts: int = 1, retry_delay_s: float = 0) -> None:
    for remaining_attempts in reversed(range(attempts)):
        try:
            shutil.rmtree(directory)
            return
        except OSError:
            if not directory.exists():
                return
            if not remaining_attempts:
                raise
            time.sleep(retry_delay_s)


def _remove_or_log(directory: Path) -> None:
    try:
        remove_directory(directory)
    except OSError as error:
        log_event(
            logger,
            logging.WARNING,
            "暫存目錄刪除失敗",
            directory=directory.name,
            failure=describe_failure(error),
        )


def _is_abandoned(directory: Path) -> bool:
    lock_path = directory / LOCK_NAME
    if directory.is_symlink() or not lock_path.is_file():
        return False
    try:
        with lock_path.open("r+b") as file:
            _lock(file)
    except OSError:
        return False
    return True


def _remove_abandoned(temp_root: Path) -> None:
    for directory in temp_root.glob(f"{DIRECTORY_PREFIX}*"):
        if _is_abandoned(directory):
            _remove_or_log(directory)


class Workspace:
    def __init__(self, temp_root: Path) -> None:
        _remove_abandoned(temp_root)
        self.path = Path(tempfile.mkdtemp(prefix=DIRECTORY_PREFIX, dir=temp_root))
        self._lock_file = (self.path / LOCK_NAME).open("wb")
        _lock(self._lock_file)

    def create_directory(self) -> Path:
        return Path(tempfile.mkdtemp(prefix=JOB_PREFIX, dir=self.path))

    def close(self) -> None:
        self._lock_file.close()
        _remove_or_log(self.path)
