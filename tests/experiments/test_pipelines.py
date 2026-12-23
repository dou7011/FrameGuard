from dataclasses import replace

import pytest

from config import DEFAULT_CONFIG
from detectors.events import DetectionResult, EventKind, Method, Status, detect_events
from experiments import pipelines
from experiments.pipelines import FIXED_SETTINGS, LabeledVideo, Pipeline, detect, tune
from tests.experiments.scenes import DIFF, FARNEBACK, RAFT_SMALL, SSIM_LOSS, Scene

DELETION_PIPELINES = [
    pipeline for pipeline in Pipeline if pipeline.event_kind == EventKind.DELETION
]
FREEZE_BASELINES = {Pipeline.FREEZE_DIFF, Pipeline.FREEZE_SSIM}
SPIKE_FRAME = 60


def pipelines_with_events(scene: Scene) -> set[Pipeline]:
    spans = detect(scene.measured(), FIXED_SETTINGS).spans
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
    spans = detect(freeze_with_change(**changing).measured(), FIXED_SETTINGS).spans

    found = {pipeline: spans[pipeline] for pipeline in FREEZE_BASELINES | {Pipeline.FREEZE}}
    assert found == {pipeline: ((50, 80),) if pipeline in expected else () for pipeline in found}


def test_freeze_baselines_include_compression_residue_like_the_main_rule() -> None:
    scene = Scene().freeze(50, 80).spike(51, diff=0.5, ssim_loss=0.005)

    spans = detect(scene.measured(), FIXED_SETTINGS).spans

    assert {spans[pipeline] for pipeline in FREEZE_BASELINES | {Pipeline.FREEZE}} == {((50, 80),)}


@pytest.mark.parametrize("constant", [DIFF, SSIM_LOSS])
def test_freeze_baselines_require_activity_in_both_features(constant: str) -> None:
    scene = Scene().freeze(50, 80)
    scene.values[constant][:] = 0.0

    spans = detect(scene.measured(), FIXED_SETTINGS).spans

    assert all(spans[pipeline] == () for pipeline in FREEZE_BASELINES)


def test_main_rules_agree_with_the_shared_detection_core() -> None:
    scene = Scene().jump(40).freeze(70, 90).jump(105, SSIM_LOSS, RAFT_SMALL)
    video = scene.measured()

    spans = detect(video, FIXED_SETTINGS).spans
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

    assert pipelines_with_events(scene) == {Pipeline.FREEZE} | FREEZE_BASELINES


def test_neighboring_spikes_merge_into_the_strongest_frame() -> None:
    scene = Scene().spike(60, diff=8.0).spike(61, diff=12.0).spike(62, diff=9.0)

    assert detect(scene.measured(), FIXED_SETTINGS).spans[Pipeline.DIFF] == ((61, 61),)


def test_still_video_is_insufficient_evidence_without_predictions() -> None:
    detection = detect(Scene().still().measured(), FIXED_SETTINGS)

    assert detection.status == Status.INSUFFICIENT_EVIDENCE
    assert detection.undetermined_count == 1
    assert not any(detection.spans.values())


def test_tuning_raises_a_threshold_that_causes_false_positives() -> None:
    noise = 1.0 + FIXED_SETTINGS.detection.raft_small_min_delta * 1.2
    scene = Scene().spike(30, raft_small=noise).jump(SPIKE_FRAME)

    tuned = tune([deletion_at(SPIKE_FRAME, scene)], FIXED_SETTINGS).settings

    initial = FIXED_SETTINGS.baseline_min_deltas
    assert tuned.baseline_min_deltas[Pipeline.RAFT_SMALL] > initial[Pipeline.RAFT_SMALL]
    assert tuned.baseline_min_deltas[Pipeline.FARNEBACK] == initial[Pipeline.FARNEBACK]
    assert detect(scene.measured(), tuned).spans[Pipeline.RAFT_SMALL] == ((60, 60),)


