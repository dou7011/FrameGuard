from collections.abc import Iterable
from fractions import Fraction
from pathlib import Path

import av
import numpy as np

VIDEO_CODEC = "libx264"
PRESET = "veryfast"
CRF = 18
PIXEL_FORMAT = "yuv420p"


def encode_h264(path: Path, images: Iterable[np.ndarray], rate: Fraction) -> None:
    with av.open(str(path), "w", options={"movflags": "faststart"}) as container:
        stream = container.add_stream(
            VIDEO_CODEC, rate=rate, options={"crf": str(CRF), "preset": PRESET}
        )
        stream.pix_fmt = PIXEL_FORMAT
        stream.codec_context.time_base = 1 / rate
        for index, image in enumerate(images):
            if index == 0:
                stream.height, stream.width = image.shape[:2]
            frame = av.VideoFrame.from_ndarray(image, format="rgb24")
            frame.pts = index
            frame.time_base = 1 / rate
            container.mux(stream.encode(frame))
        container.mux(stream.encode())
