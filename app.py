import logging
import secrets
import socket
import sys
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import suppress
from http import HTTPStatus
from pathlib import Path
from urllib.parse import urlsplit

from flask import Blueprint, Flask, Response, g, jsonify, render_template, request
from werkzeug.exceptions import ClientDisconnected, HTTPException, MethodNotAllowed, NotFound

from api_errors import ERRORS, ApiError, ApiErrorCode, FileTooLargeError, error_body
from config import BYTES_PER_MIB, PORT_CHECK_TIMEOUT_S, SERVER_HOST, SERVER_PORT
from detectors.console import use_utf8_output
from detectors.errors import ErrorCode, VideoError
from detectors.flow import Device, choose_device, is_raft_cache_ready
from detectors.limits import MAX_DURATION_S, MIN_FRAME_COUNT
from jobs import JobManager, JobState, shorten_job_id
from request_handler import INTERRUPT_ENVIRON_KEY, STREAM_ENVIRON_KEY, RequestHandler
from structured_log import JsonFormatter, describe_failure, log_event

API_PREFIX = "/api"
LOCAL_HOST_NAMES = {SERVER_HOST, "localhost"}
TRUSTED_FETCH_SITES = {"same-origin", "none"}
UPLOAD_MIMETYPE = "application/octet-stream"
STREAM_MIMETYPE = "application/x-ndjson"
UPLOAD_CHUNK_BYTES = 64 * 1024
REQUEST_ID_BYTES = 4

logger = logging.getLogger("frameguard.app")


def _identify_request() -> None:
    g.request_id = secrets.token_hex(REQUEST_ID_BYTES)
    g.started_at = time.monotonic()


def _log_request(level: int, message: str, **fields: object) -> None:
    job_id = (request.view_args or {}).get("job_id")
    if job_id is not None:
        fields["job_id"] = shorten_job_id(job_id)
    log_event(logger, level, message, request_id=g.request_id, **fields)


def _log_response(response: Response) -> Response:
    _log_request(
        logging.INFO,
        "請求完成",
        method=request.method,
        route=request.url_rule.rule if request.url_rule else None,
        status=response.status_code,
        elapsed_s=round(time.monotonic() - g.started_at, 3),
    )
    return response


def _is_api_request() -> bool:
    return request.path.startswith(f"{API_PREFIX}/")


def _is_same_origin() -> bool:
    if urlsplit(request.host_url).hostname not in LOCAL_HOST_NAMES:
        return False
    if request.headers.get("Sec-Fetch-Site", "same-origin") not in TRUSTED_FETCH_SITES:
        return False
    own_origin = request.host_url.rstrip("/")
    return request.headers.get("Origin", own_origin) == own_origin


def _reject_cross_origin() -> None:
    if _is_api_request() and not _is_same_origin():
        raise ApiError(ApiErrorCode.CROSS_ORIGIN_FORBIDDEN)


def _forbid_caching(response: Response) -> Response:
    response.headers["Cache-Control"] = "no-store"
    return response


def _error_response(code: ErrorCode | ApiErrorCode, message: str | None = None) -> Response:
    response = jsonify(error_body(code, message))
    response.status_code = ERRORS[code].http_status or HTTPStatus.INTERNAL_SERVER_ERROR
    return response


def _handle_known_error(error: ApiError | VideoError) -> Response:
    _log_request(logging.INFO, "請求遭拒", code=error.code, failure=describe_failure(error))
    return _error_response(error.code, error.message)


def _handle_http_error(error: HTTPException) -> Response | HTTPException:
    if not _is_api_request():
        return error
    if isinstance(error, NotFound):
        return _error_response(ApiErrorCode.ROUTE_NOT_FOUND)
    if isinstance(error, MethodNotAllowed):
        response = _error_response(ApiErrorCode.METHOD_NOT_ALLOWED)
        response.headers["Allow"] = ", ".join(sorted(error.valid_methods or ()))
        return response
    return _handle_unexpected_error(error)


def _handle_unexpected_error(error: Exception) -> Response:
    _log_request(logging.ERROR, "請求處理失敗", failure=describe_failure(error))
    return _error_response(ApiErrorCode.INTERNAL_ERROR)


def _handle_interrupted_upload(error: ClientDisconnected) -> Response:
    _log_request(logging.WARNING, "上傳連線中斷", failure=describe_failure(error))
    return _error_response(ApiErrorCode.INTERNAL_ERROR)


def _empty_response(status: HTTPStatus) -> Response:
    response = Response(status=status)
    del response.headers["Content-Type"]
    return response


def _read_upload(is_cancelled: Callable[[], bool]) -> Iterator[bytes]:
    try:
        while chunk := request.stream.read(UPLOAD_CHUNK_BYTES):
            yield chunk
    except ClientDisconnected:
        if not is_cancelled():
            raise


