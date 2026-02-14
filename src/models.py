"""
Data models for Energy Monitor.

Pydantic models for type-safe data handling throughout the application.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class AlertType(str, Enum):
    """Power Guard alert severity levels."""
    
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class MeterStatus(str, Enum):
    """Meter connection status."""
    
    OK = "OK"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    STALE = "STALE"
    OFFLINE = "OFFLINE"
    ERROR = "ERROR"


class MeterConfig(BaseModel):
    """Energy meter configuration from database."""
    
    id: int
    ip_address: str
    name: str
    location: Optional[str] = None
    contracted_power_kw: float = Field(gt=0)
    modbus_unit_id: int = Field(default=1, ge=1, le=247)
    modbus_port: int = Field(default=502)
    is_active: bool = True
    last_seen: Optional[datetime] = None
    last_error: Optional[str] = None
    
    @property
    def address(self) -> tuple[str, int]:
        """Return (host, port) tuple for Modbus connection."""
        return (str(self.ip_address), self.modbus_port)
    
    model_config = ConfigDict(from_attributes=True)


class MeterCreate(BaseModel):
    """Data for creating a new meter."""
    
    ip_address: str
    name: str
    location: Optional[str] = None
    contracted_power_kw: float = Field(gt=0)
    modbus_unit_id: int = Field(default=1, ge=1, le=247)
    modbus_port: int = Field(default=502, ge=1, le=65535)
    is_active: bool = True


class MeterUpdate(BaseModel):
    """Data for updating an existing meter."""
    
    ip_address: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None
    contracted_power_kw: Optional[float] = Field(None, gt=0)
    modbus_unit_id: Optional[int] = Field(None, ge=1, le=247)
    modbus_port: Optional[int] = Field(None, ge=1, le=65535)
    is_active: Optional[bool] = None


class PowerReading(BaseModel):
    """Real-time power reading from meter."""
    
    meter_id: int
    meter_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    active_power_kw: float = Field(ge=0, description="Instantaneous active power in kW")
    
    model_config = ConfigDict(from_attributes=True)


class EnergyReading(BaseModel):
    """Energy counter reading from meter (for archiving)."""
    
    meter_id: int
    meter_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    active_energy_import_kwh: float = Field(ge=0, description="Active energy imported in kWh")
    reactive_energy_ind_kvarh: float = Field(ge=0, description="Inductive reactive energy in kVArh")
    reactive_energy_cap_kvarh: float = Field(ge=0, description="Capacitive reactive energy in kVArh")
    
    model_config = ConfigDict(from_attributes=True)


class Measurement(BaseModel):
    """15-minute measurement record for database storage."""
    
    time: datetime
    meter_id: int
    active_energy_import_kwh: float = Field(default=0.0)
    reactive_energy_ind_kvarh: Optional[float] = Field(default=0.0)
    reactive_energy_cap_kvarh: Optional[float] = Field(default=0.0)
    avg_power_15min_kw: Optional[float] = None
    max_power_15min_kw: Optional[float] = None
    
    model_config = ConfigDict(from_attributes=True)


class PowerForecast(BaseModel):
    """Power Guard forecast calculation result."""
    
    meter_id: int
    meter_name: str
    current_power_kw: float
    energy_used_kwh: float = Field(description="Energy consumed in current 15-min window")
    time_remaining_seconds: int = Field(description="Seconds until end of billing window")
    forecast_energy_kwh: float = Field(description="Predicted energy at window end")
    contracted_limit_kw: float
    usage_percent: float = Field(description="Forecast vs limit percentage")
    alert_type: Optional[AlertType] = None
    
    @property
    def is_warning(self) -> bool:
        """Check if forecast exceeds warning threshold."""
        return self.alert_type == AlertType.WARNING
    
    @property
    def is_critical(self) -> bool:
        """Check if forecast exceeds critical threshold."""
        return self.alert_type == AlertType.CRITICAL
    
    @property
    def needs_alert(self) -> bool:
        """Check if any alert should be triggered."""
        return self.alert_type is not None


class AlertEvent(BaseModel):
    """Power Guard alert event for logging and notifications."""
    
    id: Optional[int] = None
    time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    meter_id: int
    meter_name: str
    current_power_kw: float
    forecast_energy_kwh: float
    contracted_limit_kw: float
    time_remaining_seconds: Optional[int] = None
    alert_type: AlertType
    notified_email: bool = False
    notified_telegram: bool = False
    acknowledged: bool = False
    
    def format_message(self) -> str:
        """Format alert as human-readable message."""
        emoji = "⚠️" if self.alert_type == AlertType.WARNING else "🚨"
        return (
            f"{emoji} POWER GUARD {self.alert_type.value}\n\n"
            f"Licznik: {self.meter_name}\n"
            f"Moc aktualna: {self.current_power_kw:.1f} kW\n"
            f"Prognoza energii: {self.forecast_energy_kwh:.2f} kWh\n"
            f"Limit umowny: {self.contracted_limit_kw:.1f} kW\n"
            f"Czas do końca okna: {self.time_remaining_seconds // 60} min {self.time_remaining_seconds % 60} s\n"
            f"\nCzas: {self.time.strftime('%Y-%m-%d %H:%M:%S')}"
        )
    
    model_config = ConfigDict(from_attributes=True)


class MeterLiveStatus(BaseModel):
    """Live meter status for dashboard."""
    
    meter_id: int
    name: str
    ip_address: str
    location: Optional[str] = None
    limit_kw: float
    current_power_kw: float
    last_reading_time: Optional[datetime] = None
    usage_percent: float
    status: MeterStatus
    
    model_config = ConfigDict(from_attributes=True)


# --- Reporting Module Models ---

class ReportGranularity(str, Enum):
    """Time bucket granularity for reports."""
    FIFTEEN_MIN = "15m"
    ONE_HOUR = "1h"
    ONE_DAY = "1d"
    ONE_WEEK = "1w"


class ReportRequest(BaseModel):
    """Parameters for generating an energy report."""
    meter_ids: list[int] = Field(min_length=1, description="List of meter IDs to aggregate")
    date_from: datetime
    date_to: datetime
    granularity: ReportGranularity = ReportGranularity.ONE_HOUR
    rate_pln_per_kwh: float = Field(default=0.60, gt=0, description="Energy cost rate")


class ReportDataPoint(BaseModel):
    """Single aggregated data point for the chart/table."""
    time: datetime
    active_energy_kwh: float = Field(description="Consumed energy in this bucket (delta)")
    cost_pln: float = Field(description="Calculated cost")
    avg_power_kw: Optional[float] = Field(None, description="Average power in this bucket")
    min_power_kw: Optional[float] = None
    max_power_kw: Optional[float] = None


class ReportResponse(BaseModel):
    """Full report response."""
    device_name: str
    period_start: datetime
    period_end: datetime
    total_energy_kwh: float
    total_cost_pln: float
    max_power_kw: float
    data: list[ReportDataPoint]


class AppSettings(BaseModel):
    """Global application settings."""
    energy_price_kwh: float = Field(description="Price per kWh")
    currency: str = Field(default="PLN")


class AppSettingsUpdate(BaseModel):
    """Update model for settings."""
    energy_price_kwh: float = Field(gt=0, description="New price per kWh")


class MeterGroupCreate(BaseModel):
    """Payload for creating a meter group."""
    name: str = Field(min_length=1)
    meter_ids: list[int]


class MeterGroup(BaseModel):
    """Meter group definition."""
    id: int
    name: str
    meter_ids: list[int]

    model_config = ConfigDict(from_attributes=True)


class MeterTestRequest(BaseModel):
    """Payload for testing meter connection."""
    ip_address: str
    modbus_port: int = Field(default=502, ge=1, le=65535)
    modbus_unit_id: int = Field(default=1, ge=1, le=247)


# --- System Events Models ---

class EventSeverity(str, Enum):
    """Severity levels for system events."""
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class SystemEventType(str, Enum):
    """Codes for various system events."""
    SYSTEM_STARTUP = "SYSTEM_STARTUP"
    COMM_LOST = "COMM_LOST"
    COMM_RESTORED = "COMM_RESTORED"
    DB_MAINTENANCE = "DB_MAINTENANCE"


class SystemEvent(BaseModel):
    """Represents a single system event or log entry."""
    time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source_type: str  # "METER" or "SYSTEM"
    source_id: Optional[int] = None
    event_type: SystemEventType
    severity: EventSeverity
    message: Optional[str] = None
    duration_sec: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


# --- Authentication Models ---

class UserRole(str, Enum):
    """User access roles."""
    ADMIN = "admin"
    OBSERVER = "observer"


class UserBase(BaseModel):
    """Base user data."""
    username: str
    full_name: Optional[str] = None
    role: UserRole = UserRole.OBSERVER
    is_active: bool = True


class UserCreate(UserBase):
    """Data for creating a new user."""
    password: str


class UserUpdate(BaseModel):
    """Data for updating a user."""
    full_name: Optional[str] = None
    password: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserInDB(UserBase):
    """User data as stored in database."""
    id: int
    hashed_password: str
    created_at: datetime
    last_login: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class User(UserBase):
    """User data for API responses (excludes sensitive info)."""
    id: int
    created_at: datetime
    last_login: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    """Authentication token response."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Payload data embedded in the JWT token."""
    username: Optional[str] = None
    role: Optional[UserRole] = None
