import hashlib
import io
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pytest
import torch

import detectors.flow as flow
import scripts.benchmark_flow as benchmark_flow
from tests.video_factory import write_video

FlowShapes = dict[str, set[tuple[int, ...]]]


@pytest.fixture
def flow_shapes(monkeypatch: pytest.MonkeyPatch) -> FlowShapes:
    shapes: FlowShapes = {"farneback": set(), "raft_small": set()}

    class FakeRunner:
        device = torch.device("cpu")

        def compute(self, previous: np.ndarray, current: np.ndarray) -> float:
            shapes["raft_small"].add(current.shape)
            return 1.0

    def fake_farneback(previous: np.ndarray, current: np.ndarray) -> float:
        shapes["farneback"].add(current.shape)
        return 1.0

    monkeypatch.setattr(benchmark_flow, "RaftRunner", FakeRunner)
    monkeypatch.setattr(benchmark_flow, "compute_farneback", fake_farneback)
    return shapes


def test_benchmark_measures_the_same_frames_as_the_product(
    tmp_path: Path, flow_shapes: FlowShapes
) -> None:
    path = write_video(tmp_path / "clip.mp4", 20, size=(640, 360))

    result = benchmark_flow.benchmark(path)

    assert flow_shapes == {"farneback": {(180, 320)}, "raft_small": {(180, 320, 3)}}
    assert [len(values) for values in result["methods"].values()] == [19, 19]


@pytest.mark.usefixtures("flow_shapes")
def test_benchmark_total_time_is_the_sum_of_both_flows(tmp_path: Path) -> None:
    result = benchmark_flow.benchmark(write_video(tmp_path / "clip.mp4", 20))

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


class FakeRaftModel:
    def __init__(self, load_error: RuntimeError | None = None) -> None:
        self.load_error = load_error
        self.device = "cpu"

    def load_state_dict(self, state_dict: dict[str, torch.Tensor]) -> None:
        pass

    def eval(self) -> "FakeRaftModel":
        return self

    def to(self, device: str | torch.device) -> "FakeRaftModel":
        self.device = torch.device(device).type
        if self.load_error and self.device == "cuda":
            raise self.load_error
        return self


def use_fake_cuda(monkeypatch: pytest.MonkeyPatch, load_error: RuntimeError | None = None) -> None:
    monkeypatch.setattr(flow, "_create_raft_model", lambda: FakeRaftModel(load_error))
    monkeypatch.setattr(flow, "_load_raft_state_dict", lambda: {})
    monkeypatch.setattr(flow.torch.cuda, "is_available", lambda: True)
    monkeypatch.setattr(flow.torch.cuda, "empty_cache", lambda: None)


@pytest.mark.parametrize(
    "error",
    [
        torch.cuda.OutOfMemoryError("CUDA out of memory"),
        RuntimeError("no kernel image is available"),
    ],
    ids=["out_of_memory", "unsupported_card"],
)
def test_raft_falls_back_to_cpu_when_the_card_cannot_load_the_model(
    error: RuntimeError, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_fake_cuda(monkeypatch, load_error=error)

    with pytest.warns(RuntimeWarning, match="改用 CPU"):
        runner = flow.RaftRunner()

    assert runner.device.type == "cpu"
    assert runner.model.device == "cpu"


def test_raft_load_failure_on_cpu_is_not_hidden(monkeypatch: pytest.MonkeyPatch) -> None:
    class BrokenModel(FakeRaftModel):
        def to(self, device: str | torch.device) -> "FakeRaftModel":
            raise RuntimeError("CPU載入失敗")

    monkeypatch.setattr(flow, "_create_raft_model", BrokenModel)
    monkeypatch.setattr(flow, "_load_raft_state_dict", lambda: {})

    with pytest.raises(RuntimeError, match="CPU載入失敗"):
        flow.RaftRunner(device="cpu")


def test_raft_falls_back_to_cpu_for_cudnn_errors_even_if_memory_cannot_be_released(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    use_fake_cuda(monkeypatch)
    runner = flow.RaftRunner()

    def fake_compute(
        model: FakeRaftModel, previous: np.ndarray, current: np.ndarray, device: torch.device
    ) -> float:
        if device.type == "cuda":
            raise RuntimeError("cuDNN error: CUDNN_STATUS_EXECUTION_FAILED")
        return 3.0

    def fail_to_release() -> None:
        raise RuntimeError("CUDA error: unknown error")

    monkeypatch.setattr(runner, "_compute_with_model", fake_compute)
    monkeypatch.setattr(flow.torch.cuda, "empty_cache", fail_to_release)
    image = np.zeros((129, 129), dtype=np.uint8)

    with pytest.warns(RuntimeWarning, match="改用 CPU"):
        assert runner.compute(image, image) == 3.0
    assert runner.device.type == "cpu"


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
