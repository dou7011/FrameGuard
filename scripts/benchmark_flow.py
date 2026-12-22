import argparse
import json
import sys
import time

import cv2
import torch

from detectors.flow import RaftRunner, compute_farneback


def benchmark(video_path: str) -> dict[str, object]:
    capture = cv2.VideoCapture(video_path)
    if not capture.isOpened():
        raise ValueError("無法開啟指定短片")

    frames: list = []
    while True:
        success, frame = capture.read()
        if not success:
            break
        frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
    capture.release()
    if len(frames) < 2:
        raise ValueError("短片至少需要兩個影格")

    load_started = time.perf_counter()
    runner = RaftRunner(device="cuda" if torch.cuda.is_available() else "cpu")
    model_load_seconds = time.perf_counter() - load_started

    farneback_values: list[float] = []
    raft_values: list[float] = []
    farneback_elapsed = 0.0
    raft_elapsed = 0.0
    for previous, current in zip(frames, frames[1:], strict=False):
        farneback_started = time.perf_counter()
        farneback_values.append(compute_farneback(previous, current))
        farneback_elapsed += time.perf_counter() - farneback_started

        raft_started = time.perf_counter()
        raft_values.append(runner.compute(previous, current))
        if runner.device.type == "cuda":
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
            "farneback": farneback_values,
            "raft_small": raft_values,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    args = parser.parse_args()
    try:
        print(json.dumps(benchmark(args.video), ensure_ascii=False))
        return 0
    except Exception as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
