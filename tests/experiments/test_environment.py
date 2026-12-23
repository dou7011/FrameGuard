import subprocess
from types import SimpleNamespace

import pytest

from experiments import environment


@pytest.fixture(autouse=True)
def forget_cached_hardware() -> None:
    environment.current_hardware.cache_clear()
    yield
    environment.current_hardware.cache_clear()


def test_hardware_includes_the_graphics_card_name(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(environment.torch.cuda, "is_available", lambda: True)
    monkeypatch.setattr(environment.torch.cuda, "get_device_name", lambda: "GeForce RTX 5060 Ti")

    assert environment.current_hardware().gpu == "GeForce RTX 5060 Ti"


def test_hardware_without_a_usable_card_has_no_card_name(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(environment.torch.cuda, "is_available", lambda: False)

    assert environment.current_hardware().gpu is None


@pytest.mark.parametrize(("status", "has_changes"), [("", False), (" M config.py\n", True)])
def test_source_revision_tells_whether_the_code_was_modified(
    status: str, has_changes: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    outputs = {"rev-parse": "abc123\n", "status": status}
    monkeypatch.setattr(
        environment.subprocess,
        "run",
        lambda command, **options: SimpleNamespace(stdout=outputs[command[1]]),
    )

    assert environment.source_revision() == {
        "commit": "abc123",
        "has_uncommitted_changes": has_changes,
    }


@pytest.mark.parametrize(
    "error", [FileNotFoundError("git"), subprocess.CalledProcessError(128, "git")]
)
def test_source_revision_is_unknown_without_git(
    error: Exception, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(command: list[str], **options: object) -> None:
        raise error

    monkeypatch.setattr(environment.subprocess, "run", fail)

    assert environment.source_revision() == {"commit": None, "has_uncommitted_changes": None}
