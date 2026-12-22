import sys


def use_utf8_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def print_file_error(error: OSError, advice: str) -> None:
    location = f" {error.filename}" if error.filename else ""
    print(f"無法讀寫檔案{location}（{error.strerror or error}）。{advice}", file=sys.stderr)
