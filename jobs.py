import logging
import secrets
import threading
import time
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path

from api_errors import ApiError, ApiErrorCode, FileTooLargeError
from config import DEFAULT_JOB_CONFIG, JobConfig
from detectors.analyzer import Progress, Stage, analyze_video
from detectors.flow import Device
from detectors.video import check_container
from job_events import EventType, JobStream, Outcome, PendingLines, ProgressRelay
from job_worker import AnalysisWorker, AnalyzeFunction
from structured_log import describe_failure, log_event
from workspace import Workspace, remove_directory

JOB_ID_BYTES = 32
LOG_ID_LENGTH = 8
VIDEO_NAME = "video"

logger = logging.getLogger("frameguard.jobs")


def shorten_job_id(job_id: str) -> str:
    return job_id[:LOG_ID_LENGTH]


class JobState(Enum):
    RESERVED = auto()
    RUNNING = auto()
    CLEANED = auto()
    CLEANUP_FAILED = auto()


@dataclass(eq=False)
class Job:
    id: str
    reserved_at: float
    state: JobState = JobState.RESERVED
    cancelled: threading.Event = field(default_factory=threading.Event)
    finished: threading.Event = field(default_factory=threading.Event)
    interrupt_upload: Callable[[], None] | None = None
    directory: Path | None = None
    is_analyzing: bool = False
    started_at: float = 0
    finished_at: float = 0

    @property
    def video(self) -> Path:
        return self.directory / VIDEO_NAME

    def log(self, level: int, message: str, **fields: object) -> None:
        log_event(logger, level, message, job_id=shorten_job_id(self.id), **fields)


class JobManager:
    def __init__(
        self,
        temp_root: Path,
        config: JobConfig = DEFAULT_JOB_CONFIG,
        analyze: AnalyzeFunction = analyze_video,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.config = config
        self._analyze = analyze
        self._clock = clock
        self._workspace = Workspace(temp_root)
        self._guard = threading.RLock()
        self._current: Job | None = None
        self._finished: dict[str, Job] = {}

    def reserve(self) -> str:
        with self._guard:
            self._forget_expired()
            if self._current is not None:
                raise ApiError(ApiErrorCode.JOB_BUSY)
            self._current = Job(secrets.token_urlsafe(JOB_ID_BYTES), self._clock())
            return self._current.id

    @contextmanager
    def claim(self, job_id: str) -> Iterator[Job]:
        with self._guard:
            job = self._find(job_id)
            if job.state is not JobState.RESERVED:
                raise ApiError(ApiErrorCode.JOB_ALREADY_STARTED)
            job.state = JobState.RUNNING
            job.started_at = self._clock()
        try:
            yield job
        finally:
            if not job.is_analyzing:
                self._finish(job)
                if job.state is JobState.CLEANUP_FAILED:
                    raise ApiError(ApiErrorCode.CLEANUP_FAILED)

    def receive_upload(
        self, job: Job, chunks: Iterable[bytes], interrupt: Callable[[], None]
    ) -> None:
        with self._guard:
            job.interrupt_upload = interrupt
        try:
            self._store_upload(job, chunks)
        finally:
            with self._guard:
                job.interrupt_upload = None
        if job.cancelled.is_set():
            return
        if not job.video.stat().st_size:
            raise ApiError(ApiErrorCode.EMPTY_UPLOAD)
        check_container(job.video)

    def start(self, job: Job, device: Device) -> JobStream:
        lines = PendingLines(self._clock)
        stream = JobStream(lines, job.cancelled, self.config.heartbeat_interval_s, self._clock)
        relay = ProgressRelay(lines, self._clock, Progress(Stage.VALIDATING, 0, None, 0.0, device))
        threading.Thread(target=self._supervise, args=(job, lines, relay), daemon=True).start()
        job.is_analyzing = True
        job.log(logging.INFO, "任務開始分析", device=device)
        return stream

    def cancel(self, job_id: str) -> JobState:
        with self._guard:
            job = self._find(job_id)
            self._request_stop(job)
            return job.state

    def close(self) -> None:
        with self._guard:
            job = self._current
            if job is not None:
                self._request_stop(job)
        if job is not None:
            job.finished.wait(self.config.cleanup_deadline_s)
        self._workspace.close()

    def _request_stop(self, job: Job) -> None:
        if job.state is JobState.RESERVED:
            self._finish(job)
        elif job.state is JobState.RUNNING:
            job.cancelled.set()
            if job.interrupt_upload is not None:
                job.interrupt_upload()

    def _store_upload(self, job: Job, chunks: Iterable[bytes]) -> None:
        received_bytes = 0
        job.directory = self._workspace.create_directory()
        with job.video.open("wb") as file:
            if job.cancelled.is_set():
                return
            for chunk in chunks:
                if job.cancelled.is_set():
                    return
                received_bytes += len(chunk)
                if received_bytes > self.config.max_upload_bytes:
                    raise FileTooLargeError(self.config.max_upload_bytes)
                file.write(chunk)

    def _supervise(self, job: Job, lines: PendingLines, relay: ProgressRelay) -> None:
        def should_stop() -> bool:
            is_unread = lines.unread_s > self.config.disconnect_timeout_s
            if is_unread and not job.cancelled.is_set():
                job.log(logging.WARNING, "接收端已無回應，視為斷線")
                job.cancelled.set()
            return job.cancelled.is_set()

        worker = AnalysisWorker(self._analyze, self.config, relay.send, should_stop, self._clock)
        try:
            outcome = worker.run(job.video)
        except Exception as error:
            outcome = Outcome.error(ApiErrorCode.INTERNAL_ERROR, describe_failure(error))
        if outcome.type is EventType.RESULT:
            relay.send_cleaning()
        self._finish(job)
        if job.state is JobState.CLEANUP_FAILED:
            outcome = Outcome.error(ApiErrorCode.CLEANUP_FAILED, outcome.failure)
        job.log(
            logging.ERROR if outcome.type is EventType.ERROR else logging.INFO,
            "任務結束",
            outcome=outcome.label,
            elapsed_s=round(job.finished_at - job.started_at, 3),
            failure=outcome.failure,
        )
        lines.put(outcome.line, is_last=True)

    def _find(self, job_id: str) -> Job:
        self._forget_expired()
        if self._current is not None and self._current.id == job_id:
            return self._current
        if job_id in self._finished:
            return self._finished[job_id]
        raise ApiError(ApiErrorCode.JOB_NOT_FOUND)

    def _forget_expired(self) -> None:
        now = self._clock()
        job = self._current
        if (
            job is not None
            and job.state is JobState.RESERVED
            and now - job.reserved_at >= self.config.reservation_timeout_s
        ):
            self._current = None
        self._finished = {
            job_id: finished
            for job_id, finished in self._finished.items()
            if now - finished.finished_at < self.config.terminal_retention_s
        }

    def _finish(self, job: Job) -> None:
        state = JobState.CLEANED if self._remove_files(job) else JobState.CLEANUP_FAILED
        with self._guard:
            job.state = state
            job.finished_at = self._clock()
            self._finished[job.id] = job
            if self._current is job:
                self._current = None
        job.finished.set()

    def _remove_files(self, job: Job) -> bool:
        if job.directory is None:
            return True
        try:
            remove_directory(
                job.directory, self.config.cleanup_attempts, self.config.cleanup_retry_delay_s
            )
        except OSError as error:
            job.log(logging.ERROR, "暫存目錄刪除失敗", failure=describe_failure(error))
            return False
        return True
