"""
Data models for Energy Monitor.

Pydantic models for type-safe data handling throughout the application.
"""

import ipaddress
from datetime import datetime, timedelta, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class AlertType(str, Enum):
    """Power Guard alert severity levels."""

    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    COMM_LOST = "COMM_LOST"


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
    location: str | None = None
    contracted_power_kw: float = Field(gt=0)
    modbus_unit_id: int = Field(default=1, ge=1, le=247)
    modbus_port: int = Field(default=502)
    is_active: bool = True
    last_seen: datetime | None = None
    last_error: str | None = None
    parent_meter_id: int | None = None

    @property
    def address(self) -> tuple[str, int]:
        """Return (host, port) tuple for Modbus connection."""
        return (str(self.ip_address), self.modbus_port)

    model_config = ConfigDict(from_attributes=True)


class MeterCreate(BaseModel):
    """Data for creating a new meter."""

    ip_address: str
    name: str
    location: str | None = None
    contracted_power_kw: float = Field(gt=0)
    modbus_unit_id: int = Field(default=1, ge=1, le=247)
    modbus_port: int = Field(default=502, ge=1, le=65535)
    is_active: bool = True
    parent_meter_id: int | None = None


class MeterUpdate(BaseModel):
    """Data for updating an existing meter."""

    ip_address: str | None = None
    name: str | None = None
    location: str | None = None
    contracted_power_kw: float | None = Field(None, gt=0)
    modbus_unit_id: int | None = Field(None, ge=1, le=247)
    modbus_port: int | None = Field(None, ge=1, le=65535)
    is_active: bool | None = None
    parent_meter_id: int | None = None


class PowerReading(BaseModel):
    """Real-time power reading from meter."""

    meter_id: int
    meter_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    active_power_kw: float = Field(ge=0, description="Instantaneous active power in kW")

    # Detailed measurements (Optional for backward compatibility)
    voltage_l1_n: float | None = None
    voltage_l2_n: float | None = None
    voltage_l3_n: float | None = None
    voltage_l1_l2: float | None = None
    voltage_l2_l3: float | None = None
    voltage_l3_l1: float | None = None

    current_l1: float | None = None
    current_l2: float | None = None
    current_l3: float | None = None

    active_power_l1_kw: float | None = None
    active_power_l2_kw: float | None = None
    active_power_l3_kw: float | None = None

    reactive_power_l1_kvar: float | None = None
    reactive_power_l2_kvar: float | None = None
    reactive_power_l3_kvar: float | None = None
    reactive_power_total_kvar: float | None = None

    apparent_power_l1_kva: float | None = None
    apparent_power_l2_kva: float | None = None
    apparent_power_l3_kva: float | None = None
    apparent_power_total_kva: float | None = None

    power_factor_l1: float | None = None
    power_factor_l2: float | None = None
    power_factor_l3: float | None = None
    power_factor_total: float | None = None

    frequency_hz: float | None = None

    voltage_avg_ll: float | None = None
    voltage_avg_ln: float | None = None
    current_avg: float | None = None

    voltage_asymmetry: float | None = None
    current_asymmetry: float | None = None

    thd_voltage_l1: float | None = None
    thd_voltage_l2: float | None = None
    thd_voltage_l3: float | None = None
    thd_current_l1: float | None = None
    thd_current_l2: float | None = None
    thd_current_l3: float | None = None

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
    reactive_energy_ind_kvarh: float | None = Field(default=0.0)
    reactive_energy_cap_kvarh: float | None = Field(default=0.0)
    avg_power_15min_kw: float | None = None
    max_power_15min_kw: float | None = None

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
    alert_type: AlertType | None = None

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

    id: int | None = None
    time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    meter_id: int
    meter_name: str
    current_power_kw: float
    forecast_energy_kwh: float
    contracted_limit_kw: float
    time_remaining_seconds: int | None = None
    alert_type: AlertType
    notified_email: bool = False
    notified_telegram: bool = False
    acknowledged: bool = False

    def format_message(self) -> str:
        """Format alert as human-readable message."""
        if self.alert_type == AlertType.COMM_LOST:
            return (
                f"🚨 UTRATA KOMUNIKACJI\n\n"
                f"Licznik: {self.meter_name}\n"
                f"\nCzas: {self.time.strftime('%Y-%m-%d %H:%M:%S')}"
            )

        emoji = "⚠️" if self.alert_type == AlertType.WARNING else "🚨"
        if self.time_remaining_seconds is not None:
            time_line = (
                f"Czas do końca okna: "
                f"{self.time_remaining_seconds // 60} min "
                f"{self.time_remaining_seconds % 60} s\n"
            )
        else:
            time_line = ""
        return (
            f"{emoji} POWER GUARD {self.alert_type.value}\n\n"
            f"Licznik: {self.meter_name}\n"
            f"Moc aktualna: {self.current_power_kw:.1f} kW\n"
            f"Prognoza energii: {self.forecast_energy_kwh:.2f} kWh\n"
            f"Limit umowny: {self.contracted_limit_kw:.1f} kW\n"
            f"{time_line}"
            f"\nCzas: {self.time.strftime('%Y-%m-%d %H:%M:%S')}"
        )

    model_config = ConfigDict(from_attributes=True)


