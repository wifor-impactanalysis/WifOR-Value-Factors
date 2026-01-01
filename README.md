# WifOR Value Factors Preparation Scripts

**Author**: Dimitrij Euler (assisted by Claude)
**Based on**: WifOR Institute
**License**: Apache License 2.0

## Overview

This repository contains Python scripts for calculating environmental and social value factors used in the WifOR Impact Valuation methodology. These scripts process raw data from various sources to generate monetized damage cost coefficients for environmental and social impacts across 188 countries and economic sectors (NACE classification), following WifOR's standardized valuation framework.

## Scripts

| Script | Indicator | Impact Type | Output |
|--------|-----------|-------------|---------|
| `007_241001_prepare_Waste_my.py` | Waste Management | Environmental | Hazardous/non-hazardous waste damage costs (incineration, landfill, recovery) |
| `008_241001_prepare_AirPollution_my.py` | Air Pollution | Environmental | Health damage costs from PM2.5, PM10, NOx, SOx, NMVOC, NH3 |
| `009_241001_prepare_WaterConsumption_my.py` | Water Consumption | Environmental | Freshwater depletion damage costs (blue water) |
| `010_241001_prepare_LandUse_my.py` | Land Use | Environmental | Habitat conversion and ecosystem damage costs |
| `013_241014_prepare_WaterPol_my.py` | Water Pollution | Environmental | Health/ecosystem damage from N, P, heavy metals (As, Cd, Hg, Cr, Pb, Ni, Cu, Zn, Sb) |
| `014_241016_prepare_Training_my.py` | Training | Social | Human capital development benefits (positive value) |
| `015_241016_prepare_OHS_my.py` | Occupational Health & Safety | Social | Workplace injury/illness damage costs (fatal/non-fatal incidents) |
| `020_241024_prepare_GHG_my.py` | Greenhouse Gas Emissions | Environmental | Climate change damage costs (CO2e) with multiple scenarios |

## Indicator Methodology & Quality Assessment

The following table outlines the indicators used, their impact type, the specific outputs calculated, and a subjective judgment of the data quality/methodology maturity.

| Indicator | Impact Type | Output | Maturity Status | Methodology Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Waste Management** | Environmental | Hazardous/non-hazardous waste damage costs (incineration, landfill, recovery) | **Solid** | Draws on academic research, partly old data, and strong assumptions for geographical distribution. |
| **Air Pollution** | Environmental | Health damage costs from PM2.5, PM10, NOx, SOx, NMVOC, NH3 | **Solid** | Officially published by UBA but strong assumption for geographical split. |
| **Water Consumption** | Environmental | Freshwater depletion damage costs (blue water) | **Experimental** | Academic Research but high uncertainty and results which are hard to explain. Needs further adjustment. |
| **Land Use** | Environmental | Habitat conversion and ecosystem damage costs | **Solid** | Established academic research but strong uncertainty regarding damage factors. |
| **Water Pollution** | Environmental | Health/ecosystem damage from N, P, heavy metals (As, Cd, Hg, Cr, Pb, Ni, Cu, Zn, Sb) | **Experimental** | Academic Research but high uncertainty and results which are hard to explain. Needs further adjustment. |
| **Training** | Social | Human capital development benefits (positive value) | **Average** | Draws on return to education research. Some open methodological questions. |
| **Occupational Health & Safety** | Social | Workplace injury/illness damage costs (fatal/non-fatal incidents) | **Well Established** | Established method, dependent on a global VSL (Value of Statistical Life) value. |
| **Greenhouse Gas Emissions** | Environmental | Climate change damage costs (CO2e) with multiple scenarios | **Well Established** | Extensive research available but high sensitivity with respect to underlying assumptions. |

### Methodology Status Legend

* **Well Established:** Extensive research and established methods available.
* **Solid:** Officially published or academic research available; some assumptions required.
* **Average:** Research available but open methodological questions exist.
* **Some Confidence:** Existing research with notable gaps.
* **Experimental:** High uncertainty; needs further adjustment and explanation.

## Features

- **Comprehensive coverage**: Implements 8 core environmental and social indicators from WifOR's impact valuation framework
- **Multi-year projection**: Generates coefficients for years 2014-2030, 2050, and 2100
- **Country-specific valuation**: Damage cost coefficients calculated for 188 countries reflecting local context
- **Sector-specific application**: Values applied across economic sectors using NACE classification
- **Inflation adjustment**: Uses World Bank GDP deflators to adjust values across different years
- **Standardized methodology**: Follows WifOR's damage cost approach with unified USD metric
- **Multiple output formats**: Saves results in both HDF5 and Excel formats for different use cases
- **Refactored codebase**: Clean, maintainable code following PEP 8, Black, and Google Style standards with 60% less code and zero duplication

## Requirements

See `requirements.txt` for Python package dependencies:
- pandas >= 1.3.0
- numpy >= 1.20.0
- openpyxl >= 3.0.7
- tables >= 3.6.1
- PyYAML >= 5.4.0

## Installation

1. Clone this repository:
   ```bash
   git clone <repository-url>
   cd WifOR-Value-Factors
   ```

2. Download project assets:
   ```bash
   python download_assets.py
   ```
   
   This downloads 10 data files from Google Cloud Storage to `input_data/`:
   - **Core system files**: Model definitions and World Bank deflators (shared by all scripts)
   - **Indicator-specific files**: 8 files containing pre-calculated damage cost data for environmental and social indicators
   
   **Prerequisites**: Ensure you have Google Cloud SDK (`gsutil`) installed and configured with appropriate permissions.

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure data paths in `config.yaml` according to your local setup

