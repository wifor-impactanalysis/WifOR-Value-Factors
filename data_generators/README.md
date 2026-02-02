# Data Generators for WifOR Value Factors

**Organization**: Transition Valuation Project under Greenings custodianship
**Version**: 1.1
**Last Updated**: 2026-02-02
**Last Execution**: 2026-02-02 (all generators successful)

## Overview

This folder contains Python scripts that generate value factor coefficients from original data sources, replacing pre-calculated Excel input files. This improves:

- **Transparency**: All calculations are visible in Python code
- **Reproducibility**: Scripts can be re-run to regenerate data
- **Maintainability**: Easier to update when sources change
- **Auditability**: Full audit trail of data transformations

## Scripts

| Script | Indicator | Status | Countries | Replaces |
|:---|:---|:---|:---|:---|
| `001_generate_air_pollution.py` | Air Pollution | **Solid** | 188 | `220707_Air pollution_update.xlsx` |
| `002_generate_waste.py` | Waste Management | **Solid** | 188 | `220509_Waste figures merged_update.xlsx` |
| `003_generate_water_consumption.py` | Water Consumption | EXPERIMENTAL | 188 | `220511_Water consumption_update.xlsx` |
| `004_generate_land_use.py` | Land Use | **Solid** | 188 | `230317_Landuse_update_ZK.xlsx` |
| `005_generate_water_pollution.py` | Water Pollution | EXPERIMENTAL | 188 | `230324_WaterPollution_Mon_Coef_Final_DC.xlsx` |
| `006_generate_ohs.py` | Occupational H&S | **Well Established** | 188 | `220616_monetization_value_per_incident_NEW.xlsx` |

## Quick Start

### Run a Single Generator

```bash
cd value-factors/data_generators
python 006_generate_ohs.py
```

### Run All Generators

```bash
python run_all.py
```

### Use Generated Data

```python
from data_generators.generator_utils import load_generated_data

# Load OHS damage costs
ohs_df = load_generated_data('ohs_damage_costs')

# Load air pollution costs
air_df = load_generated_data('air_pollution_damage_costs')
```

## Latest Execution Results (2026-02-02)

All 6 generators executed successfully with fallback data:

| Indicator | Records | Sample Range (USD) |
|:---|:---|:---|
| **Air Pollution** | 188 countries × 6 pollutants | PM2.5: $2,466 - $80,119/ton |
| **Waste** | 188 countries × 6 combinations | Landfill: $15 - $349/ton |
| **Water Consumption** | 188 countries | $0.50 - $27.64/m³ |
| **Land Use** | 188 countries × 7 types | Urban: $53 - $8,206/ha-yr |
| **Water Pollution** | 188 countries × 11 pollutants | N: $1-14/kg, Hg: $496-$6,426/kg |
| **OHS** | 188 countries × 4 categories | Fatal: $23 - $18.5M/incident |

## Folder Structure

```
data_generators/
├── __init__.py                      # Package initialization
├── config.yaml                      # Configuration (API endpoints, parameters)
├── generator_utils.py               # Common utilities (with fallback data)
├── run_all.py                       # Run all generators sequentially
├── test_generators.py               # Test suite with mock data
├── README.md                        # This file
│
├── 001_generate_air_pollution.py    # Air pollution generator
├── 002_generate_waste.py            # Waste generator
├── 003_generate_water_consumption.py # Water consumption (EXPERIMENTAL)
├── 004_generate_land_use.py         # Land use generator
├── 005_generate_water_pollution.py  # Water pollution (EXPERIMENTAL)
├── 006_generate_ohs.py              # OHS generator
│
├── sources/                         # Cached source data (gitignored)
│   ├── world_bank/
│   ├── eurostat/
│   └── who/
│
└── generated/                       # Output files
    ├── 20260202_ohs_damage_costs.h5
    ├── 20260202_ohs_damage_costs.xlsx
    ├── 20260202_ohs_damage_costs_detailed.xlsx
    ├── 20260202_air_pollution_damage_costs.xlsx
    ├── 20260202_waste_damage_costs.xlsx
    ├── 20260202_land_use_damage_costs.xlsx
    ├── 20260202_water_consumption_damage_costs_EXPERIMENTAL.xlsx
    ├── 20260202_water_pollution_damage_costs_EXPERIMENTAL.xlsx
    └── ...
```

