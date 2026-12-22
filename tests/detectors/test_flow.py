import hashlib
import io
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pytest
import torch

import detectors.flow as flow
import scripts.benchmark_flow as benchmark_flow


def test_benchmark_reports_separate_flow_elapsed_times(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeCapture:
        def __init__(self) -> None:
            self.frame_count = 0

        def isOpened(self) -> bool:
            return True

        def read(self) -> tuple[bool, np.ndarray]:
            if self.frame_count >= 3:
                return False, np.empty((0, 0), dtype=np.uint8)
            self.frame_count += 1
            return True, np.zeros((129, 129, 3), dtype=np.uint8)

        def release(self) -> None:
            pass

    class FakeRunner:
        def __init__(self, device: torch.device) -> None:
            self.device = torch.device("cpu")

        def compute(self, previous: np.ndarray, current: np.ndarray) -> float:
            return 1.0

    monkeypatch.setattr(benchmark_flow.cv2, "VideoCapture", lambda path: FakeCapture())
    monkeypatch.setattr(benchmark_flow, "RaftRunner", FakeRunner)
    monkeypatch.setattr(benchmark_flow.torch.cuda, "is_available", lambda: False)
    monkeypatch.setattr(benchmark_flow, "compute_farneback", lambda previous, current: 1.0)

    result = benchmark_flow.benchmark("sample.mp4")

    assert result["farneback_elapsed_seconds"] >= 0
    assert result["raft_elapsed_seconds"] >= 0
    assert result["flow_elapsed_seconds"] >= 0
    assert result["flow_elapsed_seconds"] == pytest.approx(
        result["farneback_elapsed_seconds"] + result["raft_elapsed_seconds"]
    )


def test_missing_raft_cache_reports_model_not_ready_without_cache(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(flow.torch.hub, "get_dir", lambda: str(tmp_path))

    with pytest.raises(flow.ModelNotReadyError, match="MODEL_NOT_READY"):
        flow.load_raft_model(device="cpu")


def test_compute_horizontal_shift_for_farneback_and_raft_fallback() -> None:
    height, width = 129, 129
    rng = np.random.default_rng(42)
    first = rng.integers(0, 256, size=(height, width), dtype=np.uint8)
    second = np.roll(first, shift=-3, axis=1)

    farneback_motion = flow.compute_farneback(first, second)

    if flow.is_raft_cache_ready():
        raft_motion = flow.RaftRunner(device="cpu").compute(first, second)
    else:
        pytest.skip("RAFT 權重尚未準備")

    assert 2.5 <= farneback_motion <= 3.5
    assert 2.5 <= raft_motion <= 3.5


def test_raft_cuda_fallback_reloads_cpu_and_warns(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeCudaModel:
        def load_state_dict(self, state_dict: dict[str, torch.Tensor]) -> None:
            pass

        def to(self, device: torch.device) -> "FakeCudaModel":
            return self

        def eval(self) -> "FakeCudaModel":
            return self

        def __call__(self, image1: torch.Tensor, image2: torch.Tensor) -> list[torch.Tensor]:
            raise RuntimeError("CUDA out of memory")

    class FakeCpuModel(FakeCudaModel):
        def __call__(self, image1: torch.Tensor, image2: torch.Tensor) -> list[torch.Tensor]:
            flow_field = torch.zeros((1, 2, image1.shape[-2], image1.shape[-1]))
            flow_field[:, 0] = 3
            return [flow_field]

    first = np.zeros((129, 129), dtype=np.uint8)
    second = np.zeros((129, 129), dtype=np.uint8)
    monkeypatch.setattr(flow, "_create_raft_model", lambda: FakeCudaModel())
    monkeypatch.setattr(flow, "_load_raft_state_dict", lambda: {})
    monkeypatch.setattr(flow.torch.cuda, "is_available", lambda: True)
    monkeypatch.setattr(flow.torch.cuda, "empty_cache", lambda: None)

    runner = flow.RaftRunner(device="cpu")
    runner.model = FakeCudaModel()
    runner.device = torch.device("cuda")
    runner._cpu_model_factory = lambda: FakeCpuModel()
    call_devices: list[torch.device] = []

    def fake_compute(
        model: torch.nn.Module,
        previous: np.ndarray,
        current: np.ndarray,
        device: torch.device,
    ) -> float:
        call_devices.append(device)
        if device.type == "cuda":
            raise RuntimeError("CUDA out of memory")
        return 3.0

    monkeypatch.setattr(runner, "_compute_with_model", fake_compute)

    with pytest.warns(RuntimeWarning, match="改用 CPU"):
        motion = runner.compute(first, second)

    assert runner.device.type == "cpu"
    assert motion == pytest.approx(3.0, abs=0.01)


def test_raft_cpu_failure_is_not_replaced_by_farneback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FailingCpuModel:
        def load_state_dict(self, state_dict: dict[str, torch.Tensor]) -> None:
            pass

        def to(self, device: torch.device) -> "FailingCpuModel":
            return self

        def eval(self) -> "FailingCpuModel":
            return self

        def __call__(self, image1: torch.Tensor, image2: torch.Tensor) -> list[torch.Tensor]:
            raise RuntimeError("CPU推論失敗")

    first = np.zeros((129, 129), dtype=np.uint8)
    second = np.zeros((129, 129), dtype=np.uint8)
    monkeypatch.setattr(flow, "_create_raft_model", lambda: FailingCpuModel())
    monkeypatch.setattr(flow, "_load_raft_state_dict", lambda: {})

    runner = flow.RaftRunner(device="cpu")
    runner.model = FailingCpuModel()

    with pytest.raises(RuntimeError, match="CPU推論失敗"):
        runner.compute(first, second)


@pytest.mark.parametrize("is_color", [True, False])
def test_raft_keeps_color_channels_and_repeats_gray(
    is_color: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    received: list[torch.Tensor] = []

    class RecordingModel(torch.nn.Module):
        def load_state_dict(self, state_dict: dict[str, torch.Tensor]) -> None:
            pass

        def forward(self, image1: torch.Tensor, image2: torch.Tensor) -> list[torch.Tensor]:
            received.append(image1)
            return [torch.zeros((1, 2, *image1.shape[-2:]))]

    monkeypatch.setattr(flow, "_create_raft_model", RecordingModel)
    monkeypatch.setattr(flow, "_load_raft_state_dict", lambda: {})
    image = np.zeros((130, 140, 3), dtype=np.uint8)
    image[..., 0] = 255
    image = image if is_color else image[..., 0]

    flow.RaftRunner(device="cpu").compute(image, image)

    red, green, blue = received[0][0]
    assert received[0].shape == (1, 3, 136, 144)
    assert torch.all(red == 1)
    assert torch.all(green == (-1 if is_color else 1))
    assert torch.all(blue == (-1 if is_color else 1))


@pytest.mark.parametrize("shape", [(129, 129, 4), (129,)])
def test_raft_rejects_images_that_are_neither_gray_nor_rgb(
    shape: tuple[int, ...], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(flow, "_load_raft_state_dict", lambda: {})
    monkeypatch.setattr(flow, "_create_raft_model", lambda: MagicMock(spec=torch.nn.Module))
    image = np.zeros(shape, dtype=np.uint8)

    with pytest.raises(ValueError, match="RGB"):
        flow.RaftRunner(device="cpu").compute(image, image)


def saved_weights() -> bytes:
    buffer = io.BytesIO()
    torch.save({"weight": torch.ones(2)}, buffer)
    return buffer.getvalue()


def use_cache_with(
    filename: str, content: bytes, folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkpoints = folder / "checkpoints"
    checkpoints.mkdir()
    (checkpoints / filename).write_bytes(content)
    monkeypatch.setattr(flow.torch.hub, "get_dir", lambda: str(folder))

    def refuse_download(*arguments: object, **options: object) -> None:
        raise AssertionError("執行時不得下載權重")

    monkeypatch.setattr(flow.torch.hub, "download_url_to_file", refuse_download)


@pytest.mark.parametrize("has_hashed_name", [True, False])
def test_cached_weights_load_without_downloading(
    has_hashed_name: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    url = flow.Raft_Small_Weights.DEFAULT.url
    filename = url.rsplit("/", 1)[1]
    if has_hashed_name:
        filename = f"{hashlib.sha256(url.encode()).hexdigest()}-{filename}"
    use_cache_with(filename, saved_weights(), tmp_path, monkeypatch)

    assert torch.equal(flow._load_raft_state_dict()["weight"], torch.ones(2))


@pytest.mark.parametrize(
    "content", [b"", b"broken", saved_weights()[:-100]], ids=["empty", "broken", "truncated"]
)
def test_unreadable_weights_are_reported_as_model_not_ready(
    content: bytes, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    filename = flow.Raft_Small_Weights.DEFAULT.url.rsplit("/", 1)[1]
    use_cache_with(filename, content, tmp_path, monkeypatch)

    with pytest.raises(flow.ModelNotReadyError, match="損壞"):
        flow.load_raft_model(device="cpu")
