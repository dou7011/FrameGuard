import json
import socket
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

from werkzeug.serving import make_server
from werkzeug.test import TestResponse

from app import RequestHandler, create_app
from config import JobConfig
from detectors.analyzer import analyze_video
from job_worker import AnalyzeFunction
from jobs import JobManager

OCTET_STREAM = "application/octet-stream"
TERMINAL_TYPES = {"result", "cancelled", "error"}
POLL_INTERVAL_S = 0.02
WAIT_LIMIT_S = 30


def wait_until(is_done: Callable[[], bool], limit_s: float = WAIT_LIMIT_S) -> None:
    deadline = time.monotonic() + limit_s
    while not is_done():
        assert time.monotonic() < deadline, f"{limit_s} 秒內未達成預期狀態"
        time.sleep(POLL_INTERVAL_S)


def read_events(response: TestResponse) -> list[dict[str, object]]:
    return [json.loads(line) for line in response.iter_encoded()]


def open_upload(port: int, job_id: str, length: int) -> socket.socket:
    connection = socket.create_connection(("127.0.0.1", port), timeout=30)
    head = (
        f"POST /api/jobs/{job_id}/analyze HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
        f"Content-Type: {OCTET_STREAM}\r\nContent-Length: {length}\r\n\r\n"
    )
    connection.sendall(head.encode())
    return connection


@contextmanager
def serve_api() -> Iterator[Callable[["ApiHarness"], int]]:
    servers = []

    def start(api: ApiHarness) -> int:
        server = make_server("127.0.0.1", 0, api.app, threaded=True, request_handler=RequestHandler)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        servers.append((server, thread))
        return server.port

    try:
        yield start
    finally:
        for server, thread in servers:
            server.shutdown()
            thread.join()
            server.server_close()


class ApiHarness:
    def __init__(
        self,
        temp_root: Path,
        config: JobConfig | None = None,
        analyze: AnalyzeFunction = analyze_video,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        temp_root.mkdir(exist_ok=True)
        self.temp_root = temp_root
        self.config = config or JobConfig()
        self.jobs = JobManager(temp_root, self.config, analyze, clock)
        self.app = create_app(self.jobs)

    def request(self, method: str, path: str, **options: object) -> TestResponse:
        return self.app.test_client().open(path, method=method, **options)

    def reserve(self) -> str:
        response = self.request("POST", "/api/jobs")
        assert response.status_code == 201, response.get_data(as_text=True)
        return response.json["job_id"]

    def upload(self, job_id: str, body: bytes, **options: object) -> TestResponse:
        settings = {"data": body, "content_type": OCTET_STREAM, **options}
        return self.request("POST", f"/api/jobs/{job_id}/analyze", **settings)

    def analyze(self, body: bytes) -> TestResponse:
        return self.upload(self.reserve(), body)

    def cancel(self, job_id: str) -> TestResponse:
        return self.request("DELETE", f"/api/jobs/{job_id}")

    def wait_until_cleaned(self, job_id: str, limit_s: float = WAIT_LIMIT_S) -> None:
        wait_until(lambda: self.cancel(job_id).status_code != 202, limit_s)
        assert self.cancel(job_id).status_code == 204

    def job_directories(self) -> list[Path]:
        return list(self.temp_root.glob("frameguard-*/job-*"))
