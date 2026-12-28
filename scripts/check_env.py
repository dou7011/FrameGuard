import shutil
import subprocess
import sys

from detectors.console import use_utf8_output


def inspect_tool_version(tool: str) -> tuple[str, bool]:
    executable = shutil.which(tool)
    if executable is None:
        return f"{tool}: 未找到（請安裝並加入 PATH）", False
    try:
        result = subprocess.run(
            [executable, "-version"],
            check=False,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as error:
        return f"{tool}: 無法執行（{error}）", False
    output = result.stdout or result.stderr
    first_line = output.strip().splitlines()[0] if output.strip() else "版本資訊不可用"
    if result.returncode != 0:
        return f"{tool}: 無法執行（{first_line}；退出碼 {result.returncode}）", False
    if not first_line.startswith(f"{tool} version "):
        return f"{tool}: 找到的程式不是 {tool}（{executable}：{first_line}）", False
    return f"{tool}: {first_line}", True


def main() -> int:
    use_utf8_output()
    print(f"Python: {sys.version.split()[0]}")
    if sys.version_info[:2] != (3, 11):
        print("請使用 Python 3.11 建立 venv")

    ffmpeg_output, ffmpeg_available = inspect_tool_version("ffmpeg")
    ffprobe_output, ffprobe_available = inspect_tool_version("ffprobe")
    print(ffmpeg_output)
    print(ffprobe_output)

    try:
        import torch
    except ImportError:
        print("PyTorch: 未安裝（請依 README 安裝 CPU 或 CUDA 版）")
        torch = None
    except OSError as error:
        print(
            f"PyTorch: 無法載入（{error}）。請依 README 重新安裝，並確認已安裝 Visual C++ 執行階段"
        )
        torch = None

    if torch is not None:
        print(f"CUDA 可用: {'是' if torch.cuda.is_available() else '否'}")

    missing_tools = not ffmpeg_available or not ffprobe_available
    wrong_python = sys.version_info[:2] != (3, 11)
    return 1 if missing_tools or wrong_python or torch is None else 0


if __name__ == "__main__":
    raise SystemExit(main())
