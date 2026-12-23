import platform
import subprocess
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import torch

PROJECT_FOLDER = Path(__file__).parent.parent
GIT_TIMEOUT_S = 10


@dataclass(frozen=True)
class Hardware:
    processor: str
    gpu: str | None
    system: str


@cache
def current_hardware() -> Hardware:
    return Hardware(
        processor=platform.processor() or platform.machine(),
        gpu=torch.cuda.get_device_name() if torch.cuda.is_available() else None,
        system=platform.platform(),
    )


def _run_git(*arguments: str) -> str:
    return subprocess.run(
        ["git", *arguments],
        cwd=PROJECT_FOLDER,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=GIT_TIMEOUT_S,
    ).stdout


def source_revision() -> dict[str, object]:
    try:
        return {
            "commit": _run_git("rev-parse", "HEAD").strip(),
            "has_uncommitted_changes": bool(_run_git("status", "--porcelain").strip()),
        }
    except (OSError, subprocess.SubprocessError):
        return {"commit": None, "has_uncommitted_changes": None}
