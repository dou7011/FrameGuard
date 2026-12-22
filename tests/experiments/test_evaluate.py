from pathlib import Path

import experiments.evaluate as evaluate_module
from experiments.evaluate import (
    PIPELINE_NAMES,
    EvaluationFailure,
    MatchPair,
    calculate_location_metrics,
    calculate_metrics,
    candidate_configs,
    match_events,
    select_pipeline,
    summarize_failures,
)


def test_pipeline_candidates_cover_baselines_and_main_rules() -> None:
    assert PIPELINE_NAMES == (
        "diff",
        "ssim",
        "farneback",
        "raft_small",
        "main_a",
        "main_b",
    )

    candidates = candidate_configs()
    assert tuple(candidates) == PIPELINE_NAMES
    assert candidates["main_a"] is not candidates["main_b"]


def test_select_pipeline_uses_tune_only_and_picks_highest_f1() -> None:
    report = {
        "videos": [
            {
                "pipelines": {
                    "diff": {"events": {"deletion": {"f1": 0.2}, "freeze": {"f1": 0.1}}},
                    "main_a": {"events": {"deletion": {"f1": 0.8}, "freeze": {"f1": 0.6}}},
                }
            }
        ]
    }

    assert select_pipeline(report) == "main_a"


def test_location_metrics_report_mae_and_iou() -> None:
    pairs = (
        MatchPair(kind="deletion", predicted=10, actual=13, matched=True),
        MatchPair(kind="freeze", predicted=(100, 115), actual=(108, 123), matched=True),
    )

    assert calculate_location_metrics(pairs) == {
        "deletion_mae_frames": 3.0,
        "freeze_mean_iou": 7 / 23,
        "freeze_mean_start_error": 8.0,
        "freeze_mean_end_error": 8.0,
    }


def test_match_deletion_events_uses_one_to_one_three_frame_window() -> None:
    pairs = match_events(
        [{"kind": "deletion", "frame": 10}, {"kind": "deletion", "frame": 20}],
        [{"kind": "deletion", "frame": 11}, {"kind": "deletion", "frame": 30}],
        3,
    )

    assert pairs == (MatchPair(kind="deletion", predicted=10, actual=11, matched=True),)


def test_match_freeze_events_requires_half_overlap() -> None:
    pairs = match_events(
        [{"kind": "freeze", "start_frame": 100, "end_frame_exclusive": 115}],
        [{"kind": "freeze", "start_frame": 108, "end_frame_exclusive": 123}],
        3,
    )

    assert pairs == (
        MatchPair(
            kind="freeze",
            predicted=(100, 115),
            actual=(108, 123),
            matched=True,
        ),
    )


def test_calculate_metrics_returns_na_when_denominator_is_zero() -> None:
    metrics = calculate_metrics(tp=0, fp=0, fn=0)

    assert metrics == {"tp": 0, "fp": 0, "fn": 0, "precision": "N/A", "recall": "N/A", "f1": "N/A"}


def test_calculate_metrics_is_deterministic_for_standard_counts() -> None:
    assert calculate_metrics(tp=4, fp=2, fn=1) == {
        "tp": 4,
        "fp": 2,
        "fn": 1,
        "precision": 2 / 3,
        "recall": 4 / 5,
        "f1": 8 / 11,
    }


def test_failed_video_is_listed_and_excluded_from_processing_average() -> None:
    failures = (
        EvaluationFailure(video="broken.mp4", error="ANALYSIS_FAILED"),
        EvaluationFailure(video="missing.mp4", error="MODEL_NOT_READY"),
    )

    rows = summarize_failures(failures)

    assert rows == (
        {"video": "broken.mp4", "error": "ANALYSIS_FAILED"},
        {"video": "missing.mp4", "error": "MODEL_NOT_READY"},
    )


def test_dataset_video_path_preserves_p04_relative_folder(
    tmp_path: Path,
    monkeypatch,
) -> None:
    (tmp_path / "annotations.json").write_text(
        '{"seed":42,"versions":[{"file":"videos/source.mp4","split":"test","events":[]}]}',
        encoding="utf-8",
    )
    received: list[Path] = []

    def fake_evaluate(video_path: Path, actual_events, pipeline_names):
        received.append(video_path)
        return {"video": "source.mp4", "failures": (), "elapsed_s": 0.0}

    monkeypatch.setattr(evaluate_module, "evaluate_video", fake_evaluate)

    evaluate_module.evaluate_dataset(tmp_path, "test", tmp_path / "output")

    assert received == [tmp_path / "videos/source.mp4"]


def test_undetermined_freeze_is_not_counted_as_correct(tmp_path: Path) -> None:
    predicted = [{"kind": "freeze", "start_frame": 100, "end_frame_exclusive": 115}]
    actual = [{"kind": "freeze", "start_frame": 100, "end_frame_exclusive": 115}]

    pairs = match_events(predicted, actual, 3, undetermined=predicted)

    assert pairs == (
        MatchPair(
            kind="freeze",
            predicted=(100, 115),
            actual=(100, 115),
            matched=False,
        ),
    )
