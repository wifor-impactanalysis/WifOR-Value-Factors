# Input File Connections and Data Flow

**Author**: Dimitrij Euler (assisted by Claude)
**Based on**: WifOR Institute
**Last Updated**: 2026-01-01

## Overview

This document provides a comprehensive mapping of how input files connect to value factor preparation scripts, establishing clear data lineage and dependencies for the WifOR Impact Valuation system.

## Data Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    Google Cloud Storage                        │
│                gs://wifor-project-data/project-assets/         │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                download_assets.py                               │
│              (Asset Download Script)                           │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                   input_data/                                   │
│                (Local Data Folder)                             │
├─────────────────────┬───────────────────────────────────────────┤
│  SHARED DEPENDENCIES│  INDICATOR-SPECIFIC FILES                 │
│                     │                                           │
│  ┌─────────────────┐│  ┌─────────────────────────────────────┐  │
│  │Model_definitions││  │220509_Waste figures merged_update   │  │
│  │_owntable.h5    ││  │220707_Air pollution_update          │  │
│  │                ││  │220511_Water consumption_update      │  │
│  │(188 countries, ││  │230317_Landuse_update_ZK             │  │
│  │ NACE sectors)  ││  │230324_WaterPollution_Mon_Coef_Final │  │
│  └─────────────────┘│  │220529_training_value_per_hour       │  │
│                     │  │220616_monetization_value_per_incident│ │
│  ┌─────────────────┐│  │20241022_scc_nordhaus                │  │
│  │241001_worldbank ││  └─────────────────────────────────────┘  │
│  │_deflator.h5    ││                                           │
│  │                ││                                           │
│  │(GDP deflators  ││                                           │
│  │ for inflation) ││                                           │
│  └─────────────────┘│                                           │
└─────────────────────┼───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                VALUE FACTOR SCRIPTS                             │
│              (Parallel Processing)                             │
├─────────────┬─────────────┬─────────────┬─────────────┬────────┤
│007_Waste    │008_AirPol   │009_Water    │010_LandUse  │ 013_   │
│             │             │Consumption  │             │WaterPol│
│┌───────────┐│┌───────────┐│┌───────────┐│┌───────────┐│┌──────┐│
││Uses:      ││Uses:       ││Uses:       ││Uses:       ││Uses: ││
││• Shared   ││• Shared    ││• Shared    ││• Shared    ││•Share││
││• Waste    ││• AirPol    ││• Water     ││• LandUse   ││• Wate││
││  figures  ││  update    ││  consump.  ││  update    ││  Poll││
│└───────────┘│└───────────┘│└───────────┘│└───────────┘│└──────┘│
├─────────────┼─────────────┼─────────────┼─────────────┼────────┤
│014_Training │015_OHS      │020_GHG      │             │        │
│             │             │             │             │        │
│┌───────────┐│┌───────────┐│┌───────────┐│             │        │
││Uses:      ││Uses:       ││Uses:       ││             │        │
││• Shared   ││• Shared    ││• Shared    ││             │        │
││• Training ││• OHS       ││• GHG       ││             │        │
││  value    ││  incident  ││  scc       ││             │        │
│└───────────┘│└───────────┘│└───────────┘│             │        │
└─────────────┴─────────────┴─────────────┴─────────────┴────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                      output/                                    │
│                (Generated Coefficients)                        │
│                                                                 │
│  ┌─────────────────────┐  ┌─────────────────────────────────┐   │
│  │HDF5 Files           │  │Excel Files                      │   │
│  │(Structured Data)    │  │(Human Readable)                 │   │
│  │                     │  │                                 │   │
│  │• 2024-XX-XX_format  │  │• 2024-XX-XX_coefficients_      │   │
│  │  ted_Mon[Indicator] │  │  [Indicator].xlsx               │   │
│  │  _my.h5             │  │                                 │   │
│  └─────────────────────┘  └─────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Input File Dependency Matrix

