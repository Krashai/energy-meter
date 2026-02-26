# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- **PAC3200 Modbus Mapping**: Corrected all register addresses for Block 1 (measurements) and Block 5 (counters) to match official Siemens documentation.
- **Power Quality Data**: Fixed mapping for THD (Total Harmonic Distortion) and Asymmetry values which were previously reading from incorrect addresses.

### Changed
- **Modbus Polling Optimization**: Refactored `read_power_reading_full` to perform a single bulk read of 74 registers (range 1-74) instead of multiple smaller requests, reducing network overhead and improving reliability.

### Added
- **Verification Script**: Added `scripts/verify_meter_data.py` for easy on-site validation of PAC3200 readings.
- **Unit Tests**: Updated `tests/test_modbus_decoder.py` to cover the new bulk reading logic.
