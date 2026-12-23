import json
import pickle
from pathlib import Path

import numpy as np
import torch
import torchvision
from torchvision.models.optical_flow import Raft_Small_Weights

from detectors.console import use_utf8_output
from detectors.flow import Device, RaftRunner, raft_cache_path
from experiments.files import hash_file

METADATA_PATH = Path("models") / "raft_small_metadata.json"


class WeightsMismatchError(Exception):
    pass


def _require_official_weights(path: Path, url: str) -> str:
    weight_hash = hash_file(path)
    expected_prefix = Path(url).stem.rpartition("-")[2]
    if not weight_hash.startswith(expected_prefix):
        raise WeightsMismatchError(f"內容與官方版本不同，請刪除 {path} 後再執行一次。")
    return weight_hash


def main() -> int:
    use_utf8_output()
    weights = Raft_Small_Weights.DEFAULT
    cache_path = raft_cache_path()
    try:
        if cache_path.is_file():
            _require_official_weights(cache_path, weights.url)
        weights.get_state_dict(check_hash=True, progress=True)
        weight_hash = _require_official_weights(raft_cache_path(), weights.url)
    except (WeightsMismatchError, OSError, RuntimeError, EOFError, pickle.UnpicklingError) as error:
        print(f"RAFT 權重準備失敗：{error}")
        return 1

    rng = np.random.default_rng(42)
    first = rng.integers(0, 256, size=(129, 129), dtype=np.uint8)
    second = np.roll(first, shift=-3, axis=1)

    try:
        motion = RaftRunner(device=Device.CPU).compute(first, second)
    except RuntimeError as error:
        print(f"RAFT 合成影格推論失敗：{error}")
        return 1

    metadata = {
        "weights": str(weights),
        "torch": torch.__version__,
        "torchvision": torchvision.__version__,
        "source_url": weights.url,
        "sha256": weight_hash,
        "offline_synthetic_motion": motion,
    }
    METADATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    METADATA_PATH.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
