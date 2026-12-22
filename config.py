from dataclasses import dataclass, fields


@dataclass(frozen=True)
class DetectionConfig:
    neighbor_radius: int = 15
    min_valid_neighbors: int = 15
    mad_multiplier: float = 5.0
    diff_min_delta: float = 0.3
    ssim_loss_min_delta: float = 0.005
    farneback_min_delta: float = 0.02
    raft_small_min_delta: float = 0.05
    merge_distance_frames: int = 2
    freeze_max_diff: float = 0.15
    freeze_min_ssim: float = 0.999
    freeze_min_low_change_pairs: int = 4
    freeze_residue_max_diff: float = 0.7
    freeze_residue_min_ssim: float = 0.99
    freeze_residue_max_pairs: int = 3
    activity_window_pairs: int = 15
    activity_min_valid_pairs: int = 5
    activity_min_active_pairs: int = 3

    def __post_init__(self) -> None:
        for field in fields(self):
            if getattr(self, field.name) <= 0:
                raise ValueError(f"{field.name} 必須大於 0")


DEFAULT_CONFIG = DetectionConfig()
