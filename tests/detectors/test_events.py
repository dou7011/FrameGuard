from dataclasses import replace

import pytest

from config import DEFAULT_CONFIG, DetectionConfig
from detectors.events import (
    DetectionResult,
    EventKind,
    Feature,
    FeatureSeries,
    Method,
    Status,
    detect_events,
)

FPS = 30
CONFIG = DetectionConfig(
    neighbor_radius=15,
    min_valid_neighbors=15,
    mad_multiplier=5.0,
    diff_min_delta=1.0,
    ssim_loss_min_delta=0.02,
    farneback_min_delta=0.5,
    raft_small_min_delta=0.5,
    merge_distance_frames=2,
    freeze_max_diff=0.5,
    freeze_min_ssim=0.99,
    freeze_min_low_change_pairs=4,
    freeze_residue_max_diff=1.5,
    freeze_residue_min_ssim=0.97,
    freeze_residue_max_pairs=3,
    freeze_max_gap_pairs=1,
    activity_window_pairs=15,
    activity_min_valid_pairs=5,
    activity_min_active_pairs=3,
)
SENSITIVE_CONFIG = replace(
    CONFIG,
    diff_min_delta=0.3,
    ssim_loss_min_delta=0.005,
    farneback_min_delta=0.02,
    raft_small_min_delta=0.05,
    freeze_max_diff=0.15,
    freeze_min_ssim=0.999,
    freeze_residue_max_diff=0.7,
    freeze_residue_min_ssim=0.99,
)
MOVING = (3.0, 0.95, 1.0)
STILL = (0.0, 1.0, 0.0)
JUMP = (12.0, 0.70, 6.0)
RESIDUE = (1.0, 0.98, 0.1)


class Scene:
    def __init__(self, frame_count: int, base: tuple[float, float, float] = MOVING) -> None:
        self.frame_count = frame_count
        pair_count = frame_count - 1
        self.diff: list[float] = [base[0]] * pair_count
        self.ssim = [base[1]] * pair_count
        self.farneback = [base[2]] * pair_count
        self.raft = [base[2]] * pair_count

    def at(self, frame: int, values: tuple[float, float, float]) -> "Scene":
        pair = frame - 1
        self.diff[pair], self.ssim[pair], self.farneback[pair] = values
        self.raft[pair] = values[2]
        return self

    def between(self, first: int, last: int, values: tuple[float, float, float]) -> "Scene":
        for frame in range(first, last + 1):
            self.at(frame, values)
        return self

    def freeze(self, start_frame: int, end_frame_exclusive: int) -> "Scene":
        return self.between(start_frame + 1, end_frame_exclusive - 1, STILL)

    def detect(self, config: DetectionConfig = CONFIG) -> DetectionResult:
        return detect_events(
            FeatureSeries(
                diff=self.diff,
                ssim=self.ssim,
                motions={Method.FARNEBACK: self.farneback, Method.RAFT_SMALL: self.raft},
            ),
            pts_s=[index / FPS for index in range(self.frame_count)],
            duration_s=self.frame_count / FPS,
            config=config,
        )


def deletion_frames(result: DetectionResult, method: Method = Method.FARNEBACK) -> list[int]:
    return [event.frame for event in result.methods[method].deletion_events]


def freeze_ranges(result: DetectionResult) -> list[tuple[int, int]]:
    return [(event.start_frame, event.end_frame_exclusive) for event in result.freeze_events]


def undetermined_ranges(result: DetectionResult) -> list[tuple[int, int]]:
    return [
        (event.start_frame, event.end_frame_exclusive) for event in result.undetermined_intervals
    ]


def test_simultaneous_spike_is_reported_at_the_junction_by_both_methods() -> None:
    result = Scene(100).at(50, JUMP).detect()

    assert result.status == Status.SUSPECTED
    for method in Method:
        (event,) = result.methods[method].deletion_events
        assert (event.kind, event.frame) == (EventKind.DELETION, 50)
        assert event.start_s == event.end_s == pytest.approx(50 / FPS)
        assert "局部門檻" in event.reason


def test_deletion_evidence_lists_three_values_with_thresholds() -> None:
    (event,) = Scene(100).at(50, JUMP).detect().methods[Method.RAFT_SMALL].deletion_events

    evidence = {item.feature: item for item in event.evidence}

    assert list(evidence) == [Feature.DIFF, Feature.SSIM_LOSS, Feature.MOTION]
    assert evidence[Feature.DIFF].value == 12
    assert evidence[Feature.DIFF].threshold == pytest.approx(4)
    assert evidence[Feature.SSIM_LOSS].value == pytest.approx(0.30)
    assert evidence[Feature.SSIM_LOSS].threshold == pytest.approx(0.07)
    assert evidence[Feature.MOTION].value == 6
    assert evidence[Feature.MOTION].threshold == pytest.approx(1.5)
    assert all(item.hit for item in event.evidence)


def test_diff_is_only_supporting_evidence() -> None:
    (event,) = (
        Scene(100).at(50, (3.0, 0.70, 6.0)).detect().methods[Method.FARNEBACK].deletion_events
    )

    assert [item.hit for item in event.evidence] == [False, True, True]


@pytest.mark.parametrize("values", [(12.0, 0.70, 1.0), (12.0, 0.95, 6.0)])
def test_spike_in_only_one_required_feature_is_not_a_deletion(
    values: tuple[float, float, float],
) -> None:
    result = Scene(100).at(50, values).detect()

    assert deletion_frames(result) == []
    assert result.status == Status.NONE_DETECTED


def test_each_method_uses_its_own_motion() -> None:
    scene = Scene(100).at(50, JUMP)
    scene.farneback[49] = 1.0

    result = scene.detect()

    assert deletion_frames(result, Method.FARNEBACK) == []
    assert deletion_frames(result, Method.RAFT_SMALL) == [50]
    assert result.status == Status.SUSPECTED


def test_noise_within_min_delta_in_static_section_does_not_trigger() -> None:
    result = Scene(100, STILL).at(50, (0.4, 0.985, 0.4)).detect()

    assert deletion_frames(result) == []


def test_static_section_triggers_once_min_delta_is_exceeded() -> None:
    result = Scene(100, STILL).at(50, (2.0, 0.97, 0.6)).detect()

    assert deletion_frames(result) == [50]


def test_threshold_widens_with_local_variation() -> None:
    scene = Scene(100)
    for frame in range(1, 100):
        scene.farneback[frame - 1] = 1.0 + frame % 3
    scene.at(50, (12.0, 0.70, 6.0))

    result = scene.detect()

    assert deletion_frames(result, Method.FARNEBACK) == []
    assert deletion_frames(result, Method.RAFT_SMALL) == [50]


def test_candidates_two_frames_apart_merge_into_the_stronger_one() -> None:
    result = Scene(100).at(50, JUMP).at(52, (14.0, 0.60, 8.0)).detect()

    assert deletion_frames(result) == [52]


def test_candidates_with_equal_scores_keep_the_earliest() -> None:
    result = Scene(100).at(50, JUMP).at(52, JUMP).detect()

    assert deletion_frames(result) == [50]


def test_merge_score_is_limited_by_the_weaker_required_feature() -> None:
    strong_motion_only = (12.0, 0.90, 30.0)
    result = Scene(100).at(50, strong_motion_only).at(52, JUMP).detect()

    assert deletion_frames(result) == [52]


def test_candidates_three_frames_apart_stay_separate() -> None:
    result = Scene(100).at(50, JUMP).at(53, JUMP).detect()

    assert deletion_frames(result) == [50, 53]


@pytest.mark.parametrize("frame", [1, 99])
def test_junctions_at_both_video_ends_can_be_detected(frame: int) -> None:
    assert deletion_frames(Scene(100).at(frame, JUMP).detect()) == [frame]


def test_shortest_supported_video_has_thresholds_everywhere() -> None:
    result = Scene(17).at(9, JUMP).detect()

    assert deletion_frames(result) == [9]
    assert None not in result.ssim_loss_thresholds


