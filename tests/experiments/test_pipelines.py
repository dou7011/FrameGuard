from dataclasses import replace

import pytest

from config import DEFAULT_CONFIG
from detectors.events import DetectionResult, EventKind, Method, Status, detect_events
from experiments import pipelines
from experiments.measurement import MeasuredVideo
from experiments.pipelines import (
    DELTA_SCALES,
    FIXED_SETTINGS,
    FREEZE_PIPELINES,
    FREEZE_SCALES,
    Condition,
    EdgeThreshold,
    LabeledVideo,
    Pipeline,
    Settings,
    detect,
    reset_thresholds,
    tune,
)
from experiments.scoring import Span
from tests.experiments.scenes import DIFF, FARNEBACK, RAFT_SMALL, SSIM_LOSS, Scene

INITIAL_SETTINGS = reset_thresholds(FIXED_SETTINGS)
DELETION_PIPELINES = [
    pipeline for pipeline in Pipeline if pipeline.event_kind == EventKind.DELETION
]
FREEZE_BASELINES = {Pipeline.FREEZE_DIFF, Pipeline.FREEZE_SSIM}
SPIKE_FRAME = 60


def pipelines_with_events(scene: Scene) -> set[Pipeline]:
    spans = detect(scene.measured(), FIXED_SETTINGS).spans[Condition.MAIN]
    return {pipeline for pipeline, found in spans.items() if found}


def deletion_at(frame: int, scene: Scene) -> LabeledVideo:
    return LabeledVideo(scene.measured(), {EventKind.DELETION: [(frame, frame)]})


@pytest.mark.parametrize(
    ("features", "expected"),
    [
        ((DIFF,), {Pipeline.DIFF}),
        ((SSIM_LOSS,), {Pipeline.SSIM}),
        ((FARNEBACK,), {Pipeline.FARNEBACK}),
        ((RAFT_SMALL,), {Pipeline.RAFT_SMALL}),
        ((FARNEBACK, SSIM_LOSS), {Pipeline.FARNEBACK, Pipeline.SSIM, Pipeline.FARNEBACK_SSIM}),
        ((RAFT_SMALL, SSIM_LOSS), {Pipeline.RAFT_SMALL, Pipeline.SSIM, Pipeline.RAFT_SMALL_SSIM}),
    ],
)
def test_each_pipeline_uses_only_its_own_features(
    features: tuple[str, ...], expected: set[Pipeline]
) -> None:
    assert pipelines_with_events(Scene().jump(SPIKE_FRAME, *features)) == expected


def freeze_with_change(**levels: float) -> Scene:
    scene = Scene().freeze(50, 80)
    for frame in range(51, 80):
        scene.spike(frame, **levels)
    return scene


@pytest.mark.parametrize(
    ("changing", "expected"),
    [
        ({SSIM_LOSS: 0.05}, {Pipeline.FREEZE_DIFF}),
        ({DIFF: 3.0}, {Pipeline.FREEZE_SSIM}),
        ({}, {Pipeline.FREEZE_DIFF, Pipeline.FREEZE_SSIM, Pipeline.FREEZE}),
    ],
)
def test_each_freeze_pipeline_uses_only_its_own_low_change_condition(
    changing: dict[str, float], expected: set[Pipeline]
) -> None:
    spans = detect(freeze_with_change(**changing).measured(), FIXED_SETTINGS).spans[Condition.MAIN]

    found = {pipeline: spans[pipeline] for pipeline in FREEZE_PIPELINES}
    assert found == {pipeline: ((50, 80),) if pipeline in expected else () for pipeline in found}


def test_freeze_baselines_include_compression_residue_like_the_main_rule() -> None:
    scene = Scene().freeze(50, 80).spike(51, diff=0.5, ssim_loss=0.005)

    spans = detect(scene.measured(), FIXED_SETTINGS).spans[Condition.MAIN]

    assert {spans[pipeline] for pipeline in FREEZE_PIPELINES} == {((50, 80),)}


@pytest.mark.parametrize("constant", [DIFF, SSIM_LOSS])
def test_freeze_baselines_require_activity_in_both_features(constant: str) -> None:
    scene = Scene().freeze(50, 80)
    scene.values[constant][:] = 0.0

    spans = detect(scene.measured(), FIXED_SETTINGS).spans[Condition.MAIN]

    assert all(spans[pipeline] == () for pipeline in FREEZE_BASELINES)


