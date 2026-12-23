from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from statistics import fmean

from detectors.events import EventKind

MAX_DELETION_FRAME_ERROR = 3
MIN_FREEZE_IOU = 0.5
NOT_APPLICABLE = "N/A"

Span = tuple[int, int]
Summary = dict[str, int | float | str]


@dataclass(frozen=True)
class Match:
    predicted: Span
    actual: Span

    @property
    def start_error(self) -> int:
        return abs(self.predicted[0] - self.actual[0])

    @property
    def end_error(self) -> int:
        return abs(self.predicted[1] - self.actual[1])

    @property
    def iou(self) -> float:
        starts, ends = zip(self.predicted, self.actual, strict=True)
        intersection = max(0, min(ends) - max(starts))
        lengths = sum(ends) - sum(starts)
        return intersection / (lengths - intersection)


@dataclass(frozen=True)
class Outcome:
    matches: tuple[Match, ...] = ()
    false_positives: tuple[Span, ...] = ()
    misses: tuple[Span, ...] = ()


def _is_close_enough(kind: EventKind, match: Match) -> bool:
    if kind == EventKind.FREEZE:
        return match.iou >= MIN_FREEZE_IOU
    return match.start_error <= MAX_DELETION_FRAME_ERROR


def _distance(kind: EventKind, match: Match) -> float:
    return 1 - match.iou if kind == EventKind.FREEZE else match.start_error


def match_events(kind: EventKind, predicted: Sequence[Span], actual: Sequence[Span]) -> Outcome:
    candidates = [Match(guess, truth) for guess in predicted for truth in actual]
    ranked = sorted(
        (match for match in candidates if _is_close_enough(kind, match)),
        key=lambda match: (_distance(kind, match), match.actual, match.predicted),
    )
    unmatched_predicted, unmatched_actual = set(predicted), set(actual)
    matches = []
    for match in ranked:
        if match.predicted in unmatched_predicted and match.actual in unmatched_actual:
            matches.append(match)
            unmatched_predicted.remove(match.predicted)
            unmatched_actual.remove(match.actual)
    return Outcome(
        matches=tuple(sorted(matches, key=lambda match: match.actual)),
        false_positives=tuple(sorted(unmatched_predicted)),
        misses=tuple(sorted(unmatched_actual)),
    )


def _ratio(numerator: int, denominator: int) -> float | str:
    return numerator / denominator if denominator else NOT_APPLICABLE


def _mean(values: Sequence[float]) -> float | str:
    return fmean(values) if values else NOT_APPLICABLE


def summarize(kind: EventKind, outcomes: Iterable[Outcome]) -> Summary:
    collected = list(outcomes)
    matches = [match for outcome in collected for match in outcome.matches]
    tp = len(matches)
    fp = sum(len(outcome.false_positives) for outcome in collected)
    fn = sum(len(outcome.misses) for outcome in collected)
    summary: Summary = {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": _ratio(tp, tp + fp),
        "recall": _ratio(tp, tp + fn),
        "f1": _ratio(2 * tp, 2 * tp + fp + fn),
        "matched_pairs": tp,
    }
    if kind == EventKind.DELETION:
        return summary | {"mean_frame_error": _mean([match.start_error for match in matches])}
    return summary | {
        "mean_start_error": _mean([match.start_error for match in matches]),
        "mean_end_error": _mean([match.end_error for match in matches]),
        "mean_iou": _mean([match.iou for match in matches]),
    }
