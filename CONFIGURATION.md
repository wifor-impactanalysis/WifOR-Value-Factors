# Configuration Documentation

**Author**: Dimitrij Euler (assisted by Claude)
**Based on**: WifOR Institute
**Last Updated**: 2026-01-01
**Configuration Version**: 2.0 (Refactored with centralized config)
**Package Version**: wifor-value-factors v2.0.0

## Overview

This document provides comprehensive documentation for the configuration system in the WifOR Value Factors preparation scripts. The system uses **centralized configuration** via `config.py` and `config.yaml`, eliminating code duplication and enabling easy maintenance.

## Configuration Architecture

The refactored system provides **two configuration interfaces**:

1. **`config.py`**: Python module for programmatic access (recommended for developers)
2. **`config.yaml`**: YAML file for declarative configuration (recommended for non-Python users)

Both provide identical functionality and stay synchronized.

---

## Python Configuration (`config.py`)

### Module Structure

The `config.py` module provides centralized configuration through:

```python
from config import get_indicator_config, list_indicators, COMMON_PATHS, COMMON_PARAMS, YEARS
```

### Configuration Components

#### 1. Common Paths
Shared file paths used by all scripts:

```python
COMMON_PATHS = {
    "ot_definitions": "input_data/Model_definitions_owntable.h5",
    "deflator_file": "input_data/241001_worldbank_deflator.h5",
    "output_dir": "output",
}
```

#### 2. Common Parameters
Shared processing parameters:

```python
COMMON_PARAMS = {
    "deflator_key": "deflator_nov23",
    "countries_key": "countries",
    "industries_key": "industries",
    "deflator_divisor": 100,
    "inflation_country": "USA",
    "hdf5_coeff_key": "coefficient",
    "hdf5_unit_key": "unit",
    "excel_engine": "openpyxl",
    "excel_mode": "w",
    "excel_sheet_coefficients": "Coefficients",
    "excel_sheet_units": "Units",
    "excel_freeze_coefficients": (1, 2),
    "excel_freeze_units": (1, 1),
}
```

#### 3. Time Parameters
Year range for all indicators:

```python
YEARS = get_years()  # Returns: ['2014', '2015', ..., '2030', '2050', '2100']
```

#### 4. Indicator Configurations
Dictionary of all 8 indicators with specific settings:

```python
INDICATORS = {
    "waste": {...},
    "air_pollution": {...},
    "water_consumption": {...},
    "land_use": {...},
    "water_pollution": {...},
    "training": {...},
    "ohs": {...},
    "ghg": {...},
}
```

### Refactored Script Structure

All scripts now follow this clean pattern:

```python
"""Script docstring with indicator information."""

import pandas as pd
from config import get_indicator_config
from value_factor_utils import (
    check_license,
    load_common_data,
    create_coefficient_dataframe,
    # ... other utilities
)

# Check license
check_license()

# Load configuration
INDICATOR_KEY = "waste"  # or "air_pollution", etc.
config = get_indicator_config(INDICATOR_KEY)

# Load common data
common_data = load_common_data(
    config["common_paths"]["ot_definitions"],
    config["common_paths"]["deflator_file"],
    config["common_params"]["deflator_key"],
)

# Load indicator-specific data
data = pd.read_excel(config["input_file"], ...)

# Process using utility functions
# ...

# Save results
save_results(coeff_final, units,
             config["file_paths"]["hdf5"],
             config["file_paths"]["excel"])
```

---

## Current Repository Status

### Technology Stack
- **Language**: Python 3.8+ (supports 3.8-3.11)
- **Core Dependencies**: pandas ≥1.3.0, numpy ≥1.20.0, openpyxl ≥3.0.7, tables ≥3.6.1
- **Configuration**: **NOT USED** - scripts are hardcoded
- **Data Formats**: Excel (.xlsx), HDF5 (.h5)
- **License**: Apache License 2.0

