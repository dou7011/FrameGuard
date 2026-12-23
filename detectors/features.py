from dataclasses import dataclass

import cv2
import numpy as np
from skimage.metrics import structural_similarity

from detectors.limits import SSIM_WINDOW_SIZE

GRAY_RANGE = 255


@dataclass(frozen=True)
class SharedFeatures:
    diff: float
    ssim: float


def compute_shared(previous: np.ndarray, current: np.ndarray) -> SharedFeatures:
    ssim = structural_similarity(
        previous, current, win_size=SSIM_WINDOW_SIZE, data_range=GRAY_RANGE
    )
    return SharedFeatures(diff=float(cv2.absdiff(previous, current).mean()), ssim=float(ssim))