| Input File | Used By Scripts | File Type | Primary Purpose | Key Data |
|------------|----------------|-----------|-----------------|----------|
| **Model_definitions_owntable.h5** | ALL (007-020) | HDF5 | Model structure definitions | 188 countries (`countries`), NACE sectors (`industries`) |
| **241001_worldbank_deflator.h5** | ALL (007-020) | HDF5 | Inflation adjustment | GDP deflators by country/year (`deflator_nov23`) |
| **220509_Waste figures merged_update.xlsx** | 007_Waste | Excel | Waste treatment damage costs | 4 sheets with `costs` columns |
| **220707_Air pollution_update.xlsx** | 008_AirPollution | Excel | Air pollutant health damages | `Value` column, multi-index structure |
| **220511_Water consumption_update.xlsx** | 009_WaterConsumption | Excel | Water scarcity damages | `Total damages` column |
| **230317_Landuse_update_ZK.xlsx** | 010_LandUse | Excel | Land conversion damages | Multiple land use categories |
| **230324_WaterPollution_Mon_Coef_Final_DC.xlsx** | 013_WaterPol | Excel | Water pollution damages | `Value` column, multi-index structure |
| **220529_training_value_per_hour_bysector.h5** | 014_Training | HDF5 | Training benefits by sector | `value_per_hour_GVA_2020USD_PPP` |
| **220616_monetization_value_per_incident_NEW.xlsx** | 015_OHS | Excel | OHS incident monetization | 2 sheets: `USD/Fatality`, `USD/Injury` |
| **20241022_scc_nordhaus.h5** | 020_GHG | HDF5 | Social cost of carbon | Multiple scenarios by year (`df`) |

## Script Processing Dependencies

### Shared Resource Usage Pattern

All 8 scripts follow this consistent pattern for shared resources:

```python
# Section 02: LOAD DATA
# 1. Load indicator-specific data (varies by script)
# 2. Load shared model definitions
OTcountries = pd.read_hdf('input_data/Model_definitions_owntable.h5', key='countries')
OTsectors = pd.read_hdf('input_data/Model_definitions_owntable.h5', key='industries')
# 3. Load shared deflation data  
deflator_frame = pd.read_hdf('input_data/241001_worldbank_deflator.h5', key='deflator_nov23')
```

### File Format Breakdown

| Format | Count | Scripts | Processing Notes |
|--------|-------|---------|------------------|
| **Excel (.xlsx)** | 6 files | 007, 008, 009, 010, 013, 015 | Legacy calculations in Excel, various sheet structures |
| **HDF5 (.h5)** | 4 files | 014, 020 + shared files | More recent/structured data |

### Data Vintage and Calculation Location

| Script | Data File | Last Updated | Calculation Status | Notes |
|--------|-----------|--------------|-------------------|--------|
| 007_Waste | 220509_Waste figures | 2022-05-09 | Excel-based | Pre-calculated costs by treatment type |
| 008_AirPol | 220707_Air pollution | 2022-07-07 | Excel-based | Pre-calculated health damage costs |
| 009_WaterCons | 220511_Water consumption | Unknown | Excel-based | Pre-calculated scarcity damages |
| 010_LandUse | 230317_Landuse_update_ZK | 2023-03-17 | Excel-based | Pre-calculated conversion damages |
| 013_WaterPol | 230324_WaterPollution_Mon | 2023-03-24 | Excel-based | Pre-calculated pollution damages |
| 014_Training | 220529_training_value | 2022-05-29 | Separate code | HDF5 with sector-specific values |
| 015_OHS | 220616_monetization_value | 2022-06-16 | Excel-based | Pre-calculated incident values |
| 020_GHG | 20241022_scc_nordhaus | 2024-10-22 | Recent update | Most recent data (updated by Rita) |

## Data Flow Processing Steps

### Step 1: Asset Download
```bash
python download_assets.py
```
- Downloads 10 files from Google Cloud Storage
- Places all files in `input_data/` directory
- Required before any script execution

### Step 2: Parallel Processing
```bash
python run_all_value_factors.py  # Multi-threaded
# OR individual execution:
python 007_241001_prepare_Waste_my.py
```

Each script follows identical 5-section structure:
1. **Section 01**: Define file paths and output naming
2. **Section 02**: Load indicator data + shared dependencies 
3. **Section 03**: Process/transform coefficients using WifOR methodology
4. **Section 04**: Apply deflation for temporal consistency (2014-2030, 2050, 2100)
5. **Section 05**: Export to HDF5 + Excel formats

### Step 3: Output Generation
- **HDF5 files**: Structured coefficient matrices with multi-index (Year, Variable) × (Country, Sector)
- **Excel files**: Human-readable format with separate sheets for coefficients and units
- All outputs timestamped and saved to `output/` directory

## Key Insights

1. **Legacy Dependencies**: Most environmental indicators (6/8) rely on Excel-based calculations that haven't been updated since 2022-2023
2. **Standardization**: Despite varied input formats, all scripts produce identical output structures
3. **Modularity**: Scripts are fully independent after initial data download, enabling parallel processing
4. **Consistency**: Shared resources (model definitions, deflators) ensure consistent country/sector coverage and temporal adjustments across all indicators

This architecture provides a robust foundation for WifOR's Impact Valuation system while highlighting opportunities for modernization of the underlying calculation methodologies.