import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from itertools import groupby

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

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
    VALID_PAIRS_BEFORE = "valid_pairs_before"
    ACTIVE_PAIRS_BEFORE = "active_pairs_before"
    VALID_PAIRS_AFTER = "valid_pairs_after"
    ACTIVE_PAIRS_AFTER = "active_pairs_after"


@dataclass(frozen=True)
class _ActivityFeatures:
    valid: Feature
    active: Feature


ACTIVITY_BEFORE = _ActivityFeatures(Feature.VALID_PAIRS_BEFORE, Feature.ACTIVE_PAIRS_BEFORE)
ACTIVITY_AFTER = _ActivityFeatures(Feature.VALID_PAIRS_AFTER, Feature.ACTIVE_PAIRS_AFTER)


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
BOUNDARY_REASON = "位於疑似凍結的起點、恢復點或兩者之間，只註記為凍結邊界，不列為刪幀。"
FREEZE_REASON = "連續 {count} 幀高度相似，且前後可見活動。"
FREEZE_AFTER_ACTIVITY_REASON = "連續 {count} 幀高度相似，僅之前可見活動，之後的證據不足。"
FREEZE_BEFORE_ACTIVITY_REASON = "連續 {count} 幀高度相似，僅之後可見活動，之前的證據不足。"
NO_ACTIVITY_REASON = "連續 {count} 幀高度相似，但前後活動都不足，無法區分自然靜止與凍結。"
RESIDUE_NOTE = "起訖處含 {count} 幀壓縮殘差。"
GAP_NOTE = "中間含 {count} 幀壓縮殘差。"
NO_BASELINE_REASON = "SSIM 或位移的有效鄰近接點不足，無法建立局部門檻。"


@dataclass(frozen=True)
class Baseline:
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
class DeletionBaselines:
    diff: Baseline
    ssim_loss: Baseline
    motions: Mapping[Method, Baseline]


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


def _to_thresholds(baseline: Baseline) -> Thresholds:
    return tuple(_finite_or_none(value) for value in baseline.thresholds)


