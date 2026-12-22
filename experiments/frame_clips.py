import argparse
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np

from detectors.console import print_file_error, use_utf8_output
from experiments.encoding import encode_h264
from experiments.reasons import OUTPUT_FILE_ADVICE

CLIP_RATES = {
    "frame_number_25.mp4": Fraction(25),
    "frame_number_30.mp4": Fraction(30),
    "frame_number_29_97.mp4": Fraction(30_000, 1001),
}
CLIP_WIDTH = 640
CLIP_HEIGHT = 360
NUMBER_DIGITS = 4
NUMBER_FONT = cv2.FONT_HERSHEY_SIMPLEX
NUMBER_SCALE = 6.0
NUMBER_THICKNESS = 14
NUMBER_ORIGIN = (60, 220)
LABEL_ORIGIN = (64, 300)
MARKER_WIDTH = 16


def _render_frame(index: int, frame_count: int, rate: Fraction) -> np.ndarray:
    image = np.zeros((CLIP_HEIGHT, CLIP_WIDTH, 3), dtype=np.uint8)
    cv2.putText(
        image,
        f"{index:0{NUMBER_DIGITS}d}",
        NUMBER_ORIGIN,
        NUMBER_FONT,
        NUMBER_SCALE,
        (255, 255, 255),
        NUMBER_THICKNESS,
        cv2.LINE_AA,
    )
    label = f"{float(rate):.2f} FPS  {float(index / rate):.3f} s"
    cv2.putText(image, label, LABEL_ORIGIN, NUMBER_FONT, 1.0, (255, 220, 0), 2, cv2.LINE_AA)
    left = index * (CLIP_WIDTH - MARKER_WIDTH) // max(1, frame_count - 1)
    image[CLIP_HEIGHT - 24 :, left : left + MARKER_WIDTH] = (0, 200, 120)
    return image


def write_frame_clips(output_dir: Path, seconds: int = 10) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, rate in CLIP_RATES.items():
        frame_count = round(seconds * rate)
        path = output_dir / name
        encode_h264(
            path, (_render_frame(index, frame_count, rate) for index in range(frame_count)), rate
        )
        paths.append(path)
    return paths


def main(argv: Sequence[str] | None = None) -> int:
    use_utf8_output()
    parser = argparse.ArgumentParser(description="產生帶可見幀號的播放器驗收片")
    parser.add_argument("--output", type=Path, required=True, help="輸出資料夾")
    args = parser.parse_args(argv)
    try:
        paths = write_frame_clips(args.output)
    except OSError as error:
        print_file_error(error, OUTPUT_FILE_ADVICE)
        return 1
    for path in paths:
        print(f"已產生 {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