### Repository Structure (VERIFIED)
```
WifOR-Value-Factors/
├── Processing Scripts/               # 8 hardcoded scripts (NO config usage)
│   ├── 007_241001_prepare_Waste_my.py           # Date: 2024-10-01
│   ├── 008_241001_prepare_AirPollution_my.py    # Date: 2024-10-01
│   ├── 009_241001_prepare_WaterConsumption_my.py # Date: 2024-10-01
│   ├── 010_241001_prepare_LandUse_my.py         # Date: 2024-10-01
│   ├── 013_241014_prepare_WaterPol_my.py        # Date: 2024-10-14
│   ├── 014_241016_prepare_Training_my.py        # Date: 2024-10-16
│   ├── 015_241016_prepare_OHS_my.py             # Date: 2024-10-16
│   └── 020_241024_prepare_GHG_my.py             # Date: 2024-11-18
├── Utility Scripts/
│   ├── download_assets.py            # Google Cloud Storage downloader
│   ├── run_all_value_factors.py      # Multi-threaded executor (NO config)
│   └── setup.py                      # Package setup
├── Data Directories/
│   ├── input_data/                   # 10 data files (downloaded via GCS)
│   └── output/                       # Generated files (HDF5 + Excel)
├── Configuration/ (UNUSED)
│   ├── config.yaml                   # Documentation only - NOT used by scripts
│   ├── requirements.txt              # Used for installation
│   └── .gitignore                    # Used by Git
└── Documentation/                    # 9 comprehensive docs
```

### Script Implementation Details (VERIFIED)

| Script | Hardcoded Date | Data Source | Processing Notes |
|--------|---------------|-------------|------------------|
| **007_241001_prepare_Waste_my.py** | `'2024-10-01'` | `220509_Waste figures merged_update.xlsx` | 4 indicators (no "recovered"), negative coefficients |
| **008_241001_prepare_AirPollution_my.py** | `'2024-10-01'` | `220707_Air pollution_update.xlsx` | Multi-index sheet 'WifOR_form', negative coefficients |
| **009_241001_prepare_WaterConsumption_my.py** | `'2024-10-01'` | `220511_Water consumption_update.xlsx` | Water scarcity impacts |
| **010_241001_prepare_LandUse_my.py** | `'2024-10-01'` | `230317_Landuse_update_ZK.xlsx` | Land use change costs |
| **013_241014_prepare_WaterPol_my.py** | `'2024-10-14'` | `230324_WaterPollution_Mon_Coef_Final_DC.xlsx` | Water pollutant damages |
| **014_241016_prepare_Training_my.py** | `'2024-10-16'` | `220529_training_value_per_hour_bysector.h5` | **POSITIVE** coefficients (only benefit) |
| **015_241016_prepare_OHS_my.py** | `'2024-10-16'` | `220616_monetization_value_per_incident_NEW.xlsx` | Occupational health incidents |
| **020_241024_prepare_GHG_my.py** | `'2024-11-18'` | `20241022_scc_nordhaus.h5` | Social Cost of Carbon, /1000 conversion |

### Common Hardcoded Elements (ALL SCRIPTS)

1. **Deflator Loading**: All scripts use `deflator_frame = pd.read_hdf(deflator_file, key='deflator_nov23')`
2. **Model Definitions**: All use `'input_data/Model_definitions_owntable.h5'`
3. **Year Ranges**: All use `years = np.linspace(2014,2030,17)` + `[2050, 2100]`
4. **Output Structure**: All create multi-index DataFrame with (Year×Variable) × (Country×Sector)

---

## Configuration File Status

### config.yaml Purpose

The `config.yaml` file currently serves as:
1. **Documentation** of intended configuration structure
2. **Future development** template when configuration loading is implemented
3. **Reference** for understanding expected parameters

### Actual vs Intended Configuration

```yaml
# INTENDED (config.yaml) vs ACTUAL (hardcoded in scripts)

# INTENDED:
data_paths:
  waste_data: "input_data/220509_Waste figures merged_update.xlsx"

# ACTUAL (in 007_241001_prepare_Waste_my.py):
wasteData = 'input_data/220509_Waste figures merged_update.xlsx'  # Line 32

# INTENDED:
parameters:
  default_data_year: "2020"

# ACTUAL (in multiple scripts):
dataYear = '2020'  # Hardcoded in each script
```

---

## Execution Methods (VERIFIED)

### Individual Script Execution (ACTUAL)
```bash
python 007_241001_prepare_Waste_my.py    # Uses hardcoded paths/dates
python 020_241024_prepare_GHG_my.py      # No configuration loading
```

### Multi-threaded Execution (VERIFIED)
```bash
# run_all_value_factors.py discovers scripts by pattern matching
python run_all_value_factors.py

# Custom settings (script has built-in argument parsing)
python run_all_value_factors.py --max-workers 8 --timeout 1800

# List discovered scripts
python run_all_value_factors.py --list-scripts
```

The `run_all_value_factors.py` script:
- Discovers scripts by pattern: `['007_', '008_', '009_', '010_', '013_', '014_', '015_', '020_']`
- Default max_workers: 4 (configurable via CLI)
- Default timeout: 3600 seconds (configurable via CLI)
- **Does NOT use config.yaml**

