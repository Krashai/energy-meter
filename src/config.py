"""
Configuration module for Energy Monitor.

Uses pydantic-settings for type-safe configuration with environment variable support.
"""

import logging
import secrets
from functools import lru_cache
from typing import Literal
from urllib.parse import quote

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Was the default until 1.1.0, so it is publicly known and never accepted
_PUBLIC_JWT_SECRET = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"


class DatabaseSettings(BaseSettings):
    """Database connection settings."""
    
    model_config = SettingsConfigDict(env_prefix="DATABASE_")
    
    host: str = Field(default="localhost", description="Database host")
    port: int = Field(default=5432, description="Database port")
    name: str = Field(default="energy_monitor", description="Database name")
    user: str = Field(default="energy", description="Database user")
    password: str = Field(default="energy_secret", description="Database password")
    min_pool_size: int = Field(default=5, description="Minimum connection pool size")
    max_pool_size: int = Field(default=20, description="Maximum connection pool size")
    
    @property
    def dsn(self) -> str:
        """Generate PostgreSQL DSN connection string."""
        return f"postgresql://{quote(self.user, safe='')}:{quote(self.password, safe='')}@{self.host}:{self.port}/{self.name}"


class ModbusSettings(BaseSettings):
    """Modbus communication settings."""
    
    model_config = SettingsConfigDict(env_prefix="MODBUS_")
    
    timeout_seconds: float = Field(default=3.0, description="Connection timeout")
    retries: int = Field(default=3, description="Number of retry attempts")
    retry_delay_seconds: float = Field(default=1.0, description="Delay between retries")


class PowerGuardSettings(BaseSettings):
    """Power Guard loop settings."""
    
    model_config = SettingsConfigDict(env_prefix="POWER_GUARD_")
    
    interval_seconds: int = Field(default=20, ge=10, le=60, description="Polling interval")
    warning_threshold: float = Field(default=0.90, ge=0.5, le=1.0, description="Warning threshold (0-1)")
    critical_threshold: float = Field(default=0.95, ge=0.5, le=1.0, description="Critical threshold (0-1)")
    
    @field_validator("critical_threshold")
    @classmethod
    def critical_must_exceed_warning(cls, v: float, info) -> float:
        """Ensure critical threshold is higher than warning."""
        warning = info.data.get("warning_threshold", 0.90)
        if v <= warning:
            raise ValueError("Critical threshold must be greater than warning threshold")
        return v


class ArchiverSettings(BaseSettings):
    """Archiver loop settings."""
    
    model_config = SettingsConfigDict(env_prefix="ARCHIVER_")
    
    interval_minutes: int = Field(default=15, description="Archive interval in minutes")


class EmailSettings(BaseSettings):
    """Email notification settings."""
    
    model_config = SettingsConfigDict(env_prefix="SMTP_")
    
    host: str = Field(default="", description="SMTP server host")
    port: int = Field(default=587, description="SMTP server port")
    user: str = Field(default="", description="SMTP username")
    password: str = Field(default="", description="SMTP password")
    from_address: str = Field(default="", validation_alias="SMTP_FROM", description="From email address")
    use_tls: bool = Field(default=True, description="Use TLS encryption")
    
    @property
    def is_configured(self) -> bool:
        """Check if email is properly configured."""
        return bool(self.host and self.user and self.password)


class TelegramSettings(BaseSettings):
    """Telegram notification settings."""
    
    model_config = SettingsConfigDict(env_prefix="TELEGRAM_")
    
    bot_token: str = Field(default="", description="Telegram bot token")
    chat_id: str = Field(default="", description="Target chat ID")
    
    @property
    def is_configured(self) -> bool:
        """Check if Telegram is properly configured."""
        return bool(self.bot_token and self.chat_id)


class AlertSettings(BaseSettings):
    """Alert recipient settings."""
    
    model_config = SettingsConfigDict(env_prefix="ALERT_")
    
    email_recipients: str = Field(default="", description="Comma-separated email recipients")
    
    @property
    def recipients_list(self) -> list[str]:
        """Parse recipients string to list."""
        if not self.email_recipients:
            return []
        return [r.strip() for r in self.email_recipients.split(",") if r.strip()]


class LoggingSettings(BaseSettings):
    """Logging configuration."""
    
    model_config = SettingsConfigDict(env_prefix="LOG_")
    
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", 
        description="Log level"
    )
    format: Literal["json", "console"] = Field(
        default="json", 
        description="Log format"
    )


class EnergySettings(BaseSettings):
    """Energy cost settings."""
    
    model_config = SettingsConfigDict(env_prefix="ENERGY_")
    
    cost_pln_per_kwh: float = Field(default=0.85, description="Energy cost in PLN per kWh")


class AuthSettings(BaseSettings):
    """Authentication and JWT settings."""
    
    model_config = SettingsConfigDict(env_prefix="AUTH_")
    
    secret_key: str = Field(
        default="",
        description="Secret key for JWT signing. Without it a random one is used until the next restart"
    )
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=60 * 24 * 7, description="Token TTL (default 1 week)")


class ApiSettings(BaseSettings):
    """FastAPI server settings."""
    
    model_config = SettingsConfigDict(env_prefix="API_")
    
    host: str = Field(default="0.0.0.0", description="Host to bind the API server to")
    port: int = Field(default=8000, description="Port to run the API server on")
    log_level: str = Field(default="info", description="API server log level")


class Settings(BaseSettings):
    """Main application settings aggregating all config sections."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    # Sub-configurations
    api: ApiSettings = Field(default_factory=ApiSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    modbus: ModbusSettings = Field(default_factory=ModbusSettings)
    power_guard: PowerGuardSettings = Field(default_factory=PowerGuardSettings)
    archiver: ArchiverSettings = Field(default_factory=ArchiverSettings)
    email: EmailSettings = Field(default_factory=EmailSettings)
    telegram: TelegramSettings = Field(default_factory=TelegramSettings)
    alerts: AlertSettings = Field(default_factory=AlertSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    energy: EnergySettings = Field(default_factory=EnergySettings)
    auth: AuthSettings = Field(default_factory=AuthSettings)


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    s = Settings()
    if s.auth.secret_key in ("", _PUBLIC_JWT_SECRET):
        # Monitoring must keep running, so do not refuse to start
        s.auth.secret_key = secrets.token_urlsafe(48)
        logging.getLogger(__name__).warning(
            "AUTH_SECRET_KEY is not set: using a random key, users must log in again after "
            "every restart. Set AUTH_SECRET_KEY in .env."
        )
    return s


# Global settings instance
settings = get_settings()
