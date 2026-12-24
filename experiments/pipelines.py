import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from enum import StrEnum
from itertools import product

import numpy as np

from config import DEFAULT_BASELINE_CONFIG, DEFAULT_CONFIG, DetectionConfig
from detectors.events import (
    Baseline,
    DetectionResult,
    EventKind,
    IntervalEvent,
    LowChangeLimits,
    Method,
    Status,
    build_baseline,
    build_deletion_baselines,
    detect_events,
    find_deletion_frames,
    find_freezes,
    find_spike_frames,
    frames_within,
)
from experiments.measurement import MeasuredVideo
from experiments.scoring import Span, Summary, match_events, summarize

DELTA_SCALES = (
    0.0625,
    0.125,
    0.25,
    0.5,
    0.75,
    1.0,
    1.5,
    2.0,
    3.0,
    5.0,
    8.0,
    12.0,
    20.0,
    30.0,
    50.0,
    80.0,
    120.0,
    200.0,
    320.0,
    500.0,
)
FREEZE_SCALES = (0.0625, 0.125, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0)
THRESHOLD_DECIMALS = 6
MIN_FREEZE_DURATION_S = 0.5
TIMESTAMP_TOLERANCE_S = 0.003

OnTrial = Callable[[int, int], None]
FramesByVideo = Mapping[int, set[int]]
Baselines = Mapping[int, Baseline]


class Pipeline(StrEnum):
    DIFF = "diff"
    SSIM = "ssim"
    FARNEBACK = "farneback"
    RAFT_SMALL = "raft_small"
    FARNEBACK_SSIM = "farneback_ssim"
    RAFT_SMALL_SSIM = "raft_small_ssim"
    FREEZE_DIFF = "freeze_diff"
    FREEZE_SSIM = "freeze_ssim"
    FREEZE = "freeze"

    @property
    def event_kind(self) -> EventKind:
        return EventKind.FREEZE if self in FREEZE_PIPELINES else EventKind.DELETION


class Condition(StrEnum):
    MAIN = "main"
    UNSUPPRESSED_BOUNDARIES = "unsuppressed_boundaries"
    MIN_HALF_SECOND = "min_half_second"


FREEZE_PIPELINES = frozenset({Pipeline.FREEZE_DIFF, Pipeline.FREEZE_SSIM, Pipeline.FREEZE})
PIPELINES_BY_CONDITION = {
    Condition.MAIN: tuple(Pipeline),
    Condition.UNSUPPRESSED_BOUNDARIES: tuple(
        pipeline for pipeline in Pipeline if pipeline.event_kind == EventKind.DELETION
    ),
    Condition.MIN_HALF_SECOND: tuple(
        pipeline for pipeline in Pipeline if pipeline.event_kind == EventKind.FREEZE
    ),
}
MAIN_RULES = {
    Pipeline.FARNEBACK_SSIM: Method.FARNEBACK,
    Pipeline.RAFT_SMALL_SSIM: Method.RAFT_SMALL,
}
FLOW_DELTA_FIELDS = {
    Method.FARNEBACK: "farneback_min_delta",
    Method.RAFT_SMALL: "raft_small_min_delta",
}
BASELINE_DELTA_FIELDS = {
    Pipeline.DIFF: "diff_min_delta",
    Pipeline.SSIM: "ssim_loss_min_delta",
    Pipeline.FARNEBACK: "farneback_min_delta",
    Pipeline.RAFT_SMALL: "raft_small_min_delta",
}
FREEZE_LIMIT_FIELDS = {
    Pipeline.FREEZE_DIFF: "freeze_max_diff",
    Pipeline.FREEZE_SSIM: "freeze_min_ssim",
}
INITIAL_THRESHOLDS = {
    "diff_min_delta": 0.3,
    "ssim_loss_min_delta": 0.005,
    "farneback_min_delta": 0.02,
    "raft_small_min_delta": 0.05,
    "freeze_max_diff": 0.15,
    "freeze_min_ssim": 0.999,
}


