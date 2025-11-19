# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial Git repository setup
- Apache License 2.0
- Comprehensive documentation (README.md, CONTRIBUTING.md)
- Development tooling (CI/CD, linting, type checking)
- Configuration management system (config.yaml)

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