def test_four_low_change_junctions_form_a_five_frame_freeze() -> None:
    result = Scene(100).between(41, 44, STILL).detect()

    (event,) = result.freeze_events
    assert (event.kind, event.start_frame, event.end_frame_exclusive) == (EventKind.FREEZE, 40, 45)
    assert (event.start_s, event.end_s) == (pytest.approx(40 / FPS), pytest.approx(45 / FPS))
    evidence = {item.feature: item for item in event.evidence}
    assert (evidence[Feature.SIMILAR_FRAME_COUNT].value, evidence[Feature.MAX_DIFF].value) == (5, 0)
    assert evidence[Feature.SIMILAR_FRAME_COUNT].threshold == 5
    assert evidence[Feature.MIN_SSIM].value == 1
    assert all(item.hit for item in event.evidence)
    assert result.status == Status.SUSPECTED


def test_fifteen_frame_freeze_lasts_half_a_second() -> None:
    (event,) = Scene(200).freeze(100, 115).detect().freeze_events

    assert (event.start_frame, event.end_frame_exclusive) == (100, 115)
    assert event.end_s - event.start_s == pytest.approx(0.5)


def test_three_low_change_junctions_are_not_a_freeze() -> None:
    result = Scene(100).between(41, 43, STILL).detect()

    assert result.freeze_events == ()
    assert result.undetermined_intervals == ()
    assert result.status == Status.NONE_DETECTED


@pytest.mark.parametrize("values", [(0.6, 1.0, 0.0), (0.0, 0.98, 0.0)])
def test_low_change_requires_both_diff_and_ssim(values: tuple[float, float, float]) -> None:
    assert freeze_ranges(Scene(100).between(41, 50, values).detect()) == []


def test_freeze_reaching_the_end_is_closed_at_the_video_duration() -> None:
    (event,) = Scene(100).freeze(80, 100).detect().freeze_events

    assert (event.start_frame, event.end_frame_exclusive) == (80, 100)
    assert event.end_s == pytest.approx(100 / FPS)
    assert "僅" in event.reason
    assert "之前" in event.reason


def test_freeze_from_the_first_frame_starts_at_zero() -> None:
    (event,) = Scene(100).freeze(0, 20).detect().freeze_events

    assert (event.start_frame, event.end_frame_exclusive, event.start_s) == (0, 20, 0)
    assert "僅" in event.reason
    assert "之後" in event.reason


def test_freeze_without_activity_on_either_side_is_undetermined() -> None:
    scene = Scene(200, STILL).between(1, 30, MOVING).at(100, MOVING).at(120, MOVING)

    result = scene.detect()

    assert (100, 120) not in freeze_ranges(result)
    assert (100, 120) in undetermined_ranges(result)
    interval = next(item for item in result.undetermined_intervals if item.start_frame == 100)
    assert interval.kind == EventKind.UNDETERMINED
    assert "活動" in interval.reason


def test_entering_and_leaving_junctions_do_not_count_as_activity() -> None:
    scene = Scene(100, STILL).between(38, 40, MOVING)

    result = scene.detect()

    assert freeze_ranges(result) == []
    assert undetermined_ranges(result) == [(0, 38), (40, 100)]


def test_three_active_junctions_beyond_the_entry_support_a_freeze() -> None:
    scene = Scene(100, STILL).between(37, 40, MOVING)

    assert (40, 100) in freeze_ranges(scene.detect())


def test_side_with_fewer_than_five_junctions_gives_no_support() -> None:
    early = Scene(60, STILL).between(1, 5, MOVING)
    enough = Scene(60, STILL).between(1, 6, MOVING)

    assert freeze_ranges(early.detect()) == []
    assert freeze_ranges(enough.detect()) == [(6, 60)]


def test_side_with_too_few_junctions_shows_which_condition_failed() -> None:
    (event,) = Scene(100).freeze(4, 30).detect().freeze_events

    evidence = {item.feature: item for item in event.evidence}
    valid, active = (
        evidence[feature] for feature in (Feature.VALID_PAIRS_BEFORE, Feature.ACTIVE_PAIRS_BEFORE)
    )
    assert (valid.value, valid.threshold, valid.hit) == (3, 5, False)
    assert (active.value, active.threshold, active.hit) == (3, 3, True)
    assert "之前的證據不足" in event.reason
    assert evidence[Feature.VALID_PAIRS_AFTER].hit
    assert evidence[Feature.ACTIVE_PAIRS_AFTER].hit