def _select_thresholds(
    fields_by_pipeline: Mapping[Pipeline, str], thresholds: Mapping[str, float]
) -> dict[Pipeline, float]:
    return {pipeline: thresholds[name] for pipeline, name in fields_by_pipeline.items()}


@dataclass(frozen=True)
class Settings:
    detection: DetectionConfig = DEFAULT_CONFIG
    baseline_min_deltas: Mapping[Pipeline, float] = field(
        default_factory=lambda: _select_thresholds(
            BASELINE_DELTA_FIELDS, asdict(DEFAULT_BASELINE_CONFIG)
        )
    )
    freeze_baseline_limits: Mapping[Pipeline, float] = field(
        default_factory=lambda: _select_thresholds(
            FREEZE_LIMIT_FIELDS, asdict(DEFAULT_BASELINE_CONFIG)
        )
    )

    def to_document(self) -> dict[str, object]:
        return {
            "detection": asdict(self.detection),
            "baseline_min_deltas": {
                str(pipeline): delta for pipeline, delta in self.baseline_min_deltas.items()
            },
            "freeze_baseline_limits": {
                str(pipeline): limit for pipeline, limit in self.freeze_baseline_limits.items()
            },
        }


FIXED_SETTINGS = Settings()


def reset_thresholds(settings: Settings) -> Settings:
    return Settings(
        detection=replace(settings.detection, **INITIAL_THRESHOLDS),
        baseline_min_deltas=_select_thresholds(BASELINE_DELTA_FIELDS, INITIAL_THRESHOLDS),
        freeze_baseline_limits=_select_thresholds(FREEZE_LIMIT_FIELDS, INITIAL_THRESHOLDS),
    )


@dataclass(frozen=True)
class Detection:
    status: Status
    undetermined_count: int
    spans: Mapping[Condition, Mapping[Pipeline, tuple[Span, ...]]]


@dataclass(frozen=True)
class LabeledVideo:
    measured: MeasuredVideo
    events: Mapping[EventKind, Sequence[Span]]


@dataclass(frozen=True)
class EdgeThreshold:
    pipeline: Pipeline
    name: str
    value: float


@dataclass(frozen=True)
class TuningResult:
    settings: Settings
    trials: Sequence[Mapping[str, object]]
    edge_thresholds: tuple[EdgeThreshold, ...]


@dataclass(frozen=True)
class _Trial:
    pipeline: Pipeline
    scales: tuple[float, ...]
    thresholds: Mapping[str, float]
    summary: Summary

    @property
    def distance_from_initial(self) -> float:
        return sum(abs(math.log(scale)) for scale in self.scales)

    @property
    def rank(self) -> tuple[float, float, float]:
        has_annotated_events = self.summary["tp"] + self.summary["fn"] > 0
        if not has_annotated_events:
            return (0.0, 0.0, -self.distance_from_initial)
        return (self.summary["f1"], -self.summary["fp"], -self.distance_from_initial)

    @property
    def edge_thresholds(self) -> list[EdgeThreshold]:
        searched = FREEZE_SCALES if self.pipeline in FREEZE_PIPELINES else DELTA_SCALES
        edges = {searched[0], searched[-1]}
        return [
            EdgeThreshold(self.pipeline, name, value)
            for scale, (name, value) in zip(self.scales, self.thresholds.items(), strict=True)
            if scale in edges
        ]

    def to_document(self) -> dict[str, object]:
        return {
            "pipeline": str(self.pipeline),
            "thresholds": dict(self.thresholds),
            **self.summary,
        }


def _to_freeze_spans(events: Iterable[IntervalEvent]) -> tuple[Span, ...]:
    return tuple((event.start_frame, event.end_frame_exclusive) for event in events)


def _lasts_half_second(event: IntervalEvent) -> bool:
    return event.end_s - event.start_s >= MIN_FREEZE_DURATION_S - TIMESTAMP_TOLERANCE_S


