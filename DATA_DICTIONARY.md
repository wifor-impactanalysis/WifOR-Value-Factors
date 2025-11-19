# Data Dictionary

## Overview

This document provides comprehensive documentation for all input and output data files used in the WifOR Value Factors preparation system. It includes file formats, column specifications, data validation requirements, and schema definitions for implementing the WifOR Impact Valuation methodology across 188 countries and economic sectors.

---

## Input Data Files

### Core System Files

#### Model_definitions_owntable.h5
**Purpose**: Defines geographic regions and economic sectors for WifOR Impact Valuation

**Format**: HDF5 with multiple keys

**Structure**:
```
Keys:
├── countries          # 188 geographic region definitions
├── industries         # NACE economic sector classifications  
└── additional_keys    # Supplementary model definitions
```

**Schema**:
- `countries`: 188 countries with ISO3 codes for global coverage
- `industries`: NACE revision 2 sector codes and descriptions
- Coverage supports WifOR's country-specific damage cost approach

**Validation Requirements**:
- Country codes must follow ISO 3166-1 alpha-3 standard (188 countries)
- NACE codes must be valid revision 2 codes for economic sectors
- Consistent with WifOR Impact Valuation geographic coverage

#### 241001_worldbank_deflator.h5
**Purpose**: World Bank GDP deflator data for temporal inflation adjustment in damage cost calculations

**Format**: HDF5

**Structure**:
```
Key: deflator_nov23
Columns:
├── Country_Code      # ISO 3166-1 alpha-3 (188 countries)
├── Year             # Integer (covering analysis period 2014-2100)
└── GDP_Deflator     # Float (World Bank deflator values)
```

**Methodology Role**: Ensures temporal consistency of damage costs across projection years (2014-2030, 2050, 2100)

**Used by**: All 8 value factor scripts in Section 04 (MULTIYEAR/DEFLATION)

**Data Quality Requirements**:
- No missing values for countries in model
- Deflator values must be positive

---

## Input File Dependencies and Script Connections

### Shared Dependencies (Used by All Scripts)

All 8 value factor preparation scripts share these core dependencies:

| File | Purpose | Usage | HDF5 Key | Scripts Using |
|------|---------|-------|-----------|---------------|
| `Model_definitions_owntable.h5` | Model structure definitions | Country/sector reference data | `countries`, `industries` | All 8 scripts |
| `241001_worldbank_deflator.h5` | Inflation adjustment data | Multi-year USD deflation | `deflator_nov23` | All 8 scripts |

### Script-Specific Input Files

Each script processes one primary indicator-specific data file:

#### Environmental Indicators

| Script | Input File | Format | Content | Key Data Fields | Processing Notes |
|--------|------------|--------|---------|-----------------|------------------|
| `007_prepare_Waste_my.py` | `220509_Waste figures merged_update.xlsx` | Excel (4 sheets) | Pre-calculated waste treatment costs | `costs` column from sheets: `Waste_hazardous_incinerated`, `Waste_hazardous_landfill`, `Waste_nonhazardous_incinerated`, `Waste_nonhazardous_landfill` | Creates 6 indicators (4 from data + 2 zero-value recovery) |
| `008_prepare_AirPollution_my.py` | `220707_Air pollution_update.xlsx` | Excel (`WifOR_form` sheet) | Air pollution damage coefficients by pollutant/region | `Value` column with multi-index [pollutant, region] | Covers PM2.5, PM10, NOx, SOx, NMVOC, NH3 |
| `009_prepare_WaterConsumption_my.py` | `220511_Water consumption_update.xlsx` | Excel (`Ergebnisse_final` sheet) | Water scarcity damage coefficients by country | `Total damages` column | Blue water consumption impacts |
| `010_prepare_LandUse_my.py` | `230317_Landuse_update_ZK.xlsx` | Excel (`Ergebnisse_final` sheet) | Land conversion damage coefficients | Multiple land use categories (Forestry, etc.) | Habitat conversion impacts |
| `013_prepare_WaterPol_my.py` | `230324_WaterPollution_Mon_Coef_Final_DC.xlsx` | Excel (`Results` sheet) | Water pollution damage coefficients | `Value` column with multi-index [pollutant, region] | Heavy metals, N, P pollution |
| `020_prepare_GHG_my.py` | `20241022_scc_nordhaus.h5` | HDF5 (`df` key) | Social cost of carbon by scenario/year | Multi-scenario SCC values | Converts $/tonne to $/kg CO2e |

