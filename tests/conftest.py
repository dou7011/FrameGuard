import json
import logging
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

import app
from detectors.flow import is_raft_cache_ready
from structured_log import JsonFormatter
from tests.api_harness import ApiHarness, serve_api
from tests.video_factory import paint_textured_walker, remux, write_video


@pytest.fixture
def make_api(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Callable[..., ApiHarness]]:
    monkeypatch.setattr(app, "is_raft_cache_ready", lambda: True)
    harnesses: list[ApiHarness] = []

    def make(**options: object) -> ApiHarness:
        harnesses.append(ApiHarness(tmp_path / "temp", **options))
        return harnesses[-1]

    yield make
    for harness in harnesses:
        harness.jobs.close()


@pytest.fixture
def serve() -> Iterator[Callable[[ApiHarness], int]]:
    with serve_api() as start:
        yield start


@pytest.fixture
def read_logs(caplog: pytest.LogCaptureFixture) -> Iterator[Callable[[], list[dict[str, object]]]]:
    original = caplog.handler.formatter
    caplog.handler.setFormatter(JsonFormatter())
    caplog.set_level(logging.DEBUG)
    yield lambda: [json.loads(line) for line in caplog.text.splitlines()]
    caplog.handler.setFormatter(original)


@pytest.fixture
def raft_weights() -> None:
    if not is_raft_cache_ready():
        pytest.fail("RAFT 權重尚未準備，請先執行 python -m scripts.prepare_model")


@pytest.fixture(scope="session")
def video_path(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("videos") / "private-name.mp4"
    return write_video(path, 17, size=(160, 96), paint=paint_textured_walker)


@pytest.fixture(scope="session")
def video(video_path: Path) -> bytes:
    return video_path.read_bytes()


@pytest.fixture(scope="session")
def mkv(video_path: Path, tmp_path_factory: pytest.TempPathFactory) -> bytes:
    return remux(video_path, tmp_path_factory.mktemp("mkv") / "video.mkv").read_bytes()