def test_main_rules_agree_with_the_shared_detection_core() -> None:
    scene = Scene().jump(40).freeze(70, 90).jump(105, SSIM_LOSS, RAFT_SMALL)
    video = scene.measured()

    spans = detect(video, FIXED_SETTINGS).spans[Condition.MAIN]
    result = detect_events(video.features, video.pts_s, video.duration_s, DEFAULT_CONFIG)

    for pipeline, method in (
        (Pipeline.FARNEBACK_SSIM, Method.FARNEBACK),
        (Pipeline.RAFT_SMALL_SSIM, Method.RAFT_SMALL),
    ):
        frames = [event.frame for event in result.methods[method].deletion_events]
        assert frames
        assert [start for start, _ in spans[pipeline]] == frames
    assert spans[Pipeline.FREEZE] == ((70, 90),)


def test_every_deletion_pipeline_ignores_freeze_boundaries() -> None:
    scene = Scene().freeze(50, 80).jump(50).jump(80)

    assert pipelines_with_events(scene) == FREEZE_PIPELINES


def test_unsuppressed_results_keep_the_spikes_at_freeze_boundaries() -> None:
    video = Scene().freeze(50, 80).jump(50).jump(80).measured()

    spans = detect(video, FIXED_SETTINGS).spans[Condition.UNSUPPRESSED_BOUNDARIES]

    assert spans == {pipeline: ((50, 50), (80, 80)) for pipeline in DELETION_PIPELINES}


def test_unsuppressed_results_match_the_main_results_without_a_freeze() -> None:
    video = Scene().jump(40).jump(80, SSIM_LOSS, RAFT_SMALL).measured()

    spans = detect(video, FIXED_SETTINGS).spans

    main = spans[Condition.MAIN]
    assert spans[Condition.UNSUPPRESSED_BOUNDARIES] == {
        pipeline: main[pipeline] for pipeline in DELETION_PIPELINES
    }


ABOVE_EVERY_SPIKE = 100.0


def raise_detection_threshold(name: str) -> Settings:
    return replace(FIXED_SETTINGS, detection=replace(DEFAULT_CONFIG, **{name: ABOVE_EVERY_SPIKE}))


def raise_baseline_threshold(pipeline: Pipeline) -> Settings:
    min_deltas = {**FIXED_SETTINGS.baseline_min_deltas, pipeline: ABOVE_EVERY_SPIKE}
    return replace(FIXED_SETTINGS, baseline_min_deltas=min_deltas)


@pytest.mark.parametrize(
    ("settings", "silenced"),
    [
        (raise_detection_threshold("farneback_min_delta"), {Pipeline.FARNEBACK_SSIM}),
        (raise_detection_threshold("raft_small_min_delta"), {Pipeline.RAFT_SMALL_SSIM}),
        (
            raise_detection_threshold("ssim_loss_min_delta"),
            {Pipeline.FARNEBACK_SSIM, Pipeline.RAFT_SMALL_SSIM},
        ),
        *(
            (raise_baseline_threshold(pipeline), {pipeline})
            for pipeline in FIXED_SETTINGS.baseline_min_deltas
        ),
    ],
)
def test_unsuppressed_results_use_each_selected_threshold(
    settings: Settings, silenced: set[Pipeline]
) -> None:
    video = Scene().freeze(50, 80).jump(50).jump(80).measured()

    spans = detect(video, settings).spans[Condition.UNSUPPRESSED_BOUNDARIES]

    assert {pipeline for pipeline, found in spans.items() if not found} == silenced


def with_frame_rate(scene: Scene, fps: int) -> MeasuredVideo:
    return replace(
        scene.measured(),
        pts_s=[round(frame / fps, 3) for frame in range(scene.frame_count)],
        duration_s=scene.frame_count / fps,
    )


