import os
from pathlib import Path

from pydantic import BaseModel, Field, model_validator


class Settings(BaseModel):
    audit_path: Path = Path("data/audit.jsonl")
    # Deliberately artificial software-test boundaries, not clinical limits.
    demo_hr_high: float = Field(default=250, gt=0, le=1000)
    demo_spo2_low: float = Field(default=25, ge=0, le=100)
    max_streams: int = Field(default=100, ge=1, le=1000)

    @model_validator(mode="after")
    def check_path(self):
        if self.audit_path.suffix != ".jsonl":
            raise ValueError("Audit path must end in .jsonl")
        return self

    @classmethod
    def from_env(cls):
        return cls.model_validate({
            field: os.environ[f"CAOS_{field.upper()}"]
            for field in cls.model_fields
            if f"CAOS_{field.upper()}" in os.environ
        })
