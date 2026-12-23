import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from itertools import groupby

import numpy as np

from config import DetectionConfig


class Method(StrEnum):
    FARNEBACK = "farneback"
    RAFT_SMALL = "raft_small"


class Status(StrEnum):
    SUSPECTED = "suspected"
    NONE_DETECTED = "none_detected"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class EventKind(StrEnum):
    DELETION = "deletion"
    FREEZE = "freeze"
    UNDETERMINED = "undetermined"


class Feature(StrEnum):
    DIFF = "diff"
    SSIM_LOSS = "ssim_loss"
    MOTION = "motion"
    SIMILAR_FRAME_COUNT = "similar_frame_count"
    MAX_DIFF = "max_diff"
    MIN_SSIM = "min_ssim"
    ACTIVE_PAIRS_BEFORE = "active_pairs_before"
    ACTIVE_PAIRS_AFTER = "active_pairs_after"


class Operator(StrEnum):
    GREATER = ">"
    AT_LEAST = ">="
    AT_MOST = "<="


@dataclass(frozen=True)
class FeatureSeries:
    diff: Sequence[float]
    ssim: Sequence[float]
    motions: Mapping[Method, Sequence[float]]


@dataclass(frozen=True)
class LowChangeLimits:
    max_diff: float = math.inf
    min_ssim: float = -math.inf
    residue_max_diff: float = math.inf
    residue_min_ssim: float = -math.inf

    @classmethod
    def from_config(cls, config: DetectionConfig) -> "LowChangeLimits":
        return cls(
            max_diff=config.freeze_max_diff,
            min_ssim=config.freeze_min_ssim,
            residue_max_diff=config.freeze_residue_max_diff,
            residue_min_ssim=config.freeze_residue_min_ssim,
        )


@dataclass(frozen=True)
class Evidence:
    feature: Feature
    value: float
    threshold: float | None
    operator: Operator
    hit: bool


@dataclass(frozen=True)
class DeletionEvent:
    kind: EventKind
    frame: int
    start_s: float
    end_s: float
    evidence: tuple[Evidence, ...]
    reason: str


@dataclass(frozen=True)
class IntervalEvent:
    kind: EventKind
    start_frame: int
    end_frame_exclusive: int
    start_s: float
    end_s: float
    evidence: tuple[Evidence, ...]
    reason: str


Thresholds = tuple[float | None, ...]


@dataclass(frozen=True)
class MethodDetection:
    motion_thresholds: Thresholds
    deletion_events: tuple[DeletionEvent, ...]
    boundary_candidates: tuple[DeletionEvent, ...]


@dataclass(frozen=True)
class DetectionResult:
    status: Status
    diff_thresholds: Thresholds
    ssim_loss_thresholds: Thresholds
    freeze_events: tuple[IntervalEvent, ...]
    undetermined_intervals: tuple[IntervalEvent, ...]
    methods: Mapping[Method, MethodDetection]


DELETION_REASON = "位移與結構變化同時超過局部門檻。"
BOUNDARY_REASON = "與疑似凍結的起點或恢復點重合，只註記為凍結邊界，不列為刪幀。"
FREEZE_REASON = "連續 {count} 幀高度相似，且前後可見活動。"
FREEZE_AFTER_ACTIVITY_REASON = "連續 {count} 幀高度相似，僅之前可見活動，之後的證據不足。"
FREEZE_BEFORE_ACTIVITY_REASON = "連續 {count} 幀高度相似，僅之後可見活動，之前的證據不足。"
NO_ACTIVITY_REASON = "連續 {count} 幀高度相似，但前後活動都不足，無法區分自然靜止與凍結。"
RESIDUE_NOTE = "起訖處含 {count} 幀壓縮殘差。"
NO_BASELINE_REASON = "SSIM 或位移的有效鄰近接點不足，無法建立局部門檻。"