## Configuration

The scripts use centralized configuration for easy maintenance:

### Option 1: YAML Configuration (Recommended for non-Python users)
Edit `config.yaml` to specify:
- Data file locations
- Output directories
- Default parameters (base year, year ranges, etc.)
- Indicator-specific settings

### Option 2: Python Configuration
Use `config.py` for programmatic access:
```python
from config import get_indicator_config
config = get_indicator_config('air_pollution')
```

**Benefits**: Change one config file instead of editing 8 separate scripts.

## Usage

### Run Individual Scripts

Execute specific indicator calculations:

```bash
python 007_241001_prepare_Waste_my.py
python 008_241001_prepare_AirPollution_my.py
python 020_241024_prepare_GHG_my.py
# ... etc
```

### Run All Scripts (Multi-threaded)

Execute all value factor calculations in parallel:

```bash
# Basic execution with default settings (4 workers)
python run_all_value_factors.py

# Custom configuration
python run_all_value_factors.py --max-workers 8 --timeout 1800

# List all discovered scripts
python run_all_value_factors.py --list-scripts
```

### Script Processing

Each script follows a standardized 5-section workflow:
1. **Load paths**: Define input files and output naming conventions
2. **Load data**: Load indicator-specific data + shared dependencies (model definitions + deflators)
3. **Process data**: Transform raw data into standardized coefficient matrices using WifOR methodology
4. **Apply deflation**: Use World Bank deflators for temporal consistency across years (2014-2030, 2050, 2100)
5. **Save results**: Export to both HDF5 (structured) and Excel (readable) formats in `output/` directory

### Data Dependencies

- **Shared by all scripts**: Model definitions (`Model_definitions_owntable.h5`) and deflators (`241001_worldbank_deflator.h5`)
- **Script-specific**: Each script processes one primary data file containing pre-calculated damage costs
- **Sequential requirement**: `download_assets.py` must run first; afterward scripts can run independently in parallel

### Data Sources

Input data originates from authoritative external sources and internal calculations:

- **External sources**: OECD Data Explorer (waste, water, air pollution, land use), World Bank (GDP deflators), Nordhaus DICE model (social cost of carbon)
- **Internal calculations**: Monetization coefficients for water pollution, training benefits, and occupational health incidents following WifOR methodology

For detailed source documentation and methodology references, see `DATA_DICTIONARY.md` (Data Origins section) and `250205_WifOR_ImpactValuation_Methodology.md`.

## Output

Each script generates:
- **HDF5 file**: Contains coefficient matrices and unit information
- **Excel file**: Human-readable format with separate sheets for coefficients and units

Output files are saved with timestamp prefixes (e.g., `2024-10-01_formatted_MonWaste_my.h5`)

## Data Structure

### Coefficient Organization

Coefficients follow a standardized multi-dimensional structure:
- **Index**: Multi-level (Year, Variable)
  - Years: 2014-2030, 2050, 2100
  - Variables: Specific damage cost indicators per category
- **Columns**: Multi-level (GeoRegion, NACE sector)  
  - GeoRegion: 188 countries with ISO3 codes
  - NACE: Economic sector classification
- **Values**: Monetized impacts in current USD per physical unit

### Units and Value Signs

| Indicator Type | Unit Examples | Value Sign | Interpretation |
|----------------|---------------|------------|----------------|
| **Environmental** | USD/kg, USD/m³, USD/ton CO2e | Negative | Damage costs to society |
| **Social (negative)** | USD/case, USD/incident | Negative | Harm costs to individuals/society |
| **Social (positive)** | USD/hour (training) | Positive | Benefits to individuals/society |

### Key Methodology Features

- **Damage cost approach**: Primary valuation method reflecting actual societal impacts
- **Country-specific factors**: Local economic, health, and environmental contexts
- **Temporal consistency**: Inflation-adjusted using World Bank GDP deflators
- **Universal metrics**: Standardized USD denomination for cross-impact comparability

## Architecture

### Refactored Code Structure

All scripts follow a clean, standardized architecture:

**Core Components**:
- `config.py` / `config.yaml` - Centralized configuration
- `value_factor_utils.py` - Shared utility functions (11 reusable functions)
- Individual scripts - Indicator-specific processing (avg ~100 lines vs previous ~245 lines)

**Code Quality**:
- ✅ PEP 8 compliant
- ✅ Black formatted
- ✅ Google Style docstrings
- ✅ Isort organized imports
- ✅ 60% code reduction
- ✅ Zero code duplication

**Benefits**:
- Update 1 config file instead of 8 scripts
- Consistent patterns across all indicators
- Easier to maintain and extend
- Automated testing and validation

See `REFACTORING_GUIDE.md` and `REFACTORING_SUMMARY.md` for detailed information.

## Contributing

See `CONTRIBUTING.md` for guidelines on contributing to this project.

## License

This project is licensed under the Apache License 2.0 - see the `LICENSE` file for details.

## Contact

**Project Maintainer**: Dimitrij Euler (dimitrij.euler@greenings.org)

For questions about this project, please contact the WifOR development team.

Should you encounter any issues regarding the value factors, please report them via our GitHub Issues page: https://github.com/wifor-impactanalysis/WifOR-Value-Factors/issues