def test_freeze_boundaries_are_annotated_instead_of_reported_as_deletions() -> None:
    result = Scene(200).freeze(100, 115).at(100, JUMP).at(115, JUMP).detect()

    assert freeze_ranges(result) == [(100, 115)]
    for method in Method:
        detection = result.methods[method]
        assert detection.deletion_events == ()
        assert [item.frame for item in detection.boundary_candidates] == [100, 115]
        assert all("凍結" in item.reason for item in detection.boundary_candidates)
        assert all(len(item.evidence) == 3 for item in detection.boundary_candidates)


def test_deletion_next_to_a_freeze_boundary_is_still_reported() -> None:
    result = Scene(200).freeze(100, 115).at(117, JUMP).detect()

    assert deletion_frames(result) == [117]


def test_jump_between_undetermined_static_sections_is_a_deletion() -> None:
    result = Scene(100, STILL).at(50, JUMP).detect()

    assert deletion_frames(result) == [50]
    assert freeze_ranges(result) == []
    assert result.status == Status.SUSPECTED


def test_almost_static_video_without_events_is_insufficient_evidence() -> None:
    result = Scene(100, STILL).detect()

    assert result.status == Status.INSUFFICIENT_EVIDENCE
    assert undetermined_ranges(result) == [(0, 100)]


def test_moving_video_without_events_is_none_detected() -> None:
    result = Scene(100).detect()

    assert result.status == Status.NONE_DETECTED
    assert result.undetermined_intervals == ()


def test_too_few_neighbors_leave_the_section_undetermined() -> None:
    result = Scene(10).at(5, JUMP).detect()

    assert deletion_frames(result) == []
    assert set(result.ssim_loss_thresholds) == {None}
    assert undetermined_ranges(result) == [(0, 10)]
    assert "鄰近接點不足" in result.undetermined_intervals[0].reason


@pytest.mark.parametrize("residue_pairs", [1, 2, 3])
def test_freeze_end_includes_compression_residue_up_to_the_recovery_jump(
    residue_pairs: int,
) -> None:
    scene = Scene(200).freeze(100, 130).at(130, JUMP)
    scene.between(130 - residue_pairs, 129, RESIDUE)

    result = scene.detect()

    assert freeze_ranges(result) == [(100, 130)]
    assert result.freeze_events[0].end_s == pytest.approx(130 / FPS)
    for method in Method:
        assert deletion_frames(result, method) == []
        assert [item.frame for item in result.methods[method].boundary_candidates] == [130]


def slow_scene_with_freeze() -> Scene:
    return Scene(200, base=(0.3, 0.9985, 0.01)).freeze(100, 130)


@pytest.mark.parametrize("first_residue", [128, 129])
def test_residue_spikes_inside_a_freeze_are_annotated_instead_of_reported(
    first_residue: int,
) -> None:
    scene = slow_scene_with_freeze().between(first_residue, 129, (0.5, 0.9925, 0.12))

    result = scene.at(130, (3.0, 0.95, 0.8)).detect(SENSITIVE_CONFIG)

    [freeze] = result.freeze_events
    assert (freeze.start_frame, freeze.end_frame_exclusive) == (100, 130)
    for detection in result.methods.values():
        assert detection.deletion_events == ()
        assert [item.frame for item in detection.boundary_candidates] == [first_residue, 130]


def test_recovery_jump_as_small_as_residue_is_not_a_deletion() -> None:
    scene = slow_scene_with_freeze().at(130, (0.6, 0.991, 0.12)).at(132, (0.8, 0.9985, 0.01))

    result = scene.detect(SENSITIVE_CONFIG)

    [freeze] = result.freeze_events
    assert freeze.start_frame < 130 < freeze.end_frame_exclusive
    for detection in result.methods.values():
        assert detection.deletion_events == ()
        assert [item.frame for item in detection.boundary_candidates] == [130]


def test_freeze_start_includes_compression_residue_after_the_last_movement() -> None:
    result = Scene(200).freeze(100, 130).between(101, 102, RESIDUE).detect()

    assert freeze_ranges(result) == [(100, 130)]


