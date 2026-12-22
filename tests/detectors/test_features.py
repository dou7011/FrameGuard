import numpy as np
import pytest

from detectors.features import compute_shared


def textured_image(height: int = 32, width: int = 48) -> np.ndarray:
    return np.random.default_rng(1).integers(0, 256, (height, width), dtype=np.uint8)


def test_identical_frames_have_zero_diff_and_full_similarity() -> None:
    image = textured_image()

    shared = compute_shared(image, image.copy())

    assert shared.diff == 0
    assert shared.ssim == pytest.approx(1)


def test_black_to_white_has_maximum_diff_and_almost_no_similarity() -> None:
    black = np.zeros((32, 48), dtype=np.uint8)

    shared = compute_shared(black, np.full_like(black, 255))

    assert shared.diff == 255
    assert shared.ssim == pytest.approx(0, abs=0.001)


@pytest.mark.parametrize(("before", "after"), [(10, 30), (30, 10)])
def test_diff_is_mean_absolute_gray_change_in_either_direction(before: int, after: int) -> None:
    first = np.full((32, 48), before, dtype=np.uint8)
    second = first.copy()
    second[:16] = after

    assert compute_shared(first, second).diff == pytest.approx(10)


def test_small_change_keeps_similarity_on_the_255_scale() -> None:
    image = np.full((32, 48), 100, dtype=np.uint8)

    ssim = compute_shared(image, image + 2).ssim

    assert 0.999 < ssim < 1


@pytest.mark.parametrize("shape", [(7, 320), (320, 7)])
def test_shortest_supported_edge_has_a_similarity_value(shape: tuple[int, int]) -> None:
    image = textured_image(*shape)

    assert compute_shared(image, image).ssim == pytest.approx(1)
