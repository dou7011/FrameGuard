import pytest

from config import DEFAULT_CONFIG
from detectors.events import EventKind, Method, Status, detect_events
from experiments.pipelines import FIXED_SETTINGS, LabeledVideo, Pipeline, detect, tune
from tests.experiments.scenes import DIFF, FARNEBACK, RAFT_SMALL, SSIM_LOSS, Scene

DELETION_PIPELINES = [
    pipeline for pipeline in Pipeline if pipeline.event_kind == EventKind.DELETION
]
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

    assert pipelines_with_events(scene) == {Pipeline.FREEZE}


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


def test_tuning_keeps_initial_values_when_candidates_tie() -> None:
    videos = [
        deletion_at(SPIKE_FRAME, Scene().jump(SPIKE_FRAME)),
        LabeledVideo(Scene().freeze(50, 80).measured(), {EventKind.FREEZE: [(50, 80)]}),
    ]

    assert tune(videos, FIXED_SETTINGS).settings == FIXED_SETTINGS


def test_tuning_records_every_trial_with_its_counts() -> None:
    result = tune([deletion_at(SPIKE_FRAME, Scene().jump(SPIKE_FRAME))], FIXED_SETTINGS)

    assert {trial["pipeline"] for trial in result.trials} == set(Pipeline)
    assert all({"tp", "fp", "fn", "f1", "thresholds"} <= trial.keys() for trial in result.trials)


def test_fixed_settings_share_the_product_configuration() -> None:
    assert FIXED_SETTINGS.detection == DEFAULT_CONFIG
    assert set(FIXED_SETTINGS.baseline_min_deltas) == set(DELETION_PIPELINES) - {
        Pipeline.FARNEBACK_SSIM,
        Pipeline.RAFT_SMALL_SSIM,
    }