---

## Data Management (VERIFIED)

### Asset Download Process
```bash
# Downloads all 10 files to input_data/
python download_assets.py
```

**Downloaded Files (VERIFIED in scripts)**:
1. **Model_definitions_owntable.h5** - Countries/sectors (key: 'countries', 'industries')
2. **241001_worldbank_deflator.h5** - GDP deflators (key: 'deflator_nov23')
3. **220509_Waste figures merged_update.xlsx** - Waste data (multiple sheets)
4. **220707_Air pollution_update.xlsx** - Air pollution (sheet: 'WifOR_form')
5. **220511_Water consumption_update.xlsx** - Water consumption
6. **230317_Landuse_update_ZK.xlsx** - Land use impacts
7. **230324_WaterPollution_Mon_Coef_Final_DC.xlsx** - Water pollution
8. **20241022_scc_nordhaus.h5** - Social Cost of Carbon (key: 'df')
9. **220529_training_value_per_hour_bysector.h5** - Training values (key: 'value_per_hour')
10. **220616_monetization_value_per_incident_NEW.xlsx** - OHS incidents

### Output Generation (VERIFIED)
```bash
# Each script generates (with hardcoded dates):
YYYY-MM-DD_formatted_Mon{Indicator}_my.h5        # Structured HDF5
output/YYYY-MM-DD_coefficients_{Indicator}.xlsx  # Human-readable Excel
```

---

## Future Configuration Implementation

### Required Changes for Config Usage

To make scripts use config.yaml, the following would need to be implemented:

1. **Add YAML import** to each script:
```python
import yaml

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)
```

2. **Replace hardcoded paths**:
```python
# Instead of:
wasteData = 'input_data/220509_Waste figures merged_update.xlsx'

# Use:
wasteData = config['data_paths']['waste_data']
```

3. **Replace hardcoded dates**:
```python
# Instead of:
todayStr = '2024-10-01'

# Use:
todayStr = datetime.now().strftime('%Y-%m-%d')
# Or from config:
todayStr = config['parameters']['output_date']
```

### Priority Implementation Order
1. **High Priority**: Standardize date generation across all scripts
2. **Medium Priority**: Centralize file paths through configuration
3. **Low Priority**: Add advanced configuration features (execution settings, quality controls)

---

## Development Recommendations

### Immediate Actions Needed

1. **Update Documentation**: All documentation currently claims scripts use config.yaml - this is incorrect
2. **Add Configuration Loading**: Implement YAML loading in scripts for consistency
3. **Standardize Dates**: Replace hardcoded dates with dynamic generation or configuration
4. **Add Validation**: Verify file existence before processing

### Development Workflow (ACTUAL)

```bash
# Current reality:
1. python download_assets.py              # Download data
2. # Edit hardcoded dates in scripts     # Manual date management
3. python run_all_value_factors.py       # Execute with hardcoded paths
4. # Check output/ directory             # Verify results
```

### Code Quality (VERIFIED)
- Scripts follow consistent structure and naming
- All use same deflator key ('deflator_nov23')
- Consistent multi-index DataFrame creation
- Proper HDF5 and Excel output generation

---

## Troubleshooting (ACTUAL ISSUES)

### Common Problems

1. **Date Mismatches**: Scripts have different hardcoded dates, causing confusion
2. **Path Dependencies**: Scripts assume exact `input_data/` structure
3. **No Configuration Validation**: No checks if files exist before processing
4. **Manual Date Updates**: Dates must be manually updated in each script

### File Dependencies (VERIFIED)
- All scripts require `download_assets.py` to run first
- All scripts depend on exact HDF5 key names (e.g., 'deflator_nov23')
- Output directory (`output/`) must exist

---

## Version History and Maintenance

### Current Implementation Status

**Hardcoded Implementation (Current)**:
- No configuration file usage
- Direct path strings in all scripts
- Manual date management
- Pattern-based script discovery in run_all_value_factors.py

**Configuration Documentation (This File)**:
- Documents intended configuration structure
- Serves as development roadmap
- Provides consistency targets for future implementation

### Contact Information

- **Organization**: WifOR GmbH
- **Package**: wifor-value-factors v1.0.0
- **License**: Apache License 2.0
- **Repository**: WifOR-Value-Factors
- **Implementation Status**: Scripts are hardcoded (config.yaml not used)
- **Future Development**: Configuration loading implementation needed