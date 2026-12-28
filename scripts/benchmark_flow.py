import argparse
import json
import sys
import time
from pathlib import Path

import torch

from detectors.console import print_file_error, use_utf8_output
from detectors.errors import VideoError
from detectors.events import Method
from detectors.flow import Device, RaftRunner, compute_farneback
from detectors.video import iter_frames


def benchmark(video_path: Path) -> dict[str, object]:
    frames = list(iter_frames(video_path))
    if len(frames) < 2:
        raise ValueError("短片至少需要兩個影格")

    load_started = time.perf_counter()
    runner = RaftRunner()
    model_load_seconds = time.perf_counter() - load_started

    farneback_values: list[float] = []
    raft_values: list[float] = []
    farneback_elapsed = 0.0
    raft_elapsed = 0.0
    for previous, current in zip(frames, frames[1:], strict=False):
        farneback_started = time.perf_counter()
        farneback_values.append(compute_farneback(previous.gray, current.gray))
        farneback_elapsed += time.perf_counter() - farneback_started

        raft_started = time.perf_counter()
        raft_values.append(runner.compute(previous.rgb, current.rgb))
        if runner.device.type == Device.CUDA:
            torch.cuda.synchronize()
        raft_elapsed += time.perf_counter() - raft_started
    flow_elapsed = farneback_elapsed + raft_elapsed
    pair_count = len(frames) - 1

    return {
        "device": runner.device.type,
        "model_load_seconds": model_load_seconds,
        "farneback_elapsed_seconds": farneback_elapsed,
        "raft_elapsed_seconds": raft_elapsed,
        "flow_elapsed_seconds": flow_elapsed,
        "flow_pairs_per_second": pair_count / flow_elapsed if flow_elapsed > 0 else 0.0,
        "methods": {
            Method.FARNEBACK: farneback_values,
            Method.RAFT_SMALL: raft_values,
        },
    }


def main() -> int:
    use_utf8_output()
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(benchmark(args.video), ensure_ascii=False))
        return 0
    except OSError as error:
        print_file_error(error, "請確認影片路徑與讀取權限後再試。")
        return 1
    except (VideoError, ValueError, RuntimeError) as error:
        print(f"量測未完成：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