class MeterLiveStatus(BaseModel):
    """Live meter status for dashboard."""

    meter_id: int
    name: str
    ip_address: str
    location: str | None = None
    limit_kw: float
    current_power_kw: float
    last_reading_time: datetime | None = None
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

    @model_validator(mode="after")
    def validate_date_range(self) -> "ReportRequest":
        if (self.date_from.utcoffset() is None) != (self.date_to.utcoffset() is None):
            raise ValueError("date_from and date_to must both have a time zone or both lack one")
        if self.date_from >= self.date_to:
            raise ValueError("date_from must be before date_to")
        if (self.date_to - self.date_from) > timedelta(days=366):
            raise ValueError("Date range cannot exceed 366 days")
        return self


class ReportDataPoint(BaseModel):
    """Single aggregated data point for the chart/table."""
    time: datetime
    active_energy_kwh: float = Field(description="Consumed energy in this bucket (delta)")
    cost_pln: float = Field(description="Calculated cost")
    avg_power_kw: float | None = Field(None, description="Average power in this bucket")
    min_power_kw: float | None = None
    max_power_kw: float | None = None


class ReportResponse(BaseModel):
    """Full report response."""
    device_name: str
    period_start: datetime
    period_end: datetime
    total_energy_kwh: float
    total_cost_pln: float
    max_power_kw: float
    data: list[ReportDataPoint]


class PowerExcess(BaseModel):
    """Power drawn above the contracted one in a month."""
    quarters: int
    max_kw: float
    charged_kw: float = Field(description="Sum of the ten largest hourly excesses")


class StandstillShare(BaseModel):
    """What the plant used in a month while it stood still."""
    count: int
    production_count: int = Field(description="Weekends with production, not counted as standstill")
    energy_kwh: float
    cost_pln: float
    share_pct: float | None


class StatementMeter(BaseModel):
    """Part of one meter in the monthly statement."""
    meter_id: int
    name: str
    energy_kwh: float | None = Field(description="None = no readings in the month")


class MonthlyStatement(BaseModel):
    """What the site used in a calendar month, in the terms of the electricity invoice."""
    month: str
    period_start: datetime
    period_end: datetime
    in_progress: bool
    has_data: bool
    quarters: int = Field(description="Full quarters settled so far")
    incomplete_quarters: int = Field(description="Quarters without a reading of every meter")
    energy_kwh: float
    rate_pln_per_kwh: float
    cost_pln: float
    contracted_power_kw: float | None
    peak_kw: float | None = Field(description="Highest 15-minute average power")
    peak_time: datetime | None = Field(description="Start of that quarter")
    excess: PowerExcess | None
    inductive_kvarh: float | None
    capacitive_kvarh: float | None
    tg_phi: float | None
    tg_phi_limit: float
    inductive_excess_kvarh: float | None
    standstill: StandstillShare
    meters: list[StatementMeter]