@pytest.mark.parametrize(
    ("fps", "freeze", "is_long_enough"),
    [
        (30, (50, 64), False),
        (30, (50, 65), True),
        (30, (105, 120), True),
        (60, (50, 79), False),
        (60, (50, 80), True),
        (24, (50, 61), False),
        (24, (50, 62), True),
    ],
)
def test_half_second_results_filter_freezes_by_time_instead_of_frame_count(
    fps: int, freeze: Span, is_long_enough: bool
) -> None:
    video = with_frame_rate(Scene().freeze(*freeze), fps)

    spans = detect(video, FIXED_SETTINGS).spans

    main = spans[Condition.MAIN]
    assert {main[pipeline] for pipeline in FREEZE_PIPELINES} == {(freeze,)}
    assert spans[Condition.MIN_HALF_SECOND] == {
        pipeline: (freeze,) if is_long_enough else () for pipeline in FREEZE_PIPELINES
    }


@pytest.mark.parametrize(("lost_s", "is_long_enough"), [(0.002, True), (0.004, False)])
def test_half_second_results_tolerate_only_small_timestamp_errors(
    lost_s: float, is_long_enough: bool
) -> None:
    start, end = 50, 65
    video = Scene().freeze(start, end).measured()
    pts_s = list(video.pts_s)
    pts_s[start] += lost_s / 2
    pts_s[end] -= lost_s / 2

    spans = detect(replace(video, pts_s=pts_s), FIXED_SETTINGS).spans[Condition.MIN_HALF_SECOND]

    assert set(spans.values()) == {((start, end),) if is_long_enough else ()}


def test_neighboring_spikes_merge_into_the_strongest_frame() -> None:
    scene = Scene().spike(60, diff=8.0).spike(61, diff=12.0).spike(62, diff=9.0)

    assert detect(scene.measured(), FIXED_SETTINGS).spans[Condition.MAIN][Pipeline.DIFF] == (
        (61, 61),
    )


def test_still_video_is_insufficient_evidence_without_predictions() -> None:
    detection = detect(Scene().still().measured(), FIXED_SETTINGS)

    assert detection.status == Status.INSUFFICIENT_EVIDENCE
    assert detection.undetermined_count == 1
    assert not any(found for spans in detection.spans.values() for found in spans.values())


def test_tuning_raises_a_threshold_that_causes_false_positives() -> None:
    noise = 1.0 + INITIAL_SETTINGS.detection.raft_small_min_delta * 1.2
    scene = Scene().spike(30, raft_small=noise).jump(SPIKE_FRAME)

    tuned = tune([deletion_at(SPIKE_FRAME, scene)], INITIAL_SETTINGS).settings

    initial = INITIAL_SETTINGS.baseline_min_deltas
    assert tuned.baseline_min_deltas[Pipeline.RAFT_SMALL] > initial[Pipeline.RAFT_SMALL]
    assert tuned.baseline_min_deltas[Pipeline.FARNEBACK] == initial[Pipeline.FARNEBACK]
    assert detect(scene.measured(), tuned).spans[Condition.MAIN][Pipeline.RAFT_SMALL] == ((60, 60),)


def test_tuning_lowers_main_rule_threshold_to_recover_a_miss() -> None:
    weak = 1.0 + INITIAL_SETTINGS.detection.farneback_min_delta * 0.8
    scene = Scene().spike(SPIKE_FRAME, farneback=weak, raft_small=6.0, ssim_loss=0.3)

    tuned = tune([deletion_at(SPIKE_FRAME, scene)], INITIAL_SETTINGS).settings

    assert tuned.detection.farneback_min_delta < INITIAL_SETTINGS.detection.farneback_min_delta
    assert tuned.detection.raft_small_min_delta == INITIAL_SETTINGS.detection.raft_small_min_delta
    assert detect(scene.measured(), tuned).spans[Condition.MAIN][Pipeline.FARNEBACK_SSIM] == (
        (60, 60),
    )


def test_tuning_adjusts_freeze_thresholds() -> None:
    scene = Scene().freeze(50, 80)
    for frame in range(51, 80):
        scene.spike(frame, diff=INITIAL_SETTINGS.detection.freeze_max_diff * 1.2)
    video = LabeledVideo(scene.measured(), {EventKind.FREEZE: [(50, 80)]})

    tuned = tune([video], INITIAL_SETTINGS).settings

    assert tuned.detection.freeze_max_diff > INITIAL_SETTINGS.detection.freeze_max_diff
    assert detect(video.measured, tuned).spans[Condition.MAIN][Pipeline.FREEZE] == ((50, 80),)