def test_tuning_lowers_main_rule_threshold_to_recover_a_miss() -> None:
    weak = 1.0 + FIXED_SETTINGS.detection.farneback_min_delta * 0.8
    scene = Scene().spike(SPIKE_FRAME, farneback=weak, raft_small=6.0, ssim_loss=0.3)

    tuned = tune([deletion_at(SPIKE_FRAME, scene)], FIXED_SETTINGS).settings

    assert tuned.detection.farneback_min_delta < FIXED_SETTINGS.detection.farneback_min_delta
    assert tuned.detection.raft_small_min_delta == FIXED_SETTINGS.detection.raft_small_min_delta
    assert detect(scene.measured(), tuned).spans[Pipeline.FARNEBACK_SSIM] == ((60, 60),)


def test_tuning_adjusts_freeze_thresholds() -> None:
    scene = Scene().freeze(50, 80)
    for frame in range(51, 80):
        scene.spike(frame, diff=DEFAULT_CONFIG.freeze_max_diff * 1.2)
    video = LabeledVideo(scene.measured(), {EventKind.FREEZE: [(50, 80)]})

    tuned = tune([video], FIXED_SETTINGS).settings

    assert tuned.detection.freeze_max_diff > DEFAULT_CONFIG.freeze_max_diff
    assert detect(video.measured, tuned).spans[Pipeline.FREEZE] == ((50, 80),)


@pytest.mark.parametrize(
    ("changing", "tuned_pipeline"),
    [
        ({DIFF: DEFAULT_CONFIG.freeze_max_diff * 1.2}, Pipeline.FREEZE_DIFF),
        ({SSIM_LOSS: (1 - DEFAULT_CONFIG.freeze_min_ssim) * 1.2}, Pipeline.FREEZE_SSIM),
    ],
)
def test_tuning_adjusts_each_freeze_baseline_separately(
    changing: dict[str, float], tuned_pipeline: Pipeline
) -> None:
    video = LabeledVideo(freeze_with_change(**changing).measured(), {EventKind.FREEZE: [(50, 80)]})

    tuned = tune([video], FIXED_SETTINGS).settings

    initial = FIXED_SETTINGS.freeze_baseline_limits
    changed = {
        name for name, limit in tuned.freeze_baseline_limits.items() if limit != initial[name]
    }
    assert changed == {tuned_pipeline}
    assert detect(video.measured, tuned).spans[tuned_pipeline] == ((50, 80),)


@pytest.fixture
def tied_videos() -> list[LabeledVideo]:
    return [
        deletion_at(SPIKE_FRAME, Scene().jump(SPIKE_FRAME)),
        LabeledVideo(
            Scene().freeze(50, 80).jump(50).jump(80).measured(), {EventKind.FREEZE: [(50, 80)]}
        ),
    ]


def test_tuning_keeps_initial_values_when_candidates_tie(tied_videos: list[LabeledVideo]) -> None:
    assert tune(tied_videos, FIXED_SETTINGS).settings == FIXED_SETTINGS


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
    weak = 1.0 + FIXED_SETTINGS.detection.raft_small_min_delta * 1.2
    videos = [
        *tied_videos,
        deletion_at(
            SPIKE_FRAME,
            Scene().spike(30, ssim_loss=0.3, farneback=weak, raft_small=weak).jump(SPIKE_FRAME),
        ),
    ]
    trials = [
        trial for trial in tune(videos, FIXED_SETTINGS).trials if trial["pipeline"] == pipeline
    ]

    for trial in trials:
        config = replace(DEFAULT_CONFIG, **trial["thresholds"])
        settings = replace(FIXED_SETTINGS, detection=config)
        found = [len(detect(video.measured, settings).spans[pipeline]) for video in videos]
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


def test_fixed_settings_share_the_product_configuration() -> None:
    assert FIXED_SETTINGS.detection == DEFAULT_CONFIG
    assert set(FIXED_SETTINGS.baseline_min_deltas) == set(DELETION_PIPELINES) - {
        Pipeline.FARNEBACK_SSIM,
        Pipeline.RAFT_SMALL_SSIM,
    }
    assert set(FIXED_SETTINGS.freeze_baseline_limits) == FREEZE_BASELINES
