from datetime import datetime
from enum import Enum

from pydantic import BaseModel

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