## Configuration

Edit `config.yaml` to configure:

- API endpoints (World Bank, Eurostat, WHO)
- Value transfer parameters (income elasticity, base country)
- Global parameters (VSLY, discount rate)
- Output settings (formats, directory)
- Cache settings

## Data Sources

| Source | API Available | Fallback | Used By |
|:---|:---|:---|:---|
| World Bank | Yes | Yes (188 countries) | All (GDP for value transfer) |
| Eurostat | Yes | No | OHS (accident rates) |
| WHO | Yes | Yes (188 countries) | OHS (life expectancy) |
| UBA ProBas | Partial | Built-in | Air Pollution, Waste |
| IPCC | Yes | Built-in | Waste (emission factors) |
| GBD Study | Partial | Built-in | OHS, Water (DALYs) |
| WULCA AWARE | No | Built-in | Water Consumption |
| USEtox | No | Built-in | Water Pollution |

## Fallback Data Support

The generators include comprehensive fallback data for when external APIs are unavailable:

- **GDP per capita (PPP)**: 2020 World Bank data for 188 countries
- **Life expectancy**: 2020 WHO data for 188 countries
- **UBA base costs**: Hard-coded from Methodenkonvention 3.1
- **AWARE factors**: Hard-coded water scarcity indices

This ensures reproducible results even in offline environments.

## Value Transfer Methodology

All generators implement value transfer to adjust base values (typically from Germany) to country-specific values:

```
V_target = V_base × (GDP_target / GDP_base)^elasticity
```

- **Income Elasticity**: 1.0 for VSL/mortality, 0.85-1.0 for WTP/environment
- **Base Country**: Germany (DEU) for most indicators
- **Base Year**: 2020 (USD)
- **Base GDP (Germany)**: $54,230 PPP

## Output Format

All generators produce:

1. **HDF5 file** (`.h5`): Efficient storage with metadata
2. **Excel file** (`.xlsx`): Human-readable with metadata sheet
3. **Detailed version** (`_detailed.xlsx`): Full breakdown by category

Output structure:
- `Coefficients` sheet/key: Main data (pivoted by country)
- `Metadata` sheet/key: Generation parameters and methodology

## Experimental Indicators

**Water Consumption** and **Water Pollution** are marked EXPERIMENTAL:

- High uncertainty in damage valuations
- Results may vary significantly by local context
- Methodology under active review
- Use with caution and document limitations

## Integration with Existing Scripts

After generation, update existing preparation scripts:

```python
# BEFORE: Load from Excel
# air_data = pd.read_excel(config.AIR_POLLUTION_EXCEL)

# AFTER: Load from generated data
from data_generators.generator_utils import load_generated_data
air_data = load_generated_data('air_pollution_damage_costs')
```

## Testing

Run the test suite with mock data (no API required):

```bash
python test_generators.py
```

Run validation tests:

```bash
python -m pytest test_generators.py -v
```

## Key Parameters

| Parameter | Value | Source |
|:---|:---|:---|
| VSLY (global) | $200,000 | WifOR methodology |
| Social Cost of Carbon | $185/tCO2e | EPA/Stern Review |
| Income Elasticity (VSL) | 1.0 | OECD meta-analysis |
| Income Elasticity (WTP) | 0.85-1.0 | Literature consensus |
| EUR/USD Rate | 1.14 | 2020 average |
| Base Country | Germany (DEU) | UBA methodology |

## Contributing

1. Follow existing script structure
2. Include comprehensive metadata
3. Add validation checks
4. Document all sources and methodologies
5. Mark experimental features clearly
6. Add fallback data for new data sources

## References

- UBA Methodenkonvention 3.1 (2020) - German damage cost methodology
- IPCC 2006 Guidelines - Emission factors
- GBD 2019 Study - Disability weights and DALYs
- Steen (2020) - Environmental Priority Strategies
- WifOR Impact Valuation Methodology
- WULCA AWARE - Water scarcity factors
- USEtox - Ecotoxicity characterization

## Contact

Project Lead: dimitrij.euler@greenings.org
