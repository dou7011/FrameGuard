import socket
from pathlib import Path

import pytest

import app
from config import DEFAULT_JOB_CONFIG, SERVER_HOST, SERVER_PORT, JobConfig


def test_time_limits_match_the_project_rule() -> None:
    config = DEFAULT_JOB_CONFIG

    assert config.cancel_notice_s == 2
    assert config.cancel_grace_s == 5
    assert config.cleanup_deadline_s == 10
    assert config.heartbeat_interval_s == 5
    assert config.max_missed_heartbeats == 3
    assert config.reservation_timeout_s == 60
    assert config.disconnect_timeout_s == 15
    assert config.upload_discard_limit_s == 5
    assert config.worker_exit_timeout_s == 1


@pytest.mark.parametrize(
    "settings",
    [
        {"heartbeat_interval_s": 0},
        {"max_upload_bytes": -1},
        {"cancel_grace_s": 10, "cleanup_deadline_s": 10},
        {"cancel_grace_s": 6},
        {"cleanup_attempts": 20},
    ],
)
def test_invalid_time_limits_are_rejected(settings: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        JobConfig(**settings)


def test_server_listens_only_on_this_computer_and_leaves_no_files(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    calls = []
    monkeypatch.setattr(app.tempfile, "gettempdir", lambda: str(tmp_path))
    monkeypatch.setattr(app, "is_port_in_use", lambda: False)
    monkeypatch.setattr(app.Flask, "run", lambda self, **options: calls.append(options))

    assert app.main() == 0

    assert calls == [
        {
            "host": "127.0.0.1",
            "port": SERVER_PORT,
            "threaded": True,
            "debug": False,
            "use_reloader": False,
            "request_handler": app.RequestHandler,
        }
    ]
    assert list(tmp_path.iterdir()) == []
    assert app.RequestHandler.timeout == DEFAULT_JOB_CONFIG.disconnect_timeout_s


def test_second_server_explains_that_one_is_already_running(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    with socket.create_server((SERVER_HOST, 0)) as listener:
        monkeypatch.setattr(app, "SERVER_PORT", listener.getsockname()[1])

        assert app.main() == 1

    assert "已被使用" in capsys.readouterr().err