def _find_freezes(
    video: MeasuredVideo, config: DetectionConfig, limits: LowChangeLimits
) -> tuple[IntervalEvent, ...]:
    return find_freezes(video.features, video.pts_s, video.duration_s, config, limits)


def _main_freeze_spans(video: MeasuredVideo, config: DetectionConfig) -> tuple[Span, ...]:
    return _to_freeze_spans(_find_freezes(video, config, LowChangeLimits.from_config(config)))


def _low_change_limits(
    pipeline: Pipeline, limit: float, config: DetectionConfig
) -> LowChangeLimits:
    if pipeline == Pipeline.FREEZE_DIFF:
        return LowChangeLimits(max_diff=limit, residue_max_diff=config.freeze_residue_max_diff)
    return LowChangeLimits(min_ssim=limit, residue_min_ssim=config.freeze_residue_min_ssim)


def _find_baseline_freezes(
    video: MeasuredVideo, pipeline: Pipeline, limit: float, config: DetectionConfig
) -> tuple[IntervalEvent, ...]:
    return _find_freezes(video, config, _low_change_limits(pipeline, limit, config))


def _to_deletion_spans(frames: Iterable[int]) -> tuple[Span, ...]:
    return tuple((frame, frame) for frame in frames)


def _main_rule_spans(result: DetectionResult, method: Method) -> tuple[Span, ...]:
    return _to_deletion_spans(event.frame for event in result.methods[method].deletion_events)


def _baseline_values(video: MeasuredVideo, pipeline: Pipeline) -> Sequence[float]:
    if pipeline == Pipeline.DIFF:
        return video.diff
    if pipeline == Pipeline.SSIM:
        return [1 - value for value in video.ssim]
    return video.motions[Method(pipeline)]


def _baseline_spans(
    video: MeasuredVideo,
    pipeline: Pipeline,
    min_delta: float,
    freeze_frames: set[int],
    config: DetectionConfig,
) -> tuple[Span, ...]:
    values = _baseline_values(video, pipeline)
    return _to_deletion_spans(find_spike_frames(values, min_delta, freeze_frames, config))


def _all_baseline_spans(
    video: MeasuredVideo, settings: Settings, freeze_frames: set[int]
) -> dict[Pipeline, tuple[Span, ...]]:
    return {
        pipeline: _baseline_spans(video, pipeline, min_delta, freeze_frames, settings.detection)
        for pipeline, min_delta in settings.baseline_min_deltas.items()
    }


def _unsuppressed_main_rule_spans(
    video: MeasuredVideo, config: DetectionConfig
) -> dict[Pipeline, tuple[Span, ...]]:
    baselines = build_deletion_baselines(video.features, config)
    return {
        pipeline: _to_deletion_spans(
            find_deletion_frames(baselines.ssim_loss, baselines.motions[method], set(), config)
        )
        for pipeline, method in MAIN_RULES.items()
    }


def detect(video: MeasuredVideo, settings: Settings) -> Detection:
    config = settings.detection
    result = detect_events(video.features, video.pts_s, video.duration_s, config)
    freezes = {
        **{
            pipeline: _find_baseline_freezes(video, pipeline, limit, config)
            for pipeline, limit in settings.freeze_baseline_limits.items()
        },
        Pipeline.FREEZE: result.freeze_events,
    }
    freeze_frames = frames_within(_to_freeze_spans(result.freeze_events))
    main_rules = {
        pipeline: _main_rule_spans(result, method) for pipeline, method in MAIN_RULES.items()
    }
    return Detection(
        status=result.status,
        undetermined_count=len(result.undetermined_intervals),
        spans={
            Condition.MAIN: {
                **_all_baseline_spans(video, settings, freeze_frames),
                **main_rules,
                **{pipeline: _to_freeze_spans(events) for pipeline, events in freezes.items()},
            },
            Condition.UNSUPPRESSED_BOUNDARIES: {
                **_all_baseline_spans(video, settings, set()),
                **_unsuppressed_main_rule_spans(video, config),
            },
            Condition.MIN_HALF_SECOND: {
                pipeline: _to_freeze_spans(filter(_lasts_half_second, events))
                for pipeline, events in freezes.items()
            },
        },
    )