@pytest.mark.parametrize(
    ("changing", "tuned_pipeline"),
    [
        ({DIFF: INITIAL_SETTINGS.detection.freeze_max_diff * 1.2}, Pipeline.FREEZE_DIFF),
        ({SSIM_LOSS: (1 - INITIAL_SETTINGS.detection.freeze_min_ssim) * 1.2}, Pipeline.FREEZE_SSIM),
    ],
)
def test_tuning_adjusts_each_freeze_baseline_separately(
    changing: dict[str, float], tuned_pipeline: Pipeline
) -> None:
    video = LabeledVideo(freeze_with_change(**changing).measured(), {EventKind.FREEZE: [(50, 80)]})

    tuned = tune([video], INITIAL_SETTINGS).settings

    initial = INITIAL_SETTINGS.freeze_baseline_limits
    changed = {
        name for name, limit in tuned.freeze_baseline_limits.items() if limit != initial[name]
    }
    assert changed == {tuned_pipeline}
    assert detect(video.measured, tuned).spans[Condition.MAIN][tuned_pipeline] == ((50, 80),)


@pytest.fixture
def tied_videos() -> list[LabeledVideo]:
    return [
        deletion_at(SPIKE_FRAME, Scene().jump(SPIKE_FRAME)),
        LabeledVideo(
            Scene().freeze(50, 80).jump(50).jump(80).measured(), {EventKind.FREEZE: [(50, 80)]}
        ),
    ]


def test_tuning_keeps_initial_values_when_candidates_tie(tied_videos: list[LabeledVideo]) -> None:
    result = tune(tied_videos, FIXED_SETTINGS)

    assert result.settings == reset_thresholds(FIXED_SETTINGS)
    assert result.edge_thresholds == ()


def test_tuning_again_after_adopting_the_result_selects_the_same_thresholds() -> None:
    noise = 1.0 + INITIAL_SETTINGS.detection.raft_small_min_delta * 1.2
    scene = freeze_with_change(diff=INITIAL_SETTINGS.detection.freeze_max_diff * 1.2)
    videos = [
        deletion_at(SPIKE_FRAME, Scene().spike(30, raft_small=noise).jump(SPIKE_FRAME)),
        LabeledVideo(scene.measured(), {EventKind.FREEZE: [(50, 80)]}),
    ]

    first = tune(videos, INITIAL_SETTINGS)
    second = tune(videos, first.settings)

    assert first.settings != INITIAL_SETTINGS
    assert second == first


def test_tuning_keeps_settings_that_are_not_searched() -> None:
    detection = replace(DEFAULT_CONFIG, freeze_residue_max_pairs=2)

    tuned = tune([], replace(FIXED_SETTINGS, detection=detection)).settings

    assert tuned.detection.freeze_residue_max_pairs == 2


@pytest.mark.parametrize("scales", [DELTA_SCALES, FREEZE_SCALES])
def test_search_range_extends_both_ways_from_the_initial_value(scales: tuple[float, ...]) -> None:
    assert list(scales) == sorted(scales)
    assert scales[0] <= 1 / 8
    assert scales[-1] >= 4


def test_freeze_candidates_never_exceed_the_residue_limits() -> None:
    trials = tune([], FIXED_SETTINGS).trials
    candidates = [trial["thresholds"] for trial in trials if trial["pipeline"] == Pipeline.FREEZE]

    assert max(item["freeze_max_diff"] for item in candidates) < (
        DEFAULT_CONFIG.freeze_residue_max_diff
    )
    assert min(item["freeze_min_ssim"] for item in candidates) > (
        DEFAULT_CONFIG.freeze_residue_min_ssim
    )


def test_threshold_selected_at_the_top_of_the_search_range_is_reported() -> None:
    top = (
        reset_thresholds(FIXED_SETTINGS).freeze_baseline_limits[Pipeline.FREEZE_DIFF]
        * (FREEZE_SCALES[-1])
    )
    video = LabeledVideo(
        freeze_with_change(diff=top * 0.99).measured(), {EventKind.FREEZE: [(50, 80)]}
    )

    result = tune([video], FIXED_SETTINGS)

    assert EdgeThreshold(Pipeline.FREEZE_DIFF, "limit", pytest.approx(top)) in (
        result.edge_thresholds
    )