#### Social Indicators

| Script | Input File | Format | Content | Key Data Fields | Processing Notes |
|--------|------------|--------|---------|-----------------|------------------|
| `014_prepare_Training_my.py` | `220529_training_value_per_hour_bysector.h5` | HDF5 (`value_per_hour` key) | Training benefits per hour by sector | `value_per_hour_GVA_2020USD_PPP` | Positive coefficients (benefits) |
| `015_prepare_OHS_my.py` | `220616_monetization_value_per_incident_NEW.xlsx` | Excel (2 sheets) | OHS incident monetization values | `USD/Fatality` from `Fatality` sheet, `USD/Injury` and `USD/Illness` from `Nonfatal` sheet | Creates 4 indicators (fatal/non-fatal × injury/illness) |

### Data Flow Architecture

```
Google Cloud Storage Assets
├── Raw Indicator Data (8 files) ──┐
├── Model Definitions (1 file) ────┼─→ download_assets.py ──→ input_data/
└── Deflation Data (1 file) ───────┘

input_data/
├── Indicator-specific files (8 files) ──→ Individual Scripts (007-020)
├── Model_definitions_owntable.h5 ──────→ All scripts (structure reference)
└── 241001_worldbank_deflator.h5 ───────→ All scripts (inflation adjustment)

Processing Workflow (per script):
Section 01: Load paths
Section 02: Load indicator data + shared dependencies  
Section 03: Calculate/transform coefficients
Section 04: Apply deflation across years (2014-2030, 2050, 2100)
Section 05: Export to HDF5 + Excel ──→ output/
```

### Key Processing Dependencies

1. **Sequential Dependency**: `download_assets.py` must run before any value factor scripts
2. **Parallel Processing**: Individual scripts are independent after data download
3. **Shared Resources**: All scripts access same model definitions and deflation data
4. **Output Independence**: Each script generates separate output files

### Data Vintage and Update Status

| Script | Last Updated | Calculation Location | Status |
|--------|--------------|---------------------|---------|
| 007_Waste | 2022-05-09 | Excel-based | Legacy calculations in Excel |
| 008_AirPollution | 2022-07-07 | Excel-based | Legacy calculations in Excel |
| 009_WaterConsumption | Not specified | Excel-based | Legacy calculations in Excel |
| 010_LandUse | 2023-03-17 | Excel-based | Legacy calculations in Excel |
| 013_WaterPol | 2023-03-24 | Excel-based | Legacy calculations in Excel |
| 014_Training | 2022-05-29 | HDF5-based | Separate calculation code |
| 015_OHS | 2022-06-16 | Excel-based | Legacy calculations in Excel |
| 020_GHG | 2024-10-22 | HDF5-based | Recent update by Rita |

---

### Environmental Data Files

#### 220509_Waste figures merged_update.xlsx
**Purpose**: Waste management coefficient calculations

**Sheets**:
- `Calculations`: Pre-computed coefficients by treatment type
- `Source_Data`: Raw data sources and assumptions
- `Validation`: Data quality checks

**Key Columns**:
```
Calculations Sheet:
├── Country_Code           # ISO 3166-1 alpha-3
├── Treatment_Type         # {Incineration, Landfill, Recovery}
├── Waste_Category         # {Hazardous, Non-hazardous}
├── Coefficient_USD_per_kg # Monetized impact value
├── Data_Year             # Source data year
├── Confidence_Level      # {High, Medium, Low}
└── Source_Reference      # Literature reference
```

**Data Validation**:
- Coefficients must be negative (environmental costs)
- Valid treatment types only
- Country codes must exist in model definitions
- Confidence levels properly categorized

#### 220707_Air pollution_update.xlsx
**Purpose**: Air pollutant damage coefficients

