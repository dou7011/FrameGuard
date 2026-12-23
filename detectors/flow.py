import contextlib
import hashlib
import math
import os
import warnings
import zipfile
from pathlib import Path

import cv2
import numpy as np
import torch
from torchvision.models.optical_flow import Raft_Small_Weights, raft_small

RGB_CHANNELS = 3


class ModelNotReadyError(RuntimeError):
    pass


def _cache_path() -> Path:
    weights = Raft_Small_Weights.DEFAULT
    checkpoint_dir = Path(torch.hub.get_dir()) / "checkpoints"
    plain_path = checkpoint_dir / os.path.basename(weights.url)
    if plain_path.is_file():
        return plain_path
    url_hash = hashlib.sha256(weights.url.encode()).hexdigest()
    filename = f"{url_hash}-{os.path.basename(weights.url)}"
    return checkpoint_dir / filename


def is_raft_cache_ready() -> bool:
    return _cache_path().is_file()


def _create_raft_model() -> torch.nn.Module:
    return raft_small(weights=None, progress=False)


def _load_raft_state_dict() -> dict[str, torch.Tensor]:
    cache_path = _cache_path()
    if not cache_path.is_file():
        raise ModelNotReadyError(
            "MODEL_NOT_READY：RAFT Small 權重尚未準備。請執行 python -m scripts.prepare_model"
        )
    try:
        if not zipfile.is_zipfile(cache_path):
            raise EOFError("權重檔不是完整的 PyTorch 檔案")
        return torch.hub.load_state_dict_from_url(
            Raft_Small_Weights.DEFAULT.url,
            map_location="cpu",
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
        if device.type == "cuda" and torch.cuda.is_available():
            return device
        if device.type == "cpu":
            return device
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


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
        if selected_device.type != "cuda":
            raise
        warnings.warn(f"CUDA 無法載入 RAFT 模型，已改用 CPU：{error}", RuntimeWarning, stacklevel=2)
    cpu = torch.device("cpu")
    return _build_raft_model(state_dict, cpu), cpu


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


def compute_farneback(previous: np.ndarray, current: np.ndarray) -> float:
    _validate_grayscale_pair(previous, current)
    previous_gray = previous if previous.dtype == np.uint8 else previous.astype(np.uint8)
    current_gray = current if current.dtype == np.uint8 else current.astype(np.uint8)
    flow_field = cv2.calcOpticalFlowFarneback(
        previous_gray,
        current_gray,
        None,
        0.5,
        3,
        15,
        3,
        5,
        1.2,
        0,
    )
    magnitude = np.sqrt(flow_field[..., 0] ** 2 + flow_field[..., 1] ** 2)
    value = float(np.mean(magnitude))
    if not math.isfinite(value):
        raise RuntimeError("Farneback 回傳非有限位移")
    return value


def _pad_to_raft_size(image: np.ndarray) -> tuple[np.ndarray, int, int]:
    height, width = image.shape[:2]
    target_height = max(128, math.ceil(height / 8) * 8)
    target_width = max(128, math.ceil(width / 8) * 8)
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
        self._cpu_model_factory = lambda: _create_raft_model()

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
        image1 = _to_rgb_tensor(previous_padded)
        image2 = _to_rgb_tensor(current_padded)
        image1, image2 = transform(image1, image2)
        image1 = image1.unsqueeze(0).to(device)
        image2 = image2.unsqueeze(0).to(device)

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
            if self.device.type != "cuda":
                raise
            with contextlib.suppress(RuntimeError):
                torch.cuda.empty_cache()

            try:
                state_dict = _load_raft_state_dict()
                cpu_model = self._cpu_model_factory()
                cpu_model.load_state_dict(state_dict)
                cpu_model.eval()
                cpu_model.to("cpu")
                warnings.warn(
                    f"CUDA RAFT 推論失敗，已改用 CPU 重算：{error}",
                    RuntimeWarning,
                    stacklevel=2,
                )
                value = self._compute_with_model(cpu_model, previous, current, torch.device("cpu"))
                self.model = cpu_model
                self.device = torch.device("cpu")
                return value
            except (RuntimeError, torch.cuda.OutOfMemoryError) as cpu_error:
                raise RuntimeError(f"CPU RAFT 重算仍失敗：{cpu_error}") from cpu_error
