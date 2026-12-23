import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from functools import cache
from importlib.metadata import version
from pathlib import Path

import detectors
from detectors.analyzer import AnalysisResult
from detectors.events import FeatureSeries, Method
from detectors.flow import Device
from experiments.environment import Hardware, current_hardware
from experiments.files import hash_file

MEASUREMENT_PACKAGES = (
    "av",
    "numpy",
    "opencv-python-headless",
    "scikit-image",
    "torch",
    "torchvision",
)
MEASUREMENT_MODULES = ("analyzer.py", "features.py", "flow.py", "limits.py", "mp4.py", "video.py")


@dataclass(frozen=True)
class MeasuredVideo:
    width: int
    height: int
    frame_count: int
    duration_s: float
    pts_s: Sequence[float]
    diff: Sequence[float]
    ssim: Sequence[float]
    motions: Mapping[Method, Sequence[float]]
    flow_elapsed_s: Mapping[Method, float]
    total_analysis_s: float
    device: Device
    hardware: Hardware

    @property
    def is_cpu_fallback(self) -> bool:
        return self.hardware.gpu is not None and self.device == Device.CPU

    @property
    def features(self) -> FeatureSeries:
        return FeatureSeries(self.diff, self.ssim, self.motions)

    @classmethod
    def from_result(cls, result: AnalysisResult) -> "MeasuredVideo":
        return cls(
            width=result.video.width,
            height=result.video.height,
            frame_count=result.video.frame_count,
            duration_s=result.video.duration_s,
            pts_s=list(result.video.pts_s),
            diff=list(result.shared.diff),
            ssim=list(result.shared.ssim),
            motions={method: list(item.motion) for method, item in result.methods.items()},
            flow_elapsed_s={method: item.flow_elapsed_s for method, item in result.methods.items()},
            total_analysis_s=result.timing.total_analysis_s,
            device=result.methods[Method.RAFT_SMALL].device,
            hardware=current_hardware(),
        )

    @classmethod
    def from_document(cls, document: Mapping[str, object]) -> "MeasuredVideo":
        by_method = {
            name: {Method(method): value for method, value in document[name].items()}
            for name in ("motions", "flow_elapsed_s")
        }
        hardware = Hardware(**document["hardware"])
        return cls(
            **{**document, **by_method, "hardware": hardware, "device": Device(document["device"])}
        )


def package_versions() -> dict[str, str]:
    return {package: version(package) for package in MEASUREMENT_PACKAGES}


@cache
def measurement_version() -> str:
    digest = hashlib.sha256()
    folder = Path(detectors.__file__).parent
    for name in MEASUREMENT_MODULES:
        digest.update((folder / name).read_bytes())
    for package, installed in package_versions().items():
        digest.update(f"{package}={installed}".encode())
    return digest.hexdigest()


class MeasurementCache:
    def __init__(self, folder: Path, analyze: Callable[[Path], AnalysisResult]) -> None:
        self.folder = folder
        self.analyze = analyze

    def measure(self, path: Path) -> MeasuredVideo:
        cached_path = self.folder / f"{self._key(path)}.json"
        cached = self._load(cached_path)
        if cached and not self._can_retry_on_card(cached):
            return cached
        measured = MeasuredVideo.from_result(self.analyze(path))
        self._save(cached_path, measured)
        return measured

    @staticmethod
    def _can_retry_on_card(measured: MeasuredVideo) -> bool:
        return measured.is_cpu_fallback and current_hardware().gpu is not None

    def _key(self, path: Path) -> str:
        return hashlib.sha256(f"{hash_file(path)}:{measurement_version()}".encode()).hexdigest()

    def _load(self, path: Path) -> MeasuredVideo | None:
        if not path.is_file():
            return None
        try:
            return MeasuredVideo.from_document(json.loads(path.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, KeyError, TypeError):
            return None

    def _save(self, path: Path, measured: MeasuredVideo) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(measured), allow_nan=False), encoding="utf-8")
