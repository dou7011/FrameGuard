import pytest

from experiments import measurement
from experiments.environment import Hardware


@pytest.fixture
def machine_without_card(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(measurement, "current_hardware", lambda: Hardware("cpu", None, "system"))