@dataclass(frozen=True)
class _Baseline:
    values: np.ndarray
    medians: np.ndarray
    margins: np.ndarray

    @property
    def thresholds(self) -> np.ndarray:
        return self.medians + self.margins

    @property
    def is_spike(self) -> np.ndarray:
        return self.values > self.thresholds

    @property
    def scores(self) -> np.ndarray:
        return (self.values - self.medians) / self.margins

    def evidence(self, feature: Feature, pair: int) -> Evidence:
        return Evidence(
            feature=feature,
            value=float(self.values[pair]),
            threshold=_finite_or_none(self.thresholds[pair]),
            operator=Operator.GREATER,
            hit=bool(self.is_spike[pair]),
        )


@dataclass(frozen=True)
class _Timeline:
    pts_s: Sequence[float]
    duration_s: float

    def start_of(self, frame: int) -> float:
        return self.pts_s[frame] if frame < len(self.pts_s) else self.duration_s

    def interval(
        self, kind: EventKind, pairs: range, evidence: tuple[Evidence, ...], reason: str
    ) -> IntervalEvent:
        start_frame, end_frame_exclusive = pairs.start, pairs.stop + 1
        return IntervalEvent(
            kind=kind,
            start_frame=start_frame,
            end_frame_exclusive=end_frame_exclusive,
            start_s=self.start_of(start_frame),
            end_s=self.start_of(end_frame_exclusive),
            evidence=evidence,
            reason=reason,
        )


def _finite_or_none(value: float) -> float | None:
    return float(value) if np.isfinite(value) else None


def _to_thresholds(baseline: _Baseline) -> Thresholds:
    return tuple(_finite_or_none(value) for value in baseline.thresholds)


def _build_baseline(values: np.ndarray, min_delta: float, config: DetectionConfig) -> _Baseline:
    medians = np.full(len(values), np.nan)
    margins = np.full(len(values), np.nan)
    for pair in range(len(values)):
        before = values[max(0, pair - config.neighbor_radius) : pair]
        after = values[pair + 1 : pair + 1 + config.neighbor_radius]
        neighbors = np.concatenate((before, after))
        neighbors = neighbors[np.isfinite(neighbors)]
        if len(neighbors) < config.min_valid_neighbors:
            continue
        medians[pair] = np.median(neighbors)
        deviation = np.median(np.abs(neighbors - medians[pair]))
        margins[pair] = max(config.mad_multiplier * deviation, min_delta)
    return _Baseline(values, medians, margins)


def _runs(flags: np.ndarray) -> list[range]:
    runs = []
    for is_set, group in groupby(range(len(flags)), key=lambda pair: bool(flags[pair])):
        if is_set:
            pairs = list(group)
            runs.append(range(pairs[0], pairs[-1] + 1))
    return runs


@dataclass(frozen=True)
class _ChangeMap:
    diff: np.ndarray
    ssim: np.ndarray
    config: DetectionConfig
    limits: LowChangeLimits

    @property
    def is_low(self) -> np.ndarray:
        return (self.diff <= self.limits.max_diff) & (self.ssim >= self.limits.min_ssim)

    @property
    def is_within_residue(self) -> np.ndarray:
        return (self.diff <= self.limits.residue_max_diff) & (
            self.ssim >= self.limits.residue_min_ssim
        )

    @property
    def is_active(self) -> np.ndarray:
        return (self.diff > self.config.freeze_max_diff) & (self.ssim < self.config.freeze_min_ssim)

    def count_active(self, window: slice) -> int:
        return int(self.is_active[window].sum())

    def has_activity(self, window: slice) -> bool:
        valid_count = np.isfinite(self.diff[window] + self.ssim[window]).sum()
        return bool(
            valid_count >= self.config.activity_min_valid_pairs
            and self.count_active(window) >= self.config.activity_min_active_pairs
        )

    def has_activity_anywhere(self) -> bool:
        size = self.config.activity_window_pairs
        starts = range(max(1, len(self.diff) - size + 1))
        return any(self.has_activity(slice(start, start + size)) for start in starts)

    def activity_evidence(self, feature: Feature, window: slice) -> Evidence:
        return Evidence(
            feature,
            self.count_active(window),
            self.config.activity_min_active_pairs,
            Operator.AT_LEAST,
            hit=self.has_activity(window),
        )

    def include_residue(self, low_pairs: range) -> range:
        before = range(low_pairs.start - 1, -1, -1)
        after = range(low_pairs.stop, len(self.diff))
        return range(
            low_pairs.start - self._count_residue(before),
            low_pairs.stop + self._count_residue(after),
        )

    def _count_residue(self, outward_pairs: range) -> int:
        reachable = outward_pairs[: self.config.freeze_residue_max_pairs + 1]
        for count, pair in enumerate(reachable):
            if not self.is_within_residue[pair]:
                return count
        return 0