def _scaled(value: float, scale: float) -> float:
    return round(value * scale, THRESHOLD_DECIMALS)


def _scaled_min_ssim(value: float, scale: float) -> float:
    return round(1 - (1 - value) * scale, THRESHOLD_DECIMALS)


def _summarize(
    videos: Sequence[LabeledVideo], pipeline: Pipeline, spans: Iterable[Sequence[Span]]
) -> Summary:
    kind = pipeline.event_kind
    return summarize(
        kind,
        [
            match_events(kind, found, video.events.get(kind, ()))
            for video, found in zip(videos, spans, strict=True)
        ],
    )


class _Tuner:
    def __init__(
        self, videos: Sequence[LabeledVideo], initial: Settings, on_trial: OnTrial
    ) -> None:
        self.videos = videos
        self.initial = initial
        self.on_trial = on_trial
        self.trials: list[_Trial] = []
        self.edge_thresholds: list[EdgeThreshold] = []

    def run(self) -> TuningResult:
        config = self._tune_freeze(self.initial.detection)
        freeze_frames = {
            id(video.measured): frames_within(_main_freeze_spans(video.measured, config))
            for video in self.videos
        }
        config = self._tune_main_rules(config, freeze_frames)
        freeze_baselines = self._tune_freeze_baselines(config)
        baselines = self._tune_baselines(config, freeze_frames)
        config = replace(config, diff_min_delta=baselines[Pipeline.DIFF])
        return TuningResult(
            Settings(config, baselines, freeze_baselines),
            [trial.to_document() for trial in self.trials],
            tuple(self.edge_thresholds),
        )

    @property
    def trial_count(self) -> int:
        freeze_scales, delta_scales = len(FREEZE_SCALES), len(DELTA_SCALES)
        return (
            freeze_scales**2
            + delta_scales**2 * len(MAIN_RULES)
            + freeze_scales * len(self.initial.freeze_baseline_limits)
            + delta_scales * len(self.initial.baseline_min_deltas)
        )

    def _try(
        self,
        pipeline: Pipeline,
        scales: tuple[float, ...],
        thresholds: Mapping[str, float],
        find_spans: Callable[[MeasuredVideo], Sequence[Span]],
    ) -> _Trial:
        spans = [find_spans(video.measured) for video in self.videos]
        trial = _Trial(pipeline, scales, thresholds, _summarize(self.videos, pipeline, spans))
        self.trials.append(trial)
        self.on_trial(len(self.trials), self.trial_count)
        return trial

    def _choose(self, trials: Sequence[_Trial]) -> Mapping[str, float]:
        best = max(trials, key=lambda trial: trial.rank)
        self.edge_thresholds += best.edge_thresholds
        return best.thresholds

    def _tune_freeze(self, config: DetectionConfig) -> DetectionConfig:
        trials = []
        for scales in product(FREEZE_SCALES, repeat=2):
            thresholds = {
                "freeze_max_diff": _scaled(config.freeze_max_diff, scales[0]),
                "freeze_min_ssim": _scaled_min_ssim(config.freeze_min_ssim, scales[1]),
            }
            candidate = replace(config, **thresholds)
            trials.append(
                self._try(
                    Pipeline.FREEZE,
                    scales,
                    thresholds,
                    lambda video, candidate=candidate: _main_freeze_spans(video, candidate),
                )
            )
        return replace(config, **self._choose(trials))

    def _tune_freeze_baselines(self, config: DetectionConfig) -> dict[Pipeline, float]:
        scale_limits = {
            Pipeline.FREEZE_DIFF: _scaled,
            Pipeline.FREEZE_SSIM: _scaled_min_ssim,
        }
        chosen = {}
        for pipeline, initial_limit in self.initial.freeze_baseline_limits.items():
            trials = []
            for scale in FREEZE_SCALES:
                limit = scale_limits[pipeline](initial_limit, scale)
                trials.append(
                    self._try(
                        pipeline,
                        (scale,),
                        {"limit": limit},
                        lambda video, pipeline=pipeline, limit=limit: _to_freeze_spans(
                            _find_baseline_freezes(video, pipeline, limit, config)
                        ),
                    )
                )
            chosen[pipeline] = self._choose(trials)["limit"]
        return chosen

    def _build_baselines(
        self, pipeline: Pipeline, min_delta: float, config: DetectionConfig
    ) -> Baselines:
        return {
            id(video.measured): build_baseline(
                np.array(_baseline_values(video.measured, pipeline), dtype=float), min_delta, config
            )
            for video in self.videos
        }

    def _tune_main_rules(
        self, config: DetectionConfig, freeze_frames: FramesByVideo
    ) -> DetectionConfig:
        motions = {
            (method, scale): self._build_baselines(
                Pipeline(method), _scaled(getattr(config, name), scale), config
            )
            for method, name in FLOW_DELTA_FIELDS.items()
            for scale in DELTA_SCALES
        }
        best_pairs = [
            self._best_flows_for(config, scale, motions, freeze_frames) for scale in DELTA_SCALES
        ]
        best_pair = max(
            best_pairs, key=lambda pair: tuple(map(sum, zip(*(t.rank for t in pair), strict=True)))
        )
        for trial in best_pair:
            config = replace(config, **self._choose([trial]))
        return config

    def _best_flows_for(
        self,
        config: DetectionConfig,
        ssim_scale: float,
        motions: Mapping[tuple[Method, float], Baselines],
        freeze_frames: FramesByVideo,
    ) -> list[_Trial]:
        ssim_delta = _scaled(config.ssim_loss_min_delta, ssim_scale)
        ssim_losses = self._build_baselines(Pipeline.SSIM, ssim_delta, config)
        trials: dict[Pipeline, list[_Trial]] = {pipeline: [] for pipeline in MAIN_RULES}
        for flow_scale in DELTA_SCALES:
            for pipeline, method in MAIN_RULES.items():
                name = FLOW_DELTA_FIELDS[method]
                flow_delta = _scaled(getattr(config, name), flow_scale)
                trials[pipeline].append(
                    self._try(
                        pipeline,
                        (ssim_scale, flow_scale),
                        {"ssim_loss_min_delta": ssim_delta, name: flow_delta},
                        lambda video, motion=motions[method, flow_scale]: _to_deletion_spans(
                            find_deletion_frames(
                                ssim_losses[id(video)],
                                motion[id(video)],
                                freeze_frames[id(video)],
                                config,
                            )
                        ),
                    )
                )
        return [max(options, key=lambda trial: trial.rank) for options in trials.values()]

    def _tune_baselines(
        self, config: DetectionConfig, freeze_frames: FramesByVideo
    ) -> dict[Pipeline, float]:
        chosen = {}
        for pipeline, initial_delta in self.initial.baseline_min_deltas.items():
            trials = []
            for scale in DELTA_SCALES:
                delta = _scaled(initial_delta, scale)
                trials.append(
                    self._try(
                        pipeline,
                        (scale,),
                        {"min_delta": delta},
                        lambda video, pipeline=pipeline, delta=delta: _baseline_spans(
                            video, pipeline, delta, freeze_frames[id(video)], config
                        ),
                    )
                )
            chosen[pipeline] = self._choose(trials)["min_delta"]
        return chosen


def tune(
    videos: Sequence[LabeledVideo],
    settings: Settings,
    on_trial: OnTrial = lambda completed, total: None,
) -> TuningResult:
    return _Tuner(videos, reset_thresholds(settings), on_trial).run()
