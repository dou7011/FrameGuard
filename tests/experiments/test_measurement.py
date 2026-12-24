import shutil
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from detectors.analyzer import AnalysisResult
from detectors.errors import ErrorCode, VideoError
from experiments import measurement
from experiments.environment import Hardware
from experiments.measurement import MeasuredVideo, MeasurementCache
from tests.experiments.scenes import Scene

pytestmark = pytest.mark.usefixtures("machine_without_card")


class CountingAnalyzer:
    def __init__(self, device: str = "cpu") -> None:
        self.calls = 0
        self.device = device

    def __call__(self, path: Path) -> AnalysisResult:
        self.calls += 1
        return Scene(device=self.device).jump(60).analysis_result()


@pytest.fixture
def read_measurement_version() -> Iterator[Callable[[], str]]:
    def read() -> str:
        measurement.measurement_version.cache_clear()
        return measurement.measurement_version()

    yield read
    measurement.measurement_version.cache_clear()


@pytest.fixture
def video(tmp_path: Path) -> Path:
    path = tmp_path / "clip.mp4"
    path.write_bytes(b"video")
    return path


def test_measured_video_is_reused_without_analyzing_again(tmp_path: Path, video: Path) -> None:
    analyze = CountingAnalyzer()

    first = MeasurementCache(tmp_path / "cache", analyze).measure(video)
    second = MeasurementCache(tmp_path / "cache", analyze).measure(video)

    assert analyze.calls == 1
    assert first == second == MeasuredVideo.from_result(Scene().jump(60).analysis_result())


def test_changed_video_content_is_measured_again(tmp_path: Path, video: Path) -> None:
    analyze = CountingAnalyzer()
    cache = MeasurementCache(tmp_path / "cache", analyze)
    cache.measure(video)
    video.write_bytes(b"other")

    cache.measure(video)

    assert analyze.calls == 2


def test_changed_measurement_code_invalidates_the_cache(
    tmp_path: Path, video: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    analyze = CountingAnalyzer()
    MeasurementCache(tmp_path / "cache", analyze).measure(video)
    monkeypatch.setattr(measurement, "measurement_version", lambda: "changed")

    MeasurementCache(tmp_path / "cache", analyze).measure(video)

    assert analyze.calls == 2


@pytest.mark.parametrize("module", measurement.MEASUREMENT_MODULES)
def test_measurement_version_changes_with_each_measurement_module(
    module: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    read_measurement_version: Callable[[], str],
) -> None:
    source = Path(measurement.detectors.__file__).parent
    for name in measurement.MEASUREMENT_MODULES:
        shutil.copy(source / name, tmp_path / name)
    monkeypatch.setattr(measurement.detectors, "__file__", str(tmp_path / "__init__.py"))
    original = read_measurement_version()

    with (tmp_path / module).open("ab") as file:
        file.write(b"changed")

    assert read_measurement_version() != original


@pytest.mark.parametrize("package", measurement.MEASUREMENT_PACKAGES)
def test_measurement_version_changes_with_each_package(
    package: str, monkeypatch: pytest.MonkeyPatch, read_measurement_version: Callable[[], str]
) -> None:
    original = read_measurement_version()
    installed = measurement.package_versions()

    monkeypatch.setattr(measurement, "package_versions", lambda: {**installed, package: "changed"})

    assert read_measurement_version() != original


def test_cached_video_keeps_the_hardware_that_measured_it(
    tmp_path: Path, video: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first_card, second_card = (Hardware("cpu", gpu, "system") for gpu in ("first", "second"))
    monkeypatch.setattr(measurement, "current_hardware", lambda: first_card)
    MeasurementCache(tmp_path / "cache", CountingAnalyzer("cuda")).measure(video)
    monkeypatch.setattr(measurement, "current_hardware", lambda: second_card)

    measured = MeasurementCache(tmp_path / "cache", CountingAnalyzer("cuda")).measure(video)

    assert measured.hardware == first_card


@pytest.mark.parametrize(
    ("gpu", "device", "is_fallback"),
    [("card", "cpu", True), ("card", "cuda", False), (None, "cpu", False)],
)
def test_cpu_result_on_a_machine_with_a_card_is_a_fallback(
    gpu: str | None, device: str, is_fallback: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(measurement, "current_hardware", lambda: Hardware("cpu", gpu, "system"))

    assert Scene(device=device).measured().is_cpu_fallback == is_fallback


@pytest.mark.parametrize(("current_gpu", "calls"), [("card", 2), (None, 1)])
def test_cpu_fallback_is_measured_again_only_when_a_card_is_available(
    tmp_path: Path,
    video: Path,
    monkeypatch: pytest.MonkeyPatch,
    current_gpu: str | None,
    calls: int,
) -> None:
    analyze = CountingAnalyzer()
    monkeypatch.setattr(measurement, "current_hardware", lambda: Hardware("cpu", "card", "system"))
    MeasurementCache(tmp_path / "cache", analyze).measure(video)
    monkeypatch.setattr(
        measurement, "current_hardware", lambda: Hardware("cpu", current_gpu, "system")
    )

    MeasurementCache(tmp_path / "cache", analyze).measure(video)

    assert analyze.calls == calls


def test_every_package_that_computes_features_is_part_of_the_cache_version() -> None:
    assert measurement.package_versions().keys() >= {"scikit-image", "opencv-python-headless"}


def test_interrupted_cache_file_is_measured_again(tmp_path: Path, video: Path) -> None:
    analyze = CountingAnalyzer()
    MeasurementCache(tmp_path / "cache", analyze).measure(video)
    next((tmp_path / "cache").glob("*.json")).write_text('{"width": 64', encoding="utf-8")

    MeasurementCache(tmp_path / "cache", analyze).measure(video)

    assert analyze.calls == 2


def test_failed_analysis_is_not_cached(tmp_path: Path, video: Path) -> None:
    def fail(path: Path) -> AnalysisResult:
        raise VideoError(ErrorCode.DECODE_FAILED)

    with pytest.raises(VideoError):
        MeasurementCache(tmp_path / "cache", fail).measure(video)

    assert list((tmp_path / "cache").glob("*")) == []
