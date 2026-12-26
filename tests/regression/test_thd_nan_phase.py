"""One phase reported as NaN turned the whole average into NaN, and NaN > threshold is
False, so the harmonics alarm stayed silent."""

import math

import pytest

from src.loops.energy_guard import _calc_ih, _calc_thd_voltage_avg

NAN = math.nan


def test_a_nan_phase_is_left_out_of_the_average():
    row = {"thd_voltage_l1": 15.0, "thd_voltage_l2": 15.0, "thd_voltage_l3": NAN}
    assert _calc_thd_voltage_avg(row) == pytest.approx(15.0)
    assert _calc_thd_voltage_avg(dict.fromkeys(row, NAN)) is None


def test_harmonic_current_ignores_nan():
    row = {"current_avg": NAN, "current_l1": 100.0, "current_l2": 100.0, "current_l3": NAN,
           "thd_current_l1": 10.0, "thd_current_l2": NAN, "thd_current_l3": 10.0}
    assert _calc_ih(row) == pytest.approx(10.0)
    assert _calc_ih({**row, "thd_current_l1": NAN, "thd_current_l3": NAN}) is None
