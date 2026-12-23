import contextlib
import hashlib
import math
import os
import warnings
import zipfile
from enum import StrEnum
from pathlib import Path

import cv2
import numpy as np
import torch
from torchvision.models.optical_flow import Raft_Small_Weights, raft_small

RGB_CHANNELS = 3
RAFT_MIN_EDGE = 128
RAFT_EDGE_MULTIPLE = 8
FARNEBACK_PARAMETERS = {
    "pyr_scale": 0.5,
    "levels": 3,
    "winsize": 15,
    "iterations": 3,
    "poly_n": 5,
    "poly_sigma": 1.2,
    "flags": 0,
}


class Device(StrEnum):
    CPU = "cpu"
    CUDA = "cuda"


CPU = torch.device(Device.CPU)


class ModelNotReadyError(RuntimeError):
    pass


def raft_cache_path() -> Path:
    weights = Raft_Small_Weights.DEFAULT
    checkpoint_dir = Path(torch.hub.get_dir()) / "checkpoints"
    plain_path = checkpoint_dir / os.path.basename(weights.url)
    if plain_path.is_file():
        return plain_path
    url_hash = hashlib.sha256(weights.url.encode()).hexdigest()
    filename = f"{url_hash}-{os.path.basename(weights.url)}"
    return checkpoint_dir / filename


def is_raft_cache_ready() -> bool:
    return raft_cache_path().is_file()


def _create_raft_model() -> torch.nn.Module:
    return raft_small(weights=None, progress=False)


def _load_raft_state_dict() -> dict[str, torch.Tensor]:
    cache_path = raft_cache_path()
    if not cache_path.is_file():
        raise ModelNotReadyError(
            "MODEL_NOT_READY：RAFT Small 權重尚未準備。請執行 python -m scripts.prepare_model"
        )
    try:
        if not zipfile.is_zipfile(cache_path):
            raise EOFError("權重檔不是完整的 PyTorch 檔案")
        return torch.hub.load_state_dict_from_url(
            Raft_Small_Weights.DEFAULT.url,
            map_location=CPU,
            check_hash=True,
            progress=False,
            file_name=cache_path.name,
        )
    except (OSError, EOFError, RuntimeError) as error:
        raise ModelNotReadyError(
            "MODEL_NOT_READY：RAFT Small 權重無法讀取或已損壞。"
            f"請刪除 TorchVision 快取中的 {cache_path.name}，"
            "再執行 python -m scripts.prepare_model"
        ) from error


def choose_device(requested: str | torch.device | None = None) -> torch.device:
    if requested is not None:
        device = torch.device(requested)
        if device.type == Device.CUDA and torch.cuda.is_available():
            return device
        if device.type == Device.CPU:
            return device
    return torch.device(Device.CUDA if torch.cuda.is_available() else Device.CPU)


def _build_raft_model(state_dict: dict[str, torch.Tensor], device: torch.device) -> torch.nn.Module:
    model = _create_raft_model()
    model.load_state_dict(state_dict)
    model.eval()
    model.to(device)
    return model


def load_raft_model(
    device: str | torch.device | None = None,
) -> tuple[torch.nn.Module, torch.device]:
    state_dict = _load_raft_state_dict()
    selected_device = choose_device(device)
    try:
        return _build_raft_model(state_dict, selected_device), selected_device
    except RuntimeError as error:
        if selected_device.type != Device.CUDA:
            raise
        warnings.warn(f"CUDA 無法載入 RAFT 模型，已改用 CPU：{error}", RuntimeWarning, stacklevel=2)
    return _build_raft_model(state_dict, CPU), CPU


def _validate_grayscale_pair(previous: np.ndarray, current: np.ndarray) -> None:
    if previous.ndim != 2 or current.ndim != 2:
        raise ValueError("光流影格必須是單通道灰階影像")
    if previous.shape != current.shape:
        raise ValueError("前後影格尺寸必須相同")


def _validate_raft_pair(previous: np.ndarray, current: np.ndarray) -> None:
    is_gray = previous.ndim == 2
    is_rgb = previous.ndim == 3 and previous.shape[2] == RGB_CHANNELS
    if not (is_gray or is_rgb):
        raise ValueError("RAFT 影格必須是灰階或三通道 RGB 影像")
    if previous.shape != current.shape:
        raise ValueError("前後影格尺寸必須相同")


