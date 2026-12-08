from app.config import Settings
from app.schemas import Alert, Telemetry


def evaluate(sample: Telemetry, settings: Settings) -> list[Alert]:
    alerts = []
    if sample.heart_rate_bpm > settings.demo_hr_high:
        alerts.append(Alert(stream_id=sample.stream_id, code="DEMO_HR_HIGH"))
    if sample.spo2_percent < settings.demo_spo2_low:
        alerts.append(Alert(stream_id=sample.stream_id, code="DEMO_SPO2_LOW"))
    return alerts
