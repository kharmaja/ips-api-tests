from datetime import datetime
from enum import Enum

from pydantic import BaseModel, field_validator


class AlertLevel(str, Enum):
    off = "off"
    notification = "notification"
    warning = "warning"
    critical = "critical"


class GlucoseLevel(str, Enum):
    normal = "normal"
    low = "low"
    high = "high"


class BolusStatus(str, Enum):
    pump_off = "pump_off"
    limit_check = "limit_check"
    allowed = "allowed"
    with_warning = "with_warning"
    suspended = "suspended"
    blocked = "blocked"


class Alert(BaseModel):
    level: AlertLevel
    level_str: str = ""
    message: str = ""
    action_message: str = ""
    timestamp: datetime


class PumpStatus(BaseModel):
    is_on: bool | None
    current_glucose_value: float | None
    glucose_level: GlucoseLevel | None
    alert_level: AlertLevel | None
    bolus_status: BolusStatus | None
    basal_speed_pc: int | None
    manual_action_required: bool | None
    message: str | None
    action_message: str | None
    alerts_count: int = 0


class ResetBlockResponse(BaseModel):
    status: str
    message: str


class BolusDeliverResponse(BaseModel):
    status: str
    message: str


class TelemetryRequest(BaseModel):
    glucose_value: float
    glucose_unit: str
    timestamp: datetime


class TelemetryResponse(BaseModel):
    glucose_value: float | None
    glucose_unit: str | None
    timestamp: datetime | None


class SettingsRange(BaseModel):
    min_level: float
    max_level: float
    min_basal: int
    max_basal: int


class PumpSettings(BaseModel):
    low_critical_level: float
    low_warning_level: float
    low_notification_level: float
    high_notification_level: float
    high_warning_level: float
    high_critical_level: float
    user_max_basal_limit: int


class SettingsResponse(PumpSettings):
    range: SettingsRange


class ScenarioResponse(BaseModel):
    scenario_name: str
    description: str

    @field_validator("scenario_name")
    @classmethod
    def validate_scenario_name(cls, name: str) -> str:
        if not name.strip():
            raise ValueError("Имя сценария не должно быть пустым")
        return name


class StopScenarioResponse(BaseModel):
    pump_id: str


class StartScenarioResponse(StopScenarioResponse):
    scenarios_name: str
