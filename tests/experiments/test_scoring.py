from itertools import permutations

import pytest

from detectors.events import EventKind
from experiments.scoring import Match, Outcome, match_events, summarize


def at(*frames: int) -> list[tuple[int, int]]:
    return [(frame, frame) for frame in frames]


@pytest.mark.parametrize(("offset", "is_matched"), [(-4, False), (-3, True), (3, True), (4, False)])
def test_deletion_matches_only_within_three_frames(offset: int, is_matched: bool) -> None:
    outcome = match_events(EventKind.DELETION, at(50 + offset), at(50))

    assert bool(outcome.matches) == is_matched
    assert len(outcome.false_positives) == len(outcome.misses) == (0 if is_matched else 1)


@pytest.mark.parametrize(
    ("predicted", "is_matched"), [((100, 115), True), ((100, 150), True), ((108, 123), False)]
)
def test_freeze_matches_only_when_iou_reaches_half(
    predicted: tuple[int, int], is_matched: bool
) -> None:
    actual = (100, 125) if predicted == (100, 150) else (100, 115)

    outcome = match_events(EventKind.FREEZE, [predicted], [actual])

    assert bool(outcome.matches) == is_matched


def test_matching_does_not_depend_on_prediction_order() -> None:
    outcomes = {
        match_events(EventKind.DELETION, order, at(12, 20))
        for order in permutations(at(11, 14, 21))
    }

    assert outcomes == {
        Outcome(
            matches=(Match((11, 11), (12, 12)), Match((21, 21), (20, 20))),
            false_positives=((14, 14),),
        )
    }


def test_repeated_prediction_counts_once_and_the_rest_are_false_positives() -> None:
    outcome = match_events(EventKind.DELETION, at(49, 50, 51), at(50))

    assert outcome.matches == (Match((50, 50), (50, 50)),)
    assert outcome.false_positives == ((49, 49), (51, 51))


def test_annotated_event_without_prediction_is_a_miss() -> None:
    assert match_events(EventKind.FREEZE, [], [(10, 25)]).misses == ((10, 25),)


def test_metrics_are_pooled_over_videos() -> None:
    outcomes = [
        match_events(EventKind.DELETION, at(51), at(50)),
        match_events(EventKind.DELETION, at(53, 80), at(50)),
        match_events(EventKind.DELETION, [], at(50)),
    ]

    assert summarize(EventKind.DELETION, outcomes) == {
        "tp": 2,
        "fp": 1,
        "fn": 1,
        "precision": 2 / 3,
        "recall": 2 / 3,
        "f1": 2 / 3,
        "matched_pairs": 2,
        "mean_frame_error": 2.0,
    }


def test_freeze_summary_reports_boundary_errors_and_iou() -> None:
    summary = summarize(
        EventKind.FREEZE, [match_events(EventKind.FREEZE, [(101, 118)], [(100, 120)])]
    )

    assert summary["mean_start_error"] == 1
    assert summary["mean_end_error"] == 2
    assert summary["mean_iou"] == 17 / 20


@pytest.mark.parametrize("kind", [EventKind.DELETION, EventKind.FREEZE])
def test_metrics_without_events_or_predictions_are_not_applicable(kind: EventKind) -> None:
    summary = summarize(kind, [Outcome()])

    assert (summary["tp"], summary["fp"], summary["fn"]) == (0, 0, 0)
    assert summary["precision"] == summary["recall"] == summary["f1"] == "N/A"


def test_only_false_positives_give_zero_precision_and_undefined_recall() -> None:
    summary = summarize(EventKind.DELETION, [match_events(EventKind.DELETION, at(50), [])])

    assert (summary["precision"], summary["recall"], summary["f1"]) == (0.0, "N/A", 0.0)
