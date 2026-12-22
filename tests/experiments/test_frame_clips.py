from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np
import pytest

from detectors.video import probe_video
from experiments.frame_clips import (
    CLIP_RATES,
    NUMBER_DIGITS,
    NUMBER_FONT,
    NUMBER_SCALE,
    NUMBER_THICKNESS,
    write_frame_clips,
)
from tests.video_factory import decode_full_size


def number_similarity(gray: np.ndarray, number: int) -> float:
    text = f"{number:0{NUMBER_DIGITS}d}"
    (width, height), _ = cv2.getTextSize(text, NUMBER_FONT, NUMBER_SCALE, NUMBER_THICKNESS)
    template = np.zeros((height + 30, width), dtype=np.uint8)
    position = (0, height + 15)
    cv2.putText(
        template, text, position, NUMBER_FONT, NUMBER_SCALE, 255, NUMBER_THICKNESS, cv2.LINE_AA
    )
    return float(cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED).max())


@pytest.mark.parametrize(("name", "rate"), CLIP_RATES.items())
def test_every_decoded_frame_shows_its_own_index(tmp_path: Path, name: str, rate: Fraction) -> None:
    paths = write_frame_clips(tmp_path, seconds=2)
    path = tmp_path / name

    info = probe_video(path)
    images = decode_full_size(path)

    assert path in paths
    assert info.fps == pytest.approx(float(rate), abs=1e-9)
    assert info.frame_count == len(images) == round(2 * rate)
    for index, image in enumerate(images):
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        candidates = range(max(0, index - 2), index + 3)
        assert max(candidates, key=lambda n: number_similarity(gray, n)) == index
        assert number_similarity(gray, index) > 0.9


def test_clips_cover_the_three_player_rates() -> None:
    assert sorted(round(float(rate), 2) for rate in CLIP_RATES.values()) == [25, 29.97, 30]