**Sheets**:
- `NH3_Damages`: Ammonia-specific calculations
- `Other_Pollutants`: Additional air pollutants
- `Regional_Factors`: Geographic adjustment factors

**Key Columns**:
```
NH3_Damages:
├── Country_Code          # ISO 3166-1 alpha-3
├── Damage_USD_per_kg    # Health + environmental damage
├── Health_Component     # Health-related damage portion
├── Environmental_Component # Environmental damage portion
├── Population_Density    # People per km²
├── Base_Year            # Reference year for values
└── Methodology_Notes    # Calculation methodology
```

**Quality Controls**:
- Damage values must be positive
- Components should sum to total damage
- Population density used for scaling factors

#### 220511_Water consumption_update.xlsx
**Purpose**: Blue water consumption impact data

**Sheets**:
- `Regional_Scarcity`: Water stress indicators by region
- `Economic_Values`: Valuation parameters
- `Sector_Factors`: Industry-specific adjustments

**Key Columns**:
```
Regional_Scarcity:
├── Country_Code         # ISO 3166-1 alpha-3
├── Water_Stress_Index  # 0-1 scale
├── Renewable_Resources # m³/capita/year
├── Consumption_Rate    # % of renewable resources used
├── Seasonal_Variation  # Monthly variation factor
└── Data_Source         # FAO, World Bank, etc.
```

#### 230317_Landuse_update_ZK.xlsx
**Purpose**: Land use change impact coefficients

**Sheets**:
- `Ecosystem_Services`: Service valuations by land type
- `Conversion_Matrix`: Land use change impacts
- `Regional_Multipliers`: Geographic adjustment factors

**Key Columns**:
```
Ecosystem_Services:
├── Land_Use_Type       # Forest, Agriculture, Urban, etc.
├── Service_Category    # Carbon, Biodiversity, Recreation
├── Value_USD_per_ha    # Annual service value
├── Confidence_Interval # Statistical confidence bounds
├── Valuation_Method    # Stated preference, market price, etc.
└── Literature_Source   # Academic reference
```

#### 230324_WaterPollution_Mon_Coef_Final_DC.xlsx
**Purpose**: Water pollution damage calculations

**Sheets**:
- `Pollutant_Damages`: Individual pollutant coefficients
- `Toxicity_Data`: Dose-response relationships
- `Exposure_Pathways`: Human and ecological exposure

**Key Columns**:
```
Pollutant_Damages:
├── Pollutant_Name      # Chemical name or identifier
├── CAS_Number         # Chemical Abstracts Service number
├── Damage_USD_per_kg  # Total damage coefficient
├── Human_Health       # Health damage component
├── Ecosystem_Damage   # Environmental damage component
├── Toxicity_Factor    # Relative toxicity weight
└── Uncertainty_Range  # Upper/lower bounds
```

#### 20241022_scc_nordhaus.h5
**Purpose**: Social Cost of Carbon estimates

**Format**: HDF5 with time series data

**Structure**:
```
Keys:
├── scc_central        # Central estimate
├── scc_lower         # Lower bound estimate  
├── scc_upper         # Upper bound estimate
└── metadata          # Methodology and assumptions
```

**Schema**:
```
SCC Data (per key):
├── Year              # 2020-2100
├── Discount_Rate     # {1.4%, 2.5%, 3.0%, 5.0%}
├── SCC_USD_per_tCO2 # Social cost value
├── GDP_Scenario     # Economic growth assumption
└── Climate_Sensitivity # Temperature response parameter
```

---

### Social Data Files

#### 220529_training_value_per_hour_bysector.h5
**Purpose**: Sector-specific training benefit values

**Format**: HDF5

**Structure**:
```
Key: training_values
Columns:
├── NACE_Code         # 2-digit NACE sector
├── Country_Code      # ISO 3166-1 alpha-3
├── Value_USD_per_Hour # Productivity gain per training hour
├── Skill_Level       # {Low, Medium, High}
├── Training_Type     # {Formal, Informal, On-job}
├── Base_Year        # Reference year for values
└── Data_Source      # Survey, administrative data
```

#### 220616_monetization_value_per_incident_NEW.xlsx
**Purpose**: Occupational health and safety valuations