def _to_rgb_tensor(image: np.ndarray) -> torch.Tensor:
    tensor = torch.from_numpy(image)
    if image.ndim == 2:
        return tensor.unsqueeze(0).repeat(RGB_CHANNELS, 1, 1)
    return tensor.permute(2, 0, 1)


def _to_model_input(image: torch.Tensor, device: torch.device) -> torch.Tensor:
    return image.unsqueeze(0).to(device)


def compute_farneback(previous: np.ndarray, current: np.ndarray) -> float:
    _validate_grayscale_pair(previous, current)
    try:
        flow_field = cv2.calcOpticalFlowFarneback(previous, current, None, **FARNEBACK_PARAMETERS)
    except cv2.error as error:
        raise RuntimeError(f"Farneback 計算失敗：{error}") from error
    magnitude = np.sqrt(flow_field[..., 0] ** 2 + flow_field[..., 1] ** 2)
    value = float(np.mean(magnitude))
    if not math.isfinite(value):
        raise RuntimeError("Farneback 回傳非有限位移")
    return value


def _pad_to_raft_size(image: np.ndarray) -> tuple[np.ndarray, int, int]:
    height, width = image.shape[:2]
    target_height, target_width = (
        max(RAFT_MIN_EDGE, math.ceil(edge / RAFT_EDGE_MULTIPLE) * RAFT_EDGE_MULTIPLE)
        for edge in (height, width)
    )
    if (height, width) == (target_height, target_width):
        return image, height, width
    padded = np.empty((target_height, target_width, *image.shape[2:]), dtype=image.dtype)
    padded[:height, :width] = image
    for row in range(height, target_height):
        padded[row, :width] = padded[height - 1, :width]
    for column in range(width, target_width):
        padded[:target_height, column] = padded[:target_height, width - 1]
    return padded, height, width


class RaftRunner:
    def __init__(self, device: str | torch.device | None = None) -> None:
        self.device = choose_device(device)
        self.model, self.device = load_raft_model(self.device)

    def _compute_with_model(
        self,
        model: torch.nn.Module,
        previous: np.ndarray,
        current: np.ndarray,
        device: torch.device,
    ) -> float:
        previous_padded, height, width = _pad_to_raft_size(previous)
        current_padded, _, _ = _pad_to_raft_size(current)

        transform = Raft_Small_Weights.DEFAULT.transforms()
        image1, image2 = transform(_to_rgb_tensor(previous_padded), _to_rgb_tensor(current_padded))
        image1 = _to_model_input(image1, device)
        image2 = _to_model_input(image2, device)

        with torch.inference_mode():
            predictions = model(image1, image2)
            flow_field = predictions[-1]

        flow_field = flow_field[:, :, :height, :width]
        magnitude = (
            torch.sqrt(flow_field[:, 0, :, :] ** 2 + flow_field[:, 1, :, :] ** 2).cpu().numpy()
        )
        value = float(np.mean(magnitude))
        if not math.isfinite(value):
            raise RuntimeError("RAFT 回傳非有限位移")
        return value

    def compute(self, previous: np.ndarray, current: np.ndarray) -> float:
        _validate_raft_pair(previous, current)
        try:
            return self._compute_with_model(self.model, previous, current, self.device)
        except RuntimeError as error:
            if self.device.type != Device.CUDA:
                raise
            with contextlib.suppress(RuntimeError):
                torch.cuda.empty_cache()

            try:
                cpu_model = _build_raft_model(_load_raft_state_dict(), CPU)
                warnings.warn(
                    f"CUDA RAFT 推論失敗，已改用 CPU 重算：{error}",
                    RuntimeWarning,
                    stacklevel=2,
                )
                value = self._compute_with_model(cpu_model, previous, current, CPU)
                self.model = cpu_model
                self.device = CPU
                return value
            except ModelNotReadyError:
                raise
            except RuntimeError as cpu_error:
                raise RuntimeError(f"CPU RAFT 重算仍失敗：{cpu_error}") from cpu_error