def _median_of_finite(rows: np.ndarray) -> np.ndarray:
    ordered = np.sort(rows, axis=1)
    counts = np.isfinite(rows).sum(axis=1)
    lower = np.take_along_axis(ordered, np.maximum(counts - 1, 0)[:, None] // 2, axis=1)
    upper = np.take_along_axis(ordered, counts[:, None] // 2, axis=1)
    return (lower + upper)[:, 0] / 2


def build_baseline(values: np.ndarray, min_delta: float, config: DetectionConfig) -> Baseline:
    radius = config.neighbor_radius
    finite = np.where(np.isfinite(values), values, np.nan)
    windows = sliding_window_view(np.pad(finite, radius, constant_values=np.nan), 2 * radius + 1)
    neighbors = np.delete(windows, radius, axis=1)
    medians = _median_of_finite(neighbors)
    deviations = _median_of_finite(np.abs(neighbors - medians[:, None]))
    margins = np.maximum(config.mad_multiplier * deviations, min_delta)
    is_too_sparse = np.isfinite(neighbors).sum(axis=1) < config.min_valid_neighbors
    medians[is_too_sparse] = margins[is_too_sparse] = np.nan
    return Baseline(values, medians, margins)


def build_deletion_baselines(features: FeatureSeries, config: DetectionConfig) -> DeletionBaselines:
    motion_min_deltas = {
        Method.FARNEBACK: config.farneback_min_delta,
        Method.RAFT_SMALL: config.raft_small_min_delta,
    }
    ssim_loss = 1 - np.array(features.ssim, dtype=float)
    return DeletionBaselines(
        diff=build_baseline(np.array(features.diff, dtype=float), config.diff_min_delta, config),
        ssim_loss=build_baseline(ssim_loss, config.ssim_loss_min_delta, config),
        motions={
            method: build_baseline(np.array(motion, dtype=float), motion_min_deltas[method], config)
            for method, motion in features.motions.items()
        },
    )


def _runs(flags: np.ndarray) -> list[range]:
    runs = []
    for is_set, group in groupby(range(len(flags)), key=lambda pair: bool(flags[pair])):
        if is_set:
            pairs = list(group)
            runs.append(range(pairs[0], pairs[-1] + 1))
    return runs


@dataclass(frozen=True)
class _Activity:
    valid_pairs: int
    active_pairs: int
    config: DetectionConfig

    @property
    def has_enough_valid_pairs(self) -> bool:
        return self.valid_pairs >= self.config.activity_min_valid_pairs

    @property
    def has_enough_active_pairs(self) -> bool:
        return self.active_pairs >= self.config.activity_min_active_pairs

    @property
    def is_sufficient(self) -> bool:
        return self.has_enough_valid_pairs and self.has_enough_active_pairs

    def evidence(self, features: _ActivityFeatures) -> tuple[Evidence, Evidence]:
        return (
            Evidence(
                features.valid,
                self.valid_pairs,
                self.config.activity_min_valid_pairs,
                Operator.AT_LEAST,
                hit=self.has_enough_valid_pairs,
            ),
            Evidence(
                features.active,
                self.active_pairs,
                self.config.activity_min_active_pairs,
                Operator.AT_LEAST,
                hit=self.has_enough_active_pairs,
            ),
        )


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

    def measure_activity(self, window: slice) -> _Activity:
        return _Activity(
            valid_pairs=int(np.isfinite(self.diff[window] + self.ssim[window]).sum()),
            active_pairs=int(self.is_active[window].sum()),
            config=self.config,
        )

    def has_activity_anywhere(self) -> bool:
        size = self.config.activity_window_pairs
        starts = range(max(1, len(self.diff) - size + 1))
        return any(
            self.measure_activity(slice(start, start + size)).is_sufficient for start in starts
        )

    def find_still_runs(self) -> list[range]:
        merged: list[range] = []
        for run in _runs(self.is_low):
            if len(run) < self.config.freeze_min_low_change_pairs:
                continue
            if merged and self._is_residue_gap(range(merged[-1].stop, run.start)):
                merged[-1] = range(merged[-1].start, run.stop)
            else:
                merged.append(run)
        return merged

    def _is_residue_gap(self, gap: range) -> bool:
        return len(gap) <= self.config.freeze_max_gap_pairs and bool(
            self.is_within_residue[gap.start : gap.stop].all()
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
    frame_count: int,
    residue_count: int,
    gap_count: int,
    has_activity_before: bool,
    has_activity_after: bool,
) -> str:
    if has_activity_before and has_activity_after:
        reason = FREEZE_REASON
    elif has_activity_before:
        reason = FREEZE_AFTER_ACTIVITY_REASON
    elif has_activity_after:
        reason = FREEZE_BEFORE_ACTIVITY_REASON
    else:
        reason = NO_ACTIVITY_REASON
    residue_note = RESIDUE_NOTE.format(count=residue_count) if residue_count else ""
    gap_note = GAP_NOTE.format(count=gap_count) if gap_count else ""
    return reason.format(count=frame_count) + residue_note + gap_note


def _still_evidence(
    changes: _ChangeMap, still_run: range, frame_count: int
) -> tuple[Evidence, ...]:
    limits = changes.limits
    run = slice(still_run.start, still_run.stop)
    is_low = changes.is_low[run]
    max_diff = float(changes.diff[run][is_low].max())
    min_ssim = float(changes.ssim[run][is_low].min())
    min_frames = changes.config.freeze_min_low_change_pairs + 1
    return (
        Evidence(Feature.SIMILAR_FRAME_COUNT, frame_count, min_frames, Operator.AT_LEAST, hit=True),
        Evidence(Feature.MAX_DIFF, max_diff, limits.max_diff, Operator.AT_MOST, hit=True),
        Evidence(Feature.MIN_SSIM, min_ssim, limits.min_ssim, Operator.AT_LEAST, hit=True),
    )


def _find_still_intervals(changes: _ChangeMap, timeline: _Timeline) -> list[IntervalEvent]:
    config = changes.config
    intervals = []
    for still_run in changes.find_still_runs():
        pairs = changes.include_residue(still_run)
        entry_pair, exit_pair = pairs.start - 1, pairs.stop
        frame_count = len(pairs) + 1
        window_start = max(0, entry_pair - config.activity_window_pairs)
        window_stop = exit_pair + 1 + config.activity_window_pairs
        before = changes.measure_activity(slice(window_start, max(0, entry_pair)))
        after = changes.measure_activity(slice(exit_pair + 1, window_stop))
        evidence = (
            *_still_evidence(changes, still_run, frame_count),
            *before.evidence(ACTIVITY_BEFORE),
            *after.evidence(ACTIVITY_AFTER),
        )
        residue_count = len(pairs) - len(still_run)
        gap_count = int((~changes.is_low[still_run.start : still_run.stop]).sum())
        intervals.append(
            timeline.interval(
                EventKind.FREEZE
                if before.is_sufficient or after.is_sufficient
                else EventKind.UNDETERMINED,
                pairs,
                evidence,
                _still_reason(
                    frame_count,
                    residue_count,
                    gap_count,
                    before.is_sufficient,
                    after.is_sufficient,
                ),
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


def frames_within(spans: Iterable[tuple[int, int]]) -> set[int]:
    return {frame for start, end in spans for frame in range(start, end + 1)}


def _split_deletion_pairs(
    ssim_loss: Baseline, motion: Baseline, freeze_frames: set[int], config: DetectionConfig
) -> tuple[list[int], list[int]]:
    candidates = np.flatnonzero(ssim_loss.is_spike & motion.is_spike).tolist()
    boundaries = [pair for pair in candidates if pair + 1 in freeze_frames]
    others = [pair for pair in candidates if pair + 1 not in freeze_frames]
    scores = np.minimum(ssim_loss.scores, motion.scores)
    return _strongest_per_group(others, scores, config.merge_distance_frames), boundaries


def find_deletion_frames(
    ssim_loss: Baseline, motion: Baseline, freeze_frames: set[int], config: DetectionConfig
) -> tuple[int, ...]:
    strongest, _ = _split_deletion_pairs(ssim_loss, motion, freeze_frames, config)
    return tuple(pair + 1 for pair in strongest)


def _detect_deletions(
    diff: Baseline,
    ssim_loss: Baseline,
    motion: Baseline,
    freeze_frames: set[int],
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

    strongest, boundaries = _split_deletion_pairs(ssim_loss, motion, freeze_frames, config)
    return MethodDetection(
        motion_thresholds=_to_thresholds(motion),
        deletion_events=tuple(to_event(pair, DELETION_REASON) for pair in strongest),
        boundary_candidates=tuple(to_event(pair, BOUNDARY_REASON) for pair in boundaries),
    )


def find_spike_frames(
    values: Sequence[float],
    min_delta: float,
    freeze_frames: set[int],
    config: DetectionConfig,
) -> tuple[int, ...]:
    baseline = build_baseline(np.array(values, dtype=float), min_delta, config)
    spikes = [
        pair for pair in np.flatnonzero(baseline.is_spike).tolist() if pair + 1 not in freeze_frames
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
    baselines = build_deletion_baselines(features, config)

    changes = _ChangeMap(diff, ssim, config, LowChangeLimits.from_config(config))
    still_intervals = _find_still_intervals(changes, timeline)
    freezes = [item for item in still_intervals if item.kind == EventKind.FREEZE]
    undetermined = [item for item in still_intervals if item.kind == EventKind.UNDETERMINED]
    has_no_baseline = np.logical_or.reduce(
        [
            np.isnan(baseline.thresholds)
            for baseline in (baselines.ssim_loss, *baselines.motions.values())
        ]
    )
    undetermined += [
        timeline.interval(EventKind.UNDETERMINED, pairs, (), NO_BASELINE_REASON)
        for pairs in _runs(has_no_baseline)
    ]

    freeze_frames = frames_within((item.start_frame, item.end_frame_exclusive) for item in freezes)
    methods = {
        method: _detect_deletions(
            baselines.diff, baselines.ssim_loss, motion, freeze_frames, timeline, config
        )
        for method, motion in baselines.motions.items()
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
        diff_thresholds=_to_thresholds(baselines.diff),
        ssim_loss_thresholds=_to_thresholds(baselines.ssim_loss),
        freeze_events=tuple(freezes),
        undetermined_intervals=tuple(sorted(undetermined, key=lambda item: item.start_frame)),
        methods=methods,
    )
