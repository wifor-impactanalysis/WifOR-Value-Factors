# Changelog

**Author**: Dimitrij Euler (assisted by Claude)
**Based on**: WifOR Institute

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.0.0] - 2026-01-01

### Major Refactoring
- **Code refactoring complete**: All 8 value factor scripts refactored following PEP 8, Black, Google Style, and Isort standards
- **60% code reduction**: Scripts reduced from ~245 lines to ~100 lines each
- **Zero duplication**: Common code extracted to `value_factor_utils.py` (11 reusable functions)
- **Centralized configuration**: Added `config.py` and `config.yaml` for single-source-of-truth configuration management

### Added
- `value_factor_utils.py` - Shared utility functions module
- `config.py` - Python configuration module with helper functions
- `config.yaml` - YAML configuration alternative for non-Python users
- `test_validation.py` - Automated validation suite for testing refactored scripts
- `migrate_to_refactored.py` - Automated migration tool (migration now complete)
- `REFACTORING_GUIDE.md` - Comprehensive guide to refactored architecture
- `REFACTORING_SUMMARY.md` - Summary of refactoring improvements and metrics

### Fixed
- **GHG script bug**: Fixed year-specific coefficient handling in `020_241024_prepare_GHG_my.py`
  - Issue: Generic `populate_coefficients` function expected country-specific data but GHG uses year-specific data
  - Solution: Custom loop to correctly access year-specific social cost of carbon values from Nordhaus DICE model
- **Nested loop inefficiency**: Fixed redundant loops in scripts 013, 014, 015 for unit updates
- **Hardcoded values**: Replaced magic numbers with named constants in configuration

### Changed
- All 8 scripts now use centralized configuration instead of hardcoded values
- Consistent code style and structure across all scripts
- Improved error handling and logging
- Enhanced documentation with Google Style docstrings

### Improved
- **Maintainability**: Update 1 config file instead of editing 8 scripts
- **Consistency**: Enforced patterns and standards across all indicators
- **Testing**: Added automated validation to prevent regressions
- **Onboarding**: Cleaner, more understandable codebase for new developers

## [1.0.0] - 2024-11-19

### Added
- Initial collection of value factor preparation scripts
- Waste management coefficient calculation (`007_241001_prepare_Waste_my.py`)
- Air pollution coefficient calculation (`008_241001_prepare_AirPollution_my.py`)
- Water consumption coefficient calculation (`009_241001_prepare_WaterConsumption_my.py`)
- Land use coefficient calculation (`010_241001_prepare_LandUse_my.py`)
- Water pollution coefficient calculation (`013_241014_prepare_WaterPol_my.py`)
- Training value coefficient calculation (`014_241016_prepare_Training_my.py`)
- Occupational health & safety coefficient calculation (`015_241016_prepare_OHS_my.py`)
- Greenhouse gas coefficient calculation (`020_241024_prepare_GHG_my.py`)

### Features
- Multi-year coefficient generation (2014-2030, 2050, 2100)
- GDP deflator-based inflation adjustment
- Country and sector-specific value calculations
- Dual output format (HDF5 and Excel)
- Support for both negative (cost) and positive (benefit) coefficients

### Data Processing
- Automated coefficient calculation from raw data sources
- Integration with WifOR model definitions
- Standardized units across different impact categories
- Robust error handling for missing data files

---

## Version History Legend

- **Added** for new features
- **Changed** for changes in existing functionality
- **Deprecated** for soon-to-be removed features
- **Removed** for now removed features
- **Fixed** for any bug fixes
- **Security** for vulnerability patches