import json
from pathlib import Path

import pytest

import scripts.prepare_model as prepare_model


class FakeWeights:
    url = "https://example.test/raft_small_C_T_V2-01064c6d.pth"

    def __init__(self) -> None:
        self.load_count = 0

    def __str__(self) -> str:
        return "Raft_Small_Weights.C_T_V2"

    def get_state_dict(self, **options: object) -> dict[str, object]:
        self.load_count += 1
        return {}


class FakeRunner:
    def __init__(self, device: str) -> None:
        self.device = device

    def compute(self, first: object, second: object) -> float:
        return 3.0


@pytest.fixture
def weights(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FakeWeights:
    fake = FakeWeights()
    cache_path = tmp_path / "raft.pth"
    cache_path.write_bytes(b"weights")
    monkeypatch.setattr(prepare_model, "Raft_Small_Weights", type("Weights", (), {"DEFAULT": fake}))
    monkeypatch.setattr(prepare_model, "raft_cache_path", lambda: cache_path)
    monkeypatch.setattr(prepare_model, "RaftRunner", FakeRunner)
    monkeypatch.setattr(prepare_model, "METADATA_PATH", tmp_path / "models" / "metadata.json")
    return fake


def test_cached_weights_with_other_content_are_rejected_before_loading(
    weights: FakeWeights, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(prepare_model, "hash_file", lambda path: "e94d7ad9" + "0" * 56)

    assert prepare_model.main() == 1

    assert weights.load_count == 0
    assert "官方版本不同" in capsys.readouterr().out
    assert not prepare_model.METADATA_PATH.exists()


def test_metadata_names_the_resolved_weights_version(
    weights: FakeWeights, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(prepare_model, "hash_file", lambda path: "01064c6d" + "0" * 56)

    assert prepare_model.main() == 0

    metadata = json.loads(prepare_model.METADATA_PATH.read_text(encoding="utf-8"))
    assert metadata["weights"] == "Raft_Small_Weights.C_T_V2"
    assert metadata["sha256"].startswith("01064c6d")