def _still_reason(
    frame_count: int, residue_count: int, has_activity_before: bool, has_activity_after: bool
) -> str:
    if has_activity_before and has_activity_after:
        reason = FREEZE_REASON
    elif has_activity_before:
        reason = FREEZE_AFTER_ACTIVITY_REASON
    elif has_activity_after:
        reason = FREEZE_BEFORE_ACTIVITY_REASON
    else:
        reason = NO_ACTIVITY_REASON
    note = RESIDUE_NOTE.format(count=residue_count) if residue_count else ""
    return reason.format(count=frame_count) + note


def _still_evidence(
    changes: _ChangeMap, low_pairs: range, frame_count: int
) -> tuple[Evidence, ...]:
    limits = changes.limits
    low = slice(low_pairs.start, low_pairs.stop)
    max_diff, min_ssim = float(changes.diff[low].max()), float(changes.ssim[low].min())
    min_frames = changes.config.freeze_min_low_change_pairs + 1
    return (
        Evidence(Feature.SIMILAR_FRAME_COUNT, frame_count, min_frames, Operator.AT_LEAST, hit=True),
        Evidence(Feature.MAX_DIFF, max_diff, limits.max_diff, Operator.AT_MOST, hit=True),
        Evidence(Feature.MIN_SSIM, min_ssim, limits.min_ssim, Operator.AT_LEAST, hit=True),
    )


def _find_still_intervals(changes: _ChangeMap, timeline: _Timeline) -> list[IntervalEvent]:
    config = changes.config
    intervals = []
    for low_pairs in _runs(changes.is_low):
        if len(low_pairs) < config.freeze_min_low_change_pairs:
            continue
        pairs = changes.include_residue(low_pairs)
        entry_pair, exit_pair = pairs.start - 1, pairs.stop
        window_start = max(0, entry_pair - config.activity_window_pairs)
        window_stop = exit_pair + 1 + config.activity_window_pairs
        before = changes.activity_evidence(
            Feature.ACTIVE_PAIRS_BEFORE, slice(window_start, max(0, entry_pair))
        )
        after = changes.activity_evidence(
            Feature.ACTIVE_PAIRS_AFTER, slice(exit_pair + 1, window_stop)
        )
        frame_count = len(pairs) + 1
        residue_count = len(pairs) - len(low_pairs)
        intervals.append(
            timeline.interval(
                EventKind.FREEZE if before.hit or after.hit else EventKind.UNDETERMINED,
                pairs,
                (*_still_evidence(changes, low_pairs, frame_count), before, after),
                _still_reason(frame_count, residue_count, before.hit, after.hit),
            )
        )
    return intervals


def _strongest_per_group(
    pairs: Sequence[int], scores: np.ndarray, merge_distance: int
) -> list[int]:
    groups: list[list[int]] = []
    for pair in pairs:
        if groups and pair - groups[-1][-1] <= merge_distance:
            groups[-1].append(pair)
        else:
            groups.append([pair])
    return [max(group, key=lambda pair: scores[pair]) for group in groups]


def _detect_deletions(
    diff: _Baseline,
    ssim_loss: _Baseline,
    motion: _Baseline,
    boundary_frames: set[int],
    timeline: _Timeline,
    config: DetectionConfig,
) -> MethodDetection:
    def to_event(pair: int, reason: str) -> DeletionEvent:
        frame = pair + 1
        return DeletionEvent(
            kind=EventKind.DELETION,
            frame=frame,
            start_s=timeline.start_of(frame),
            end_s=timeline.start_of(frame),
            evidence=(
                diff.evidence(Feature.DIFF, pair),
                ssim_loss.evidence(Feature.SSIM_LOSS, pair),
                motion.evidence(Feature.MOTION, pair),
            ),
            reason=reason,
        )

    candidates = np.flatnonzero(ssim_loss.is_spike & motion.is_spike).tolist()
    boundaries = [pair for pair in candidates if pair + 1 in boundary_frames]
    others = [pair for pair in candidates if pair + 1 not in boundary_frames]
    scores = np.minimum(ssim_loss.scores, motion.scores)
    strongest = _strongest_per_group(others, scores, config.merge_distance_frames)
    return MethodDetection(
        motion_thresholds=_to_thresholds(motion),
        deletion_events=tuple(to_event(pair, DELETION_REASON) for pair in strongest),
        boundary_candidates=tuple(to_event(pair, BOUNDARY_REASON) for pair in boundaries),
    )


