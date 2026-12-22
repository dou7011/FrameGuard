import sys


def use_utf8_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def print_file_error(error: OSError) -> None:
    location = f" {error.filename}" if error.filename else ""
    print(
        f"無法讀寫檔案{location}（{error.strerror or error}）。"
        "請確認磁碟空間與資料夾權限後再執行；若輸出資料夾仍有內容，請改用新的資料夾。",
        file=sys.stderr,
    )