class AppSettings(BaseModel):
    """Global application settings."""
    energy_price_kwh: float = Field(description="Price per kWh")
    currency: str = Field(default="PLN")
    thd_alarm_threshold_pct: float = Field(default=8.0, description="EnergyGuard THD_U alarm threshold")
    energy_guard_correlation_window_sec: int = Field(default=120, description="EnergyGuard correlation window")
    site_contracted_power_kw: float | None = Field(
        default=None, description="Contracted power of the whole site; None = not entered")
    site_meter_ids: list[int] = Field(
        default_factory=list, description="Meters that together measure the site; empty = active root meters")


class AppSettingsUpdate(BaseModel):
    """Update model for settings."""
    energy_price_kwh: float | None = Field(None, gt=0, description="New price per kWh")
    thd_alarm_threshold_pct: float | None = Field(None, gt=0, le=100, description="THD_U alarm threshold")
    energy_guard_correlation_window_sec: int | None = Field(None, ge=10, le=3600, description="Correlation window seconds")
    site_contracted_power_kw: float | None = Field(
        None, gt=0, description="Contracted power of the whole site; an explicit null forgets it")
    site_meter_ids: list[int] | None = Field(
        None, max_length=500, description="Meters that together measure the site; empty = active root meters")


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

    @field_validator("ip_address")
    @classmethod
    def ip_must_be_routable_unicast(cls, v: str) -> str:
        try:
            addr = ipaddress.ip_address(v)
        except ValueError:
            raise ValueError(f"Invalid IP address: {v!r}")
        if addr.is_loopback or addr.is_link_local or addr.is_multicast or addr.is_reserved or addr.is_unspecified:
            raise ValueError("IP address must be a routable unicast address")
        return v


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
    source_id: int | None = None
    event_type: SystemEventType
    severity: EventSeverity
    message: str | None = None
    duration_sec: int | None = None

    model_config = ConfigDict(from_attributes=True)


# --- Authentication Models ---

class UserRole(str, Enum):
    """User access roles."""
    ADMIN = "admin"
    OBSERVER = "observer"


class UserBase(BaseModel):
    """Base user data."""
    username: str
    full_name: str | None = None
    role: UserRole = UserRole.OBSERVER
    is_active: bool = True


class UserCreate(UserBase):
    """Data for creating a new user."""
    password: str


class UserUpdate(BaseModel):
    """Data for updating a user."""
    full_name: str | None = None
    password: str | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class UserInDB(UserBase):
    """User data as stored in database."""
    id: int
    hashed_password: str
    created_at: datetime
    last_login: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class User(UserBase):
    """User data for API responses (excludes sensitive info)."""
    id: int
    created_at: datetime
    last_login: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    """Authentication token response."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Payload data embedded in the JWT token."""
    username: str | None = None
    role: UserRole | None = None
    password_fingerprint: str | None = None


# --- Topology Models ---

class TopologyNode(BaseModel):
    """Meter node in the topology tree (flat list, frontend builds tree)."""
    id: int
    name: str
    location: str | None = None
    contracted_power_kw: float
    parent_meter_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class TopologyLiveEvent(BaseModel):
    """Live data payload for a single meter in the topology SSE stream."""
    meter_id: int
    power_kw: float
    is_stale: bool = False  # no reading in the last 2 minutes; power_kw is then 0
    current_hour_kwh: float
    # Percentage of contracted power consumed in current hour (kwh / contracted_kw * 100)
    current_hour_pct: float
    thd_voltage_l1: float | None = None
    thd_voltage_l2: float | None = None
    thd_voltage_l3: float | None = None
    thd_current_l1: float | None = None
    thd_current_l2: float | None = None
    thd_current_l3: float | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    # EnergyGuard harmonic analysis fields
    harmonic_alarmed: bool = False
    is_culprit: bool = False
    harmonic_current_a: float | None = None
    thd_voltage_avg: float | None = None
