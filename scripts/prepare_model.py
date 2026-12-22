import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch
from torchvision.models.optical_flow import Raft_Small_Weights

from detectors.flow import RaftRunner, _cache_path


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    weights = Raft_Small_Weights.DEFAULT
    try:
        weights.get_state_dict(check_hash=True, progress=True)
        cache_path = _cache_path()
        weight_hash = hashlib.sha256(cache_path.read_bytes()).hexdigest()
    except Exception as error:
        print(f"RAFT 權重準備失敗：{error}")
        return 1

    rng = np.random.default_rng(42)
    first = rng.integers(0, 256, size=(129, 129), dtype=np.uint8)
    second = np.roll(first, shift=-3, axis=1)

    try:
        motion = RaftRunner(device="cpu").compute(first, second)
    except Exception as error:
        print(f"RAFT 合成影格推論失敗：{error}")
        return 1

    metadata = {
        "weights": "Raft_Small_Weights.DEFAULT",
        "torch": torch.__version__,
        "torchvision": __import__("torchvision").__version__,
        "source_url": weights.url,
        "sha256": weight_hash,
        "offline_synthetic_motion": motion,
    }
    output = Path("models") / "raft_small_metadata.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
