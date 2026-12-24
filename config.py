from dataclasses import dataclass, fields

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8765
PORT_CHECK_TIMEOUT_S = 0.5
BYTES_PER_MIB = 1024 * 1024
WORKER_STOP_STEPS = 3


@dataclass(frozen=True)
class _PositiveSettings:
    def __post_init__(self) -> None:
        for field in fields(self):
            if getattr(self, field.name) <= 0:
                raise ValueError(f"{field.name} 必須大於 0")


@dataclass(frozen=True)
class DetectionConfig(_PositiveSettings):
    neighbor_radius: int = 15
    min_valid_neighbors: int = 15
    mad_multiplier: float = 5.0
    diff_min_delta: float = 1.5
    ssim_loss_min_delta: float = 0.06
    farneback_min_delta: float = 0.4
    raft_small_min_delta: float = 0.05
    merge_distance_frames: int = 2
    freeze_max_diff: float = 0.0375
    freeze_min_ssim: float = 0.999
    freeze_min_low_change_pairs: int = 4
    freeze_residue_max_diff: float = 0.7
    freeze_residue_min_ssim: float = 0.99
    freeze_residue_max_pairs: int = 3
    freeze_max_gap_pairs: int = 1
    activity_window_pairs: int = 15
    activity_min_valid_pairs: int = 5
    activity_min_active_pairs: int = 3


@dataclass(frozen=True)
class BaselineConfig(_PositiveSettings):
    diff_min_delta: float = 1.5
    ssim_loss_min_delta: float = 0.04
    farneback_min_delta: float = 2.4
    raft_small_min_delta: float = 1.5
    freeze_max_diff: float = 0.0375
    freeze_min_ssim: float = 0.99975


@dataclass(frozen=True)
class JobConfig(_PositiveSettings):
    cancel_notice_s: float = 2
    cancel_grace_s: float = 5
    worker_exit_timeout_s: float = 1
    cleanup_deadline_s: float = 10
    heartbeat_interval_s: float = 5
    max_missed_heartbeats: int = 3
    reservation_timeout_s: float = 60
    terminal_retention_s: float = 60
    cleanup_attempts: int = 10
    cleanup_retry_delay_s: float = 0.2
    max_upload_bytes: int = 200 * BYTES_PER_MIB
    upload_discard_limit_s: float = 5

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.longest_cleanup_s >= self.cleanup_deadline_s:
            raise ValueError("取消寬限、強制結束與刪檔重試的總時間必須小於 cleanup_deadline_s")

    @property
    def longest_cleanup_s(self) -> float:
        stopping_s = self.cancel_grace_s + WORKER_STOP_STEPS * self.worker_exit_timeout_s
        return stopping_s + (self.cleanup_attempts - 1) * self.cleanup_retry_delay_s

    @property
    def disconnect_timeout_s(self) -> float:
        return self.heartbeat_interval_s * self.max_missed_heartbeats


DEFAULT_CONFIG = DetectionConfig()
DEFAULT_BASELINE_CONFIG = BaselineConfig()
DEFAULT_JOB_CONFIG = JobConfig()