def find_spike_frames(
    values: Sequence[float],
    min_delta: float,
    boundary_frames: set[int],
    config: DetectionConfig,
) -> tuple[int, ...]:
    baseline = _build_baseline(np.array(values, dtype=float), min_delta, config)
    spikes = [
        pair
        for pair in np.flatnonzero(baseline.is_spike).tolist()
        if pair + 1 not in boundary_frames
    ]
    strongest = _strongest_per_group(spikes, baseline.scores, config.merge_distance_frames)
    return tuple(pair + 1 for pair in strongest)


def find_freezes(
    features: FeatureSeries,
    pts_s: Sequence[float],
    duration_s: float,
    config: DetectionConfig,
    limits: LowChangeLimits,
) -> tuple[IntervalEvent, ...]:
    diff = np.array(features.diff, dtype=float)
    ssim = np.array(features.ssim, dtype=float)
    changes = _ChangeMap(diff, ssim, config, limits)
    intervals = _find_still_intervals(changes, _Timeline(pts_s, duration_s))
    return tuple(item for item in intervals if item.kind == EventKind.FREEZE)


def detect_events(
    features: FeatureSeries, pts_s: Sequence[float], duration_s: float, config: DetectionConfig
) -> DetectionResult:
    timeline = _Timeline(pts_s, duration_s)
    diff = np.array(features.diff, dtype=float)
    ssim = np.array(features.ssim, dtype=float)
    diff_baseline = _build_baseline(diff, config.diff_min_delta, config)
    ssim_baseline = _build_baseline(1 - ssim, config.ssim_loss_min_delta, config)
    motion_min_deltas = {
        Method.FARNEBACK: config.farneback_min_delta,
        Method.RAFT_SMALL: config.raft_small_min_delta,
    }
    motion_baselines = {
        method: _build_baseline(np.array(motion, dtype=float), motion_min_deltas[method], config)
        for method, motion in features.motions.items()
    }

    changes = _ChangeMap(diff, ssim, config, LowChangeLimits.from_config(config))
    still_intervals = _find_still_intervals(changes, timeline)
    freezes = [item for item in still_intervals if item.kind == EventKind.FREEZE]
    undetermined = [item for item in still_intervals if item.kind == EventKind.UNDETERMINED]
    has_no_baseline = np.logical_or.reduce(
        [np.isnan(baseline.thresholds) for baseline in (ssim_baseline, *motion_baselines.values())]
    )
    undetermined += [
        timeline.interval(EventKind.UNDETERMINED, pairs, (), NO_BASELINE_REASON)
        for pairs in _runs(has_no_baseline)
    ]

    boundary_frames = {
        frame for item in freezes for frame in (item.start_frame, item.end_frame_exclusive)
    }
    methods = {
        method: _detect_deletions(
            diff_baseline, ssim_baseline, motion, boundary_frames, timeline, config
        )
        for method, motion in motion_baselines.items()
    }
    has_events = bool(freezes) or any(item.deletion_events for item in methods.values())
    if has_events:
        status = Status.SUSPECTED
    elif changes.has_activity_anywhere():
        status = Status.NONE_DETECTED
    else:
        status = Status.INSUFFICIENT_EVIDENCE
    return DetectionResult(
        status=status,
        diff_thresholds=_to_thresholds(diff_baseline),
        ssim_loss_thresholds=_to_thresholds(ssim_baseline),
        freeze_events=tuple(freezes),
        undetermined_intervals=tuple(sorted(undetermined, key=lambda item: item.start_frame)),
        methods=methods,
    )
