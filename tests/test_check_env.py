import builtins
import subprocess
import sys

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


@pytest.mark.parametrize(
    ("first_line", "is_available"),
    [
        ("ffprobe version 9.1 Copyright (c) 2007-2026 the FFmpeg developers", True),
        ("ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers", False),
        ("", False),
    ],
)
def test_ffprobe_is_available_only_when_it_identifies_itself(
    monkeypatch: pytest.MonkeyPatch, first_line: str, is_available: bool
) -> None:
    monkeypatch.setattr(check_env.shutil, "which", lambda name: f"/tools/{name}")
    monkeypatch.setattr(
        check_env.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args[0], 0, first_line, ""),
    )

    output, available = check_env.inspect_tool_version("ffprobe")

    assert available is is_available
    assert ("不是 ffprobe" in output) is not is_available


def test_main_explains_a_pytorch_that_cannot_be_loaded(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    real_import = builtins.__import__

    def fail_for_torch(name: str, *arguments: object, **options: object) -> object:
        if name == "torch":
            raise OSError("[WinError 126] 找不到指定的模組")
        return real_import(name, *arguments, **options)

    monkeypatch.setattr(builtins, "__import__", fail_for_torch)
    monkeypatch.setattr(check_env, "inspect_tool_version", lambda tool: (f"{tool}: 1.0", True))

    assert check_env.main() == 1

    output = capsys.readouterr().out
    assert "PyTorch: 無法載入" in output
    assert "WinError 126" in output


def test_tool_with_undecodable_version_text_is_still_recognized(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    script = (
        "import sys; sys.stdout.buffer.write("
        "'ffmpeg version 9.1 \u7de8\u8b6f'.encode() + bytes([0xFF, 0x0A]))"
    )
    run = subprocess.run
    monkeypatch.setattr(check_env.shutil, "which", lambda name: f"/tools/{name}")
    monkeypatch.setattr(
        check_env.subprocess,
        "run",
        lambda arguments, **options: run([sys.executable, "-c", script], **options),
    )

    output, available = check_env.inspect_tool_version("ffmpeg")

    assert available
    assert "編譯" in output
