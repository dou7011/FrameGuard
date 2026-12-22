import io
import select
import socket
import threading
import time

from werkzeug.serving import WSGIRequestHandler

from config import DEFAULT_JOB_CONFIG

INTERRUPT_ENVIRON_KEY = "frameguard.interrupt_upload"
STREAM_ENVIRON_KEY = "frameguard.stream"
INTERRUPT_POLL_S = 0.1


class InterruptibleReader(io.RawIOBase):
    def __init__(self, connection: socket.socket, timeout_s: float) -> None:
        self._connection = connection
        self._timeout_s = timeout_s
        self._interrupted = threading.Event()

    def readable(self) -> bool:
        return True

    def interrupt(self) -> None:
        self._interrupted.set()

    def readinto(self, buffer: memoryview) -> int:
        deadline = time.monotonic() + self._timeout_s
        while not self._interrupted.is_set():
            if select.select([self._connection], [], [], INTERRUPT_POLL_S)[0]:
                return self._connection.recv_into(buffer)
            if time.monotonic() >= deadline:
                raise TimeoutError
        raise ConnectionAbortedError


class RequestHandler(WSGIRequestHandler):
    timeout = DEFAULT_JOB_CONFIG.disconnect_timeout_s

    def setup(self) -> None:
        super().setup()
        self.rfile.close()
        self._reader = InterruptibleReader(self.connection, self.timeout)
        self.rfile = io.BufferedReader(self._reader)

    def make_environ(self) -> dict[str, object]:
        return {**super().make_environ(), INTERRUPT_ENVIRON_KEY: self._reader.interrupt}

    def connection_dropped(
        self, error: BaseException, environ: dict[str, object] | None = None
    ) -> None:
        stream = (environ or {}).get(STREAM_ENVIRON_KEY)
        if stream is not None:
            stream.close()

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        pass
