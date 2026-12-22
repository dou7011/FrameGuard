from pathlib import Path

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