**Sheets**:
- `VSL_Calculations`: Value of Statistical Life data
- `QALY_Values`: Quality-Adjusted Life Years
- `Incident_Types`: Classification of workplace incidents

**Key Columns**:
```
VSL_Calculations:
├── Country_Code      # ISO 3166-1 alpha-3
├── VSL_USD          # Value of Statistical Life
├── Income_per_Capita # GDP per capita (PPP)
├── Income_Elasticity # VSL-income relationship
├── Base_Year        # Reference year
└── Methodology      # Stated preference, revealed preference
```

```
QALY_Values:
├── Injury_Type      # Specific injury classification
├── Severity_Level   # {Minor, Moderate, Severe, Fatal}
├── QALY_Loss       # Quality-adjusted life years lost
├── Monetary_Value  # USD value per QALY
├── Recovery_Time   # Expected recovery duration
└── Long_term_Effects # Permanent disability indicators
```

---

## Output Data Structure

### HDF5 Output Format

All scripts generate HDF5 files with standardized structure:

```
Output File Structure:
├── coefficients      # Main coefficient matrix
├── units            # Unit definitions
├── metadata         # Processing information
└── source_info      # Input data sources
```

#### Coefficients Matrix
**Index**: Multi-level (Year, Variable)
- `Year`: Integer years (2014-2030, 2050, 2100)
- `Variable`: Indicator name with unit specification

**Columns**: Multi-level (GeoRegion, NACE)
- `GeoRegion`: ISO 3166-1 alpha-3 country codes
- `NACE`: 2-digit NACE revision 2 sector codes

**Values**: Float64, monetized impact coefficients

#### Units DataFrame
```
Columns:
├── Variable         # Indicator name
├── Unit            # Physical unit (kg, m³, ha, hours, cases)
├── Currency        # USD (constant year)
├── Base_Year       # Inflation adjustment base
├── Scope           # Geographic/temporal scope
└── Sign_Convention # Positive = benefit, Negative = cost
```

### Excel Output Format

Excel outputs provide human-readable versions with additional formatting:

**Sheet Structure**:
- `Coefficients`: Main data with frozen panes
- `Units`: Unit definitions and metadata
- `Summary`: Data overview and statistics
- `Quality_Checks`: Validation results

**Formatting Features**:
- Conditional formatting for data validation
- Color coding for positive/negative values
- Frozen panes for navigation
- Data validation rules

---

## Data Quality Framework

### Validation Rules

#### Mandatory Checks
1. **Completeness**: No missing values in core dimensions
2. **Range Validation**: Values within expected ranges
3. **Consistency**: Cross-indicator logical relationships
4. **Format Compliance**: Standardized naming and units

#### Quality Indicators
```
Quality Metrics:
├── Completeness_Rate    # % non-missing values
├── Outlier_Count       # Values beyond 3 standard deviations
├── Source_Quality      # Literature peer-review status
├── Methodology_Grade   # {A, B, C} robustness rating
└── Update_Frequency    # Data freshness indicator
```

### Error Handling

#### Common Data Issues
1. **Missing Countries**: Use regional averages or similar economy
2. **Incomplete Years**: Linear interpolation between known values
3. **Unit Mismatches**: Automatic conversion where possible
4. **Encoding Problems**: UTF-8 standardization

#### Data Lineage
Track data transformations:
```
Lineage Record:
├── Original_Source     # Primary data source
├── Processing_Steps    # Transformation sequence
├── Quality_Adjustments # Manual corrections applied
├── Validation_Results  # Quality check outcomes
└── Approval_Status     # Review and approval chain
```

---

## Schema Evolution

### Version Control
- **Major versions**: Fundamental methodology changes
- **Minor versions**: Data updates and bug fixes
- **Patch versions**: Documentation and formatting

### Backward Compatibility
- Maintain column naming conventions
- Preserve core data structure
- Document breaking changes
- Provide migration utilities

### Future Enhancements
- **Real-time updates**: API integration for live data
- **Uncertainty quantification**: Probabilistic coefficients
- **Sectoral disaggregation**: Finer industry resolution
- **Temporal dynamics**: Time-varying relationships