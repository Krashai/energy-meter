"""
Unit tests for Power Guard loop calculations.
"""

import pytest
from datetime import datetime, timezone, timedelta

from src.loops.power_guard import (
    get_billing_window_start,
    get_billing_window_end,
    calculate_time_remaining,
    calculate_forecast,
    determine_alert_type,
)
from src.models import AlertType


class TestBillingWindow:
    """Tests for billing window calculations."""
    
    def test_window_start_at_00(self):
        """Window starting at xx:00 should stay at xx:00."""
        now = datetime(2024, 1, 15, 10, 5, 30, tzinfo=timezone.utc)
        result = get_billing_window_start(now)
        assert result.minute == 0
        assert result.second == 0
        assert result.hour == 10
    
    def test_window_start_at_15(self):
        """Window starting at xx:15+ should round to xx:15."""
        now = datetime(2024, 1, 15, 10, 20, 30, tzinfo=timezone.utc)
        result = get_billing_window_start(now)
        assert result.minute == 15
        assert result.second == 0
    
    def test_window_start_at_30(self):
        """Window starting at xx:30+ should round to xx:30."""
        now = datetime(2024, 1, 15, 10, 35, 0, tzinfo=timezone.utc)
        result = get_billing_window_start(now)
        assert result.minute == 30
    
    def test_window_start_at_45(self):
        """Window starting at xx:45+ should round to xx:45."""
        now = datetime(2024, 1, 15, 10, 50, 0, tzinfo=timezone.utc)
        result = get_billing_window_start(now)
        assert result.minute == 45
    
    def test_window_end_is_15_minutes_after_start(self):
        """Window end should be exactly 15 minutes after start."""
        now = datetime(2024, 1, 15, 10, 7, 0, tzinfo=timezone.utc)
        start = get_billing_window_start(now)
        end = get_billing_window_end(now)
        assert (end - start).total_seconds() == 900  # 15 minutes
    
    def test_time_remaining_at_start(self):
        """At window start, remaining time should be ~15 minutes."""
        now = datetime(2024, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
        remaining = calculate_time_remaining(now)
        assert remaining == 900  # 15 * 60
    
    def test_time_remaining_mid_window(self):
        """At mid-window, remaining time should be ~7.5 minutes."""
        now = datetime(2024, 1, 15, 10, 7, 30, tzinfo=timezone.utc)
        remaining = calculate_time_remaining(now)
        assert remaining == 450  # 7.5 * 60
    
    def test_time_remaining_at_end(self):
        """At window end, remaining time should be 0."""
        now = datetime(2024, 1, 15, 10, 14, 59, tzinfo=timezone.utc)
        remaining = calculate_time_remaining(now)
        assert remaining <= 1


class TestForecastCalculation:
    """Tests for energy forecast algorithm."""
    
    def test_forecast_with_no_prior_usage(self):
        """Forecast with no prior usage should equal power * remaining time."""
        forecast = calculate_forecast(
            current_power_kw=100.0,
            energy_used_kwh=0.0,
            time_remaining_seconds=900  # 15 minutes
        )
        # 100 kW * (900/3600) hours = 25 kWh
        assert abs(forecast - 25.0) < 0.01
    
    def test_forecast_accumulates_used_energy(self):
        """Forecast should add already used energy."""
        forecast = calculate_forecast(
            current_power_kw=100.0,
            energy_used_kwh=10.0,
            time_remaining_seconds=450  # 7.5 minutes
        )
        # 10 + 100 * (450/3600) = 10 + 12.5 = 22.5 kWh
        assert abs(forecast - 22.5) < 0.01
    
    def test_forecast_zero_remaining_time(self):
        """With no time remaining, forecast equals used energy."""
        forecast = calculate_forecast(
            current_power_kw=100.0,
            energy_used_kwh=20.0,
            time_remaining_seconds=0
        )
        assert abs(forecast - 20.0) < 0.01


class TestAlertDetermination:
    """Tests for alert threshold logic."""
    
    def test_no_alert_under_threshold(self):
        """No alert when usage is below warning threshold."""
        # 15 kWh in 15 min = 60 kW average
        # With 100 kW limit, usage is 60%
        alert = determine_alert_type(
            forecast_kwh=15.0,
            limit_kw=100.0
        )
        assert alert is None
    
    def test_warning_at_90_percent(self):
        """Warning alert when usage reaches 90%."""
        # 22.5 kWh in 15 min = 90 kW average
        # With 100 kW limit, usage is 90%
        alert = determine_alert_type(
            forecast_kwh=22.5,
            limit_kw=100.0
        )
        assert alert == AlertType.WARNING
    
    def test_critical_at_95_percent(self):
        """Critical alert when usage reaches 95%."""
        # 23.75 kWh in 15 min = 95 kW average
        # With 100 kW limit, usage is 95%
        alert = determine_alert_type(
            forecast_kwh=23.75,
            limit_kw=100.0
        )
        assert alert == AlertType.CRITICAL
    
    def test_critical_above_100_percent(self):
        """Critical alert when usage exceeds 100%."""
        alert = determine_alert_type(
            forecast_kwh=30.0,  # 120 kW average
            limit_kw=100.0
        )
        assert alert == AlertType.CRITICAL
    
    def test_zero_limit_no_crash(self):
        """Should handle zero limit gracefully."""
        alert = determine_alert_type(
            forecast_kwh=10.0,
            limit_kw=0.0
        )
        # Should not crash, behavior is undefined but shouldn't error
        assert alert is None


class TestModbusDecoding:
    """Tests for Float32 Big Endian decoding."""
    
    def test_decode_float32_big_endian(self):
        """Test decoding of Siemens Float32 format using struct."""
        import struct
        
        # Value 123.45 in Big Endian Float32
        # Registers: [0x42F6, 0xE666]
        registers = [0x42F6, 0xE666]
        
        # Pack registers as big-endian unsigned shorts, then unpack as big-endian float
        packed = struct.pack('>HH', registers[0], registers[1])
        value = struct.unpack('>f', packed)[0]
        
        assert abs(value - 123.45) < 0.01
    
    def test_decode_float64_big_endian(self):
        """Test decoding of Float64 Big Endian format."""
        import struct
        
        # Test with a known value - 123.456789 as Float64
        expected = 123.456789
        
        # Encode to get test registers
        packed = struct.pack('>d', expected)
        registers = struct.unpack('>HHHH', packed)
        
        # Decode back
        repacked = struct.pack('>HHHH', *registers)
        value = struct.unpack('>d', repacked)[0]
        
        assert abs(value - expected) < 0.000001

