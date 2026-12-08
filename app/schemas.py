from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Telemetry(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    synthetic: Literal[True]
    stream_id: str = Field(pattern=r"^SIM-[0-9]{1,6}$")
    heart_rate_bpm: float = Field(ge=0, le=1000)
    spo2_percent: float = Field(ge=0, le=100)


class Alert(BaseModel):
    stream_id: str
    code: Literal["DEMO_HR_HIGH", "DEMO_SPO2_LOW"]
    message: str = "Artificial demonstration rule only; not clinical advice."
