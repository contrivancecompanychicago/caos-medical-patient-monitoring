import pytest

from app.alerts import evaluate
from app.config import Settings
from app.schemas import Telemetry


@pytest.mark.parametrize(
    "hr,spo2,codes",
    [(250, 25, []), (251, 25, ["DEMO_HR_HIGH"]),
     (250, 24, ["DEMO_SPO2_LOW"]), (251, 24, ["DEMO_HR_HIGH", "DEMO_SPO2_LOW"])],
)
def test_demo_rules(hr, spo2, codes):
    sample = Telemetry(synthetic=True, stream_id="SIM-1", heart_rate_bpm=hr, spo2_percent=spo2)
    assert [a.code for a in evaluate(sample, Settings())] == codes