def test_residue_longer_than_the_limit_does_not_extend_a_freeze() -> None:
    result = Scene(200).freeze(100, 130).between(126, 129, RESIDUE).at(130, JUMP).detect()

    assert freeze_ranges(result) == [(100, 126)]


def test_slow_movement_after_a_freeze_does_not_extend_it() -> None:
    result = Scene(200, RESIDUE).freeze(100, 130).detect()

    assert freeze_ranges(result) == [(100, 130)]


def test_residue_reaching_the_video_end_does_not_extend_a_freeze() -> None:
    result = Scene(100).freeze(70, 100).between(98, 99, RESIDUE).detect()

    assert freeze_ranges(result) == [(70, 98)]


def test_freeze_with_residue_reports_it_and_keeps_evidence_within_thresholds() -> None:
    scene = Scene(200).freeze(100, 130).between(128, 129, RESIDUE).at(130, JUMP)

    (event,) = scene.detect().freeze_events

    evidence = {item.feature: item for item in event.evidence}
    assert evidence[Feature.SIMILAR_FRAME_COUNT].value == 30
    assert evidence[Feature.MAX_DIFF].value == 0
    assert "2 幀" in event.reason
    assert "壓縮殘差" in event.reason


def test_freeze_split_by_one_residue_pair_is_reported_once() -> None:
    result = Scene(200).freeze(100, 160).at(130, RESIDUE).detect()

    assert freeze_ranges(result) == [(100, 160)]


def test_freeze_split_by_several_separate_residue_pairs_is_reported_once() -> None:
    result = Scene(200).freeze(80, 160).at(100, RESIDUE).at(130, RESIDUE).detect()

    assert freeze_ranges(result) == [(80, 160)]


def test_merged_freeze_explains_the_gap_and_keeps_evidence_within_thresholds() -> None:
    (event,) = Scene(200).freeze(100, 160).at(130, RESIDUE).detect().freeze_events

    evidence = {item.feature: item for item in event.evidence}
    assert evidence[Feature.SIMILAR_FRAME_COUNT].value == 60
    assert (evidence[Feature.MAX_DIFF].value, evidence[Feature.MIN_SSIM].value) == (0, 1)
    assert "中間含 1 幀壓縮殘差" in event.reason
    assert "起訖處" not in event.reason


def test_visible_change_between_two_freezes_keeps_them_separate() -> None:
    result = Scene(200).freeze(100, 160).at(130, MOVING).detect()

    assert freeze_ranges(result) == [(100, 130), (130, 160)]


@pytest.mark.parametrize("values", [(1.6, 0.98, 0.1), (1.0, 0.96, 0.1)])
def test_gap_must_stay_within_both_residue_limits(values: tuple[float, float, float]) -> None:
    result = Scene(200).freeze(100, 160).at(130, values).detect()

    assert freeze_ranges(result) == [(100, 130), (130, 160)]


def test_gap_longer_than_the_limit_keeps_freezes_separate() -> None:
    result = Scene(200).freeze(100, 160).between(130, 131, RESIDUE).detect()

    assert len(freeze_ranges(result)) == 2


def test_short_still_sections_are_not_joined_into_a_freeze() -> None:
    result = Scene(200).freeze(100, 107).at(104, RESIDUE).detect()

    assert freeze_ranges(result) == []


def test_residue_spike_joining_a_freeze_is_not_reported_as_a_deletion() -> None:
    scene = slow_scene_with_freeze().at(115, (0.5, 0.9925, 0.12))

    result = scene.detect(SENSITIVE_CONFIG)

    assert freeze_ranges(result) == [(100, 130)]
    for detection in result.methods.values():
        assert detection.deletion_events == ()
        assert [item.frame for item in detection.boundary_candidates] == [115]


@pytest.mark.parametrize("name", ["farneback_min_delta", "freeze_max_diff", "neighbor_radius"])
def test_config_rejects_non_positive_values(name: str) -> None:
    with pytest.raises(ValueError, match=name):
        replace(DEFAULT_CONFIG, **{name: 0})
