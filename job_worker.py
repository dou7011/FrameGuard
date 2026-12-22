import multiprocessing
import signal
import time
from collections.abc import Callable
from contextlib import suppress
from multiprocessing.connection import Connection
from multiprocessing.process import BaseProcess
from multiprocessing.synchronize import Event as ProcessEvent
from pathlib import Path

from api_errors import ApiErrorCode
from config import DEFAULT_CONFIG, DetectionConfig, JobConfig
from detectors.analyzer import AnalysisCancelledError, AnalysisResult, Progress
from detectors.errors import VideoError
from detectors.flow import ModelNotReadyError
from job_events import Outcome
from structured_log import describe_failure

WORKER_POLL_S = 0.05

AnalyzeFunction = Callable[
    [Path, DetectionConfig, Callable[[Progress], None], Callable[[], bool]], AnalysisResult
]


def _analyze_to_outcome(
    analyze: AnalyzeFunction, video: Path, cancel: ProcessEvent, sender: Connection
) -> Outcome:
    try:
        return Outcome.result(analyze(video, DEFAULT_CONFIG, sender.send, cancel.is_set).to_dict())
    except AnalysisCancelledError:
        return Outcome.cancelled()
    except VideoError as error:
        return Outcome.error(error.code, describe_failure(error))
    except ModelNotReadyError as error:
        return Outcome.error(ApiErrorCode.MODEL_NOT_READY, describe_failure(error))
    except RuntimeError as error:
        return Outcome.error(ApiErrorCode.ANALYSIS_FAILED, describe_failure(error))
    except Exception as error:
        return Outcome.error(ApiErrorCode.INTERNAL_ERROR, describe_failure(error))


def _run_worker(
    analyze: AnalyzeFunction, video: Path, cancel: ProcessEvent, sender: Connection
) -> None:
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    with sender, suppress(BrokenPipeError):
        sender.send(_analyze_to_outcome(analyze, video, cancel, sender))


def _poll_message(process: BaseProcess, receiver: Connection) -> Progress | Outcome | None:
    was_alive = process.is_alive()
    if receiver.poll(WORKER_POLL_S):
        return receiver.recv()
    if not was_alive:
        raise EOFError
    return None


def _stop(process: BaseProcess, exit_timeout_s: float) -> None:
    if process.pid is None:
        return
    process.join(exit_timeout_s)
    for force in (process.terminate, process.kill):
        if not process.is_alive():
            return
        force()
        process.join(exit_timeout_s)


class AnalysisWorker:
    def __init__(
        self,
        analyze: AnalyzeFunction,
        config: JobConfig,
        on_progress: Callable[[Progress], None],
        should_stop: Callable[[], bool],
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._analyze = analyze
        self._config = config
        self._on_progress = on_progress
        self._should_stop = should_stop
        self._clock = clock

    def run(self, video: Path) -> Outcome:
        if self._should_stop():
            return Outcome.cancelled()
        context = multiprocessing.get_context("spawn")
        cancel = context.Event()
        receiver, sender = context.Pipe(duplex=False)
        process = context.Process(
            target=_run_worker, args=(self._analyze, video, cancel, sender), daemon=True
        )
        with receiver:
            try:
                with sender:
                    process.start()
                return self._relay_until_finished(process, receiver, cancel)
            finally:
                _stop(process, self._config.worker_exit_timeout_s)

    def _relay_until_finished(
        self, process: BaseProcess, receiver: Connection, cancel: ProcessEvent
    ) -> Outcome:
        cancelled_at: float | None = None
        while True:
            if cancelled_at is None and self._should_stop():
                cancel.set()
                cancelled_at = self._clock()
            if cancelled_at is not None and self._has_exceeded_grace(cancelled_at):
                return Outcome.cancelled("未在寬限時間內停止，已強制結束")
            try:
                message = _poll_message(process, receiver)
            except (EOFError, OSError) as error:
                message = self._describe_crash(process, error)
            if isinstance(message, Progress):
                self._on_progress(message)
            elif message is not None:
                return Outcome.cancelled() if self._should_stop() else message

    def _has_exceeded_grace(self, cancelled_at: float) -> bool:
        return self._clock() - cancelled_at >= self._config.cancel_grace_s

    def _describe_crash(self, process: BaseProcess, error: Exception) -> Outcome:
        process.join(self._config.worker_exit_timeout_s)
        failure = f"分析程序意外結束，結束碼 {process.exitcode}，{describe_failure(error)}"
        return Outcome.error(ApiErrorCode.INTERNAL_ERROR, failure)
