from dataclasses import dataclass, field

import numpy as np

from config import DEFAULT_CONFIG
from detectors.analyzer import AnalysisResult, MethodResult, SharedResult, Timing
from detectors.events import FeatureSeries, Method, Status, detect_events
from detectors.video import VideoInfo
from experiments.measurement import MeasuredVideo

FPS = 30
DIFF, SSIM_LOSS, FARNEBACK, RAFT_SMALL = "diff", "ssim_loss", "farneback", "raft_small"
FEATURES = (DIFF, SSIM_LOSS, FARNEBACK, RAFT_SMALL)
MOVING = {DIFF: 3.0, SSIM_LOSS: 0.05, FARNEBACK: 1.0, RAFT_SMALL: 1.0}
JUMP = {DIFF: 12.0, SSIM_LOSS: 0.3, FARNEBACK: 6.0, RAFT_SMALL: 6.0}


@dataclass
class Scene:
    frame_count: int = 120
    size: tuple[int, int] = (64, 48)
    device: str = "cpu"
    values: dict[str, np.ndarray] = field(init=False)

    def __post_init__(self) -> None:
        self.values = {name: np.full(self.frame_count - 1, MOVING[name]) for name in FEATURES}

    def spike(self, frame: int, **levels: float) -> "Scene":
        for name, level in levels.items():
            self.values[name][frame - 1] = level
        return self

    def jump(self, frame: int, *features: str) -> "Scene":
        return self.spike(frame, **{name: JUMP[name] for name in features or FEATURES})

    def freeze(self, start: int, end_exclusive: int) -> "Scene":
        for name in FEATURES:
            self.values[name][start : end_exclusive - 1] = 0.0
        return self

    def still(self) -> "Scene":
        return self.freeze(0, self.frame_count)

    @property
    def pts_s(self) -> list[float]:
        return [index / FPS for index in range(self.frame_count)]

    @property
    def duration_s(self) -> float:
        return self.frame_count / FPS

    @property
    def ssim(self) -> list[float]:
        return (1 - self.values[SSIM_LOSS]).tolist()

    @property
    def motions(self) -> dict[Method, list[float]]:
        return {method: self.values[str(method)].tolist() for method in Method}

    def measured(self) -> MeasuredVideo:
        return MeasuredVideo.from_result(self.analysis_result())

    def analysis_result(self, total_analysis_s: float = 10.0) -> AnalysisResult:
        diff = self.values[DIFF].tolist()
        detection = detect_events(
            FeatureSeries(diff, self.ssim, self.motions),
            self.pts_s,
            self.duration_s,
            DEFAULT_CONFIG,
        )
        methods = {
            method: MethodResult(
                device=self.device,
                motion=motion,
                thresholds={},
                deletion_events=detection.methods[method].deletion_events,
                boundary_candidates=detection.methods[method].boundary_candidates,
                flow_elapsed_s=2.0,
                flow_pairs_per_second=len(motion) / 2.0,
            )
            for method, motion in self.motions.items()
        }
        return AnalysisResult(
            status=Status.NONE_DETECTED,
            video=self._video_info(),
            shared=SharedResult(diff, self.ssim, {}, (), ()),
            methods=methods,
            timing=Timing(total_analysis_s, 0.0, 0.0, self.frame_count / total_analysis_s),
            warnings=(),
        )

    def _video_info(self) -> VideoInfo:
        return VideoInfo(*self.size, FPS, self.frame_count, self.duration_s, tuple(self.pts_s))