def _ignore_interrupt() -> None:
    pass


def _discard_upload(limit_s: float) -> None:
    deadline = time.monotonic() + limit_s
    with suppress(ClientDisconnected, OSError):
        while time.monotonic() < deadline and request.stream.read(UPLOAD_CHUNK_BYTES):
            pass


def _create_api(jobs: JobManager) -> Blueprint:
    api = Blueprint("api", __name__, url_prefix=API_PREFIX)
    max_upload_bytes = jobs.config.max_upload_bytes

    @api.post("/jobs")
    def reserve() -> tuple[dict[str, object], HTTPStatus]:
        if not is_raft_cache_ready():
            raise ApiError(ApiErrorCode.MODEL_NOT_READY)
        device = Device(choose_device().type)
        limits = {
            "max_upload_bytes": max_upload_bytes,
            "max_duration_s": MAX_DURATION_S,
            "min_frame_count": MIN_FRAME_COUNT,
            "reservation_timeout_s": jobs.config.reservation_timeout_s,
        }
        body = {"job_id": jobs.reserve(), "device": device, "limits": limits}
        return body, HTTPStatus.CREATED

    @api.post("/jobs/<job_id>/analyze")
    def analyze(job_id: str) -> Response:
        try:
            with jobs.claim(job_id) as job:
                if request.mimetype != UPLOAD_MIMETYPE:
                    raise ApiError(ApiErrorCode.UNSUPPORTED_CONTENT_TYPE)
                if (request.content_length or 0) > max_upload_bytes:
                    raise FileTooLargeError(max_upload_bytes)
                interrupt = request.environ.get(INTERRUPT_ENVIRON_KEY, _ignore_interrupt)
                jobs.receive_upload(job, _read_upload(job.cancelled.is_set), interrupt)
                stream = jobs.start(job, Device(choose_device().type))
        except (ApiError, VideoError) as error:
            if error.code is not ApiErrorCode.JOB_NOT_FOUND:
                _discard_upload(jobs.config.upload_discard_limit_s)
            raise
        request.environ[STREAM_ENVIRON_KEY] = stream
        return Response(stream, mimetype=STREAM_MIMETYPE)

    @api.delete("/jobs/<job_id>")
    def cancel(job_id: str) -> Response:
        state = jobs.cancel(job_id)
        if state is JobState.CLEANUP_FAILED:
            raise ApiError(ApiErrorCode.CLEANUP_FAILED)
        is_cleaned = state is JobState.CLEANED
        return _empty_response(HTTPStatus.NO_CONTENT if is_cleaned else HTTPStatus.ACCEPTED)

    return api


def create_app(jobs: JobManager) -> Flask:
    app = Flask(__name__)
    app.config["PROVIDE_AUTOMATIC_OPTIONS"] = False
    app.json.ensure_ascii = False
    app.url_map.merge_slashes = False
    app.before_request(_identify_request)
    app.before_request(_reject_cross_origin)
    app.after_request(_log_response)
    app.after_request(_forbid_caching)
    app.register_error_handler(ApiError, _handle_known_error)
    app.register_error_handler(VideoError, _handle_known_error)
    app.register_error_handler(ClientDisconnected, _handle_interrupted_upload)
    app.register_error_handler(HTTPException, _handle_http_error)
    app.register_error_handler(Exception, _handle_unexpected_error)
    app.register_blueprint(_create_api(jobs))

    @app.get("/")
    def index() -> str:
        return render_template(
            "index.html",
            max_upload_bytes=jobs.config.max_upload_bytes,
            max_upload_mib=jobs.config.max_upload_bytes // BYTES_PER_MIB,
            max_duration_s=MAX_DURATION_S,
        )

    return app


def _configure_logging() -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    logging.getLogger("werkzeug").setLevel(logging.WARNING)


def is_port_in_use() -> bool:
    try:
        with socket.create_connection((SERVER_HOST, SERVER_PORT), PORT_CHECK_TIMEOUT_S):
            return True
    except OSError:
        return False


def main() -> int:
    use_utf8_output()
    _configure_logging()
    if is_port_in_use():
        print(
            f"連接埠 {SERVER_PORT} 已被使用，FrameGuard 可能已在執行。"
            f"請先開啟 http://{SERVER_HOST}:{SERVER_PORT} 確認，或關閉佔用的程式後再試。",
            file=sys.stderr,
        )
        return 1
    jobs = JobManager(Path(tempfile.gettempdir()))
    print(f"FrameGuard 已啟動：http://{SERVER_HOST}:{SERVER_PORT}（按 Ctrl+C 停止）")
    try:
        create_app(jobs).run(
            host=SERVER_HOST,
            port=SERVER_PORT,
            threaded=True,
            debug=False,
            use_reloader=False,
            request_handler=RequestHandler,
        )
    finally:
        jobs.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