def test_threshold_selected_at_the_bottom_of_the_search_range_is_reported() -> None:
    initial = reset_thresholds(FIXED_SETTINGS).freeze_baseline_limits[Pipeline.FREEZE_DIFF]
    bottom, next_limit = (initial * scale for scale in FREEZE_SCALES[:2])
    frozen = Scene().freeze(50, 80)
    slow = freeze_with_change(diff=(bottom + next_limit) / 2)
    videos = [
        LabeledVideo(frozen.measured(), {EventKind.FREEZE: [(50, 80)]}),
        LabeledVideo(slow.measured(), {EventKind.FREEZE: []}),
    ]

    result = tune(videos, FIXED_SETTINGS)

    assert EdgeThreshold(Pipeline.FREEZE_DIFF, "limit", pytest.approx(bottom)) in (
        result.edge_thresholds
    )


def test_tuning_does_not_repeat_the_full_detection(
    tied_videos: list[LabeledVideo], monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[object] = []

    def count_detection(*arguments: object) -> DetectionResult:
        calls.append(arguments)
        return detect_events(*arguments)

    monkeypatch.setattr(pipelines, "detect_events", count_detection)

    tune(tied_videos, FIXED_SETTINGS)

    assert calls == []


@pytest.mark.parametrize("pipeline", [Pipeline.FARNEBACK_SSIM, Pipeline.RAFT_SMALL_SSIM])
def test_main_rule_trials_count_the_same_events_as_the_full_detection(
    tied_videos: list[LabeledVideo], pipeline: Pipeline
) -> None:
    weak = 1.0 + INITIAL_SETTINGS.detection.raft_small_min_delta * 1.2
    videos = [
        *tied_videos,
        deletion_at(
            SPIKE_FRAME,
            Scene().spike(30, ssim_loss=0.3, farneback=weak, raft_small=weak).jump(SPIKE_FRAME),
        ),
    ]
    trials = [
        trial for trial in tune(videos, INITIAL_SETTINGS).trials if trial["pipeline"] == pipeline
    ]

    for trial in trials:
        config = replace(DEFAULT_CONFIG, **trial["thresholds"])
        settings = replace(INITIAL_SETTINGS, detection=config)
        found = [
            len(detect(video.measured, settings).spans[Condition.MAIN][pipeline])
            for video in videos
        ]
        assert trial["tp"] + trial["fp"] == sum(found)
    assert len({trial["fp"] for trial in trials}) > 1


def test_tuning_records_every_trial_with_its_counts() -> None:
    result = tune([deletion_at(SPIKE_FRAME, Scene().jump(SPIKE_FRAME))], FIXED_SETTINGS)

    assert {trial["pipeline"] for trial in result.trials} == set(Pipeline)
    assert all({"tp", "fp", "fn", "f1", "thresholds"} <= trial.keys() for trial in result.trials)


def test_tuning_reports_progress_up_to_the_real_number_of_trials() -> None:
    reported: list[tuple[int, int]] = []

    result = tune([], FIXED_SETTINGS, lambda completed, total: reported.append((completed, total)))

    total = len(result.trials)
    assert reported == [(completed, total) for completed in range(1, total + 1)]


def test_initial_thresholds_do_not_follow_the_adopted_values() -> None:
    adopted = replace(
        FIXED_SETTINGS,
        detection=replace(DEFAULT_CONFIG, diff_min_delta=9.0, freeze_min_ssim=0.5),
        baseline_min_deltas=dict.fromkeys(FIXED_SETTINGS.baseline_min_deltas, 9.0),
    )

    assert reset_thresholds(adopted) == reset_thresholds(FIXED_SETTINGS)


def test_fixed_settings_share_the_product_configuration() -> None:
    assert FIXED_SETTINGS.detection == DEFAULT_CONFIG
    assert set(FIXED_SETTINGS.baseline_min_deltas) == set(DELETION_PIPELINES) - {
        Pipeline.FARNEBACK_SSIM,
        Pipeline.RAFT_SMALL_SSIM,
    }
    assert set(FIXED_SETTINGS.freeze_baseline_limits) == FREEZE_BASELINES
