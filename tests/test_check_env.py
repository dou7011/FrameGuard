import subprocess

import pytest

import scripts.check_env as check_env


def test_main_reports_missing_ffmpeg_and_returns_nonzero(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(check_env.shutil, "which", lambda name: None)

    exit_code = check_env.main()

    output = capsys.readouterr().out
    assert exit_code != 0
    assert "ffmpeg" in output
    assert "ffprobe" in output
    assert "請安裝" in output


def test_main_reports_unusable_ffmpeg_and_returns_nonzero(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(check_env.shutil, "which", lambda name: f"C:\\tools\\{name}.exe")
    monkeypatch.setattr(
        check_env.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args[0], 1, "", "無效執行檔"),
    )

    exit_code = check_env.main()

    output = capsys.readouterr().out
    assert exit_code != 0
    assert "ffmpeg: 無法執行" in output
    assert "ffprobe: 無法執行" in output
