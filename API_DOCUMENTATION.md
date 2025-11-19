# API and Module Documentation

## Overview

This document provides detailed technical documentation for each script in the WifOR Value Factors preparation system. Each script implements specific environmental or social indicators from the WifOR Impact Valuation methodology to generate monetized damage cost coefficients for 188 countries across multiple economic sectors.

## Script Architecture

All scripts follow a consistent structure based on the WifOR Impact Valuation Framework:
1. **Imports and Dependencies**: Standard scientific Python stack (pandas, numpy)
2. **Path Configuration**: Input data from Google Cloud Storage assets, output to timestamped files
3. **Data Loading and Validation**: Excel/HDF5 source data with country/sector definitions
4. **Damage Cost Calculation**: Apply indicator-specific WifOR valuation methodology
5. **Country/Sector Expansion**: Generate coefficients for 188 countries and NACE sectors
6. **Temporal Projection**: Create multi-year coefficients (2014-2030, 2050, 2100)
7. **Inflation Adjustment**: Apply World Bank GDP deflators for temporal consistency
8. **Output Generation**: Save both HDF5 (structured) and Excel (readable) formats

---

## Environmental Indicators

### 007_241001_prepare_Waste_my.py

**Purpose**: Implements WifOR waste management damage cost coefficients

**Methodology**: Damage cost approach for solid waste treatment environmental impacts

**Input Data**:
- `220509_Waste figures merged_update.xlsx`: Pre-calculated waste treatment damage costs by type
- `Model_definitions_owntable.h5`: Country and sector definitions (188 countries, NACE codes)
- `241001_worldbank_deflator.h5`: GDP deflators for inflation adjustment

**Indicators Generated**:
- `COEFFICIENT Waste_hazardous_incinerated, in USD (WifOR)`
- `COEFFICIENT Waste_hazardous_landfill, in USD (WifOR)` 
- `COEFFICIENT Waste_nonhazardous_incinerated, in USD (WifOR)`
- `COEFFICIENT Waste_nonhazardous_landfill, in USD (WifOR)`

**Units**: USD/kg (negative values representing environmental damage costs)

**Coverage**: 188 countries, all NACE sectors, years 2014-2030/2050/2100

**Output Files**:
- `2024-10-01_formatted_MonWaste_my.h5`: Structured coefficient data
- `output/2024-10-01_coefficients_Waste.xlsx`: Human-readable format

**Data Dependencies**:
- Shares: `Model_definitions_owntable.h5` (countries/sectors) + `241001_worldbank_deflator.h5` (inflation)
- Specific: Primary data already calculated in Excel format
- Note: Coefficients calculated externally; script standardizes and formats

---

### 008_241001_prepare_AirPollution_my.py

**Purpose**: Implements WifOR air pollution health damage cost coefficients

**Methodology**: Health damage costs from air pollutant emissions (PM2.5, PM10, NOx, SOx, NMVOC, NH3)

**Input Data**:
- `220707_Air pollution_update.xlsx`: Pre-calculated air pollution damage costs by pollutant/region
- Sheet: `WifOR_form` (header=1, multi-index [pollutant, region])
- Shared: Model definitions and deflators

**Indicators Generated**:
- Multiple air pollutant coefficients by geographic region
- Unstacked from multi-index structure for matrix operations

**Units**: USD/kg (negative values representing health damage costs)

**Coverage**: 188 countries, all NACE sectors, years 2014-2030/2050/2100

**Output Files**:
- `2024-10-01_formatted_MonAirPol_my.h5`: Structured coefficient data
- `output/2024-10-01_coefficients_AirPollution.xlsx`: Human-readable format

**Data Dependencies**:
- Shares: `Model_definitions_owntable.h5` + `241001_worldbank_deflator.h5`
- Specific: Air pollution coefficients calculated externally in Excel
- Processing: Multi-index unstacking for regional/pollutant combinations

**Purpose**: Calculates air pollution emission damage coefficients

**Input Data**:
- `220707_Air pollution_update.xlsx`: Air pollutant damage values

**Indicators Generated**:
- NH3 (Ammonia) emissions
- Other air pollutants as specified in source data

**Units**: USD/kg

**Processing Logic**:
1. Load pollutant-specific damage values
2. Apply regional adjustments
3. Inflate to target years using GDP deflators

**Key Assumptions**:
- Damage values based on health and environmental impacts
- Regional variation in damage costs
- Linear scaling with emissions

---

### 009_241001_prepare_WaterConsumption_my.py

**Purpose**: Generates blue water consumption impact coefficients

**Input Data**:
- `220511_Water consumption_update.xlsx`: Water scarcity and value data

**Indicators Generated**:
- Blue water consumption impacts by region

**Units**: USD/m³

**Processing Logic**:
1. Calculate regional water scarcity factors
2. Apply economic valuation methods
3. Generate country-specific coefficients

**Key Parameters**:
- Water stress indicators
- Regional economic factors
- Seasonal variations (if applicable)

---

### 010_241001_prepare_LandUse_my.py

**Purpose**: Calculates land use change impact coefficients

**Input Data**:
- `230317_Landuse_update_ZK.xlsx`: Land use value and impact data

**Indicators Generated**:
- Forestry and other land use type impacts

**Units**: USD/ha

**Processing Logic**:
1. Load land use type classifications
2. Calculate ecosystem service values
3. Apply regional economic adjustments

**Key Considerations**:
- Ecosystem service valuation
- Land use change dynamics
- Regional biodiversity values

---

### 013_241014_prepare_WaterPol_my.py

**Purpose**: Generates water pollution damage coefficients

**Input Data**:
- `230324_WaterPollution_Mon_Coef_Final_DC.xlsx`: Pollutant damage calculations

**Indicators Generated**:
- Antimony and other water pollutant damages

**Units**: USD/kg

**Processing Logic**:
1. Load pollutant-specific toxicity data
2. Calculate human health and ecosystem damages
3. Apply regional adjustment factors

---

### 020_241024_prepare_GHG_my.py

**Purpose**: Calculates greenhouse gas emission coefficients

**Input Data**:
- `20241022_scc_nordhaus.h5`: Social Cost of Carbon data

**Indicators Generated**:
- Multiple GHG emission scenarios (CO2, CH4, N2O, etc.)

**Units**: USD/kg CO2-equivalent

**Processing Logic**:
1. Load SCC data by year and scenario
2. Convert units ($/t to $/kg)
3. Apply discount rates and time horizons
4. Generate multiple scenario outputs

**Key Parameters**:
- Discount rates: Various (1.4%, 2.5%, 3.0%)
- Time horizons: 2050, 2100
- GWP factors for different gases

---

## Social Indicators

### 014_241016_prepare_Training_my.py

**Purpose**: Calculates positive value coefficients for employee training

**Input Data**:
- `220529_training_value_per_hour_bysector.h5`: Sector-specific training values

**Indicators Generated**:
- Training value per hour by economic sector

**Units**: USD/hour

**Processing Logic**:
1. Load sector-specific productivity gains from training
2. Calculate economic value of human capital improvement
3. Apply regional wage adjustments

**Key Features**:
- **Positive coefficients** (unlike environmental indicators)
- Sector-specific variations
- Productivity multiplier effects

---

### 015_241016_prepare_OHS_my.py

**Purpose**: Generates occupational health and safety impact coefficients

**Input Data**:
- `220616_monetization_value_per_incident_NEW.xlsx`: Health impact valuations

**Indicators Generated**:
- Fatality incidents
- Non-fatal injury incidents
- Disease incidents

**Units**: USD/case

**Processing Logic**:
1. Load VSL (Value of Statistical Life) data
2. Calculate QALY (Quality-Adjusted Life Years) values
3. Apply regional income adjustments
4. Generate incident-specific coefficients

**Key Methodologies**:
- VSL approach for fatalities
- QALY approach for non-fatal incidents
- Income elasticity adjustments

---

## Common Functions and Utilities

### Data Loading
All scripts use standardized data loading patterns:
```python
# Excel files
data = pd.read_excel(file_path, sheet_name=sheet)

# HDF5 files
data = pd.read_hdf(file_path, key=key)
```

### Inflation Adjustment
Consistent deflator application:
```python
deflator = pd.read_hdf(deflator_file, key='deflator')
adjusted_values = original_values * deflator_factors
```

### Output Generation
Standard output format:
```python
# HDF5 output
df.to_hdf(output_file, key='coefficients', mode='w')
df.to_hdf(output_file, key='units', mode='a')

# Excel output
with pd.ExcelWriter(excel_file) as writer:
    df.to_excel(writer, sheet_name='Coefficients')
    units.to_excel(writer, sheet_name='Units')
```

## Error Handling

Common error scenarios and handling:
- **Missing input files**: Validate file existence before processing
- **Data format issues**: Check column names and data types
- **Missing deflator data**: Fallback to previous year values
- **Invalid geographic regions**: Log warnings and continue processing

## Performance Considerations

- **Memory usage**: Large datasets are processed in chunks where possible
- **I/O optimization**: Batch read/write operations
- **Caching**: Deflator data cached for multiple script runs
- **Parallelization**: Future enhancement opportunity for independent calculations

## Dependencies

### Required Python Packages
- `pandas >= 1.3.0`: Data manipulation and analysis
- `numpy >= 1.20.0`: Numerical computations
- `openpyxl >= 3.0.7`: Excel file handling
- `tables >= 3.6.1`: HDF5 file operations
- `PyYAML >= 5.4.0`: Configuration file parsing

### External Data Dependencies
- World Bank GDP deflator data
- Model definitions (countries and sectors)
- Indicator-specific source data files

## Version Control and Updates

### File Naming Convention
- Date prefix: `YYMMDD_`
- Indicator identifier: `prepare_[Indicator]_my.py`
- Version suffix: `_my` indicates current methodology version

### Update Procedures
1. Data updates: Update source files in `input_data/`
2. Methodology changes: Create new versioned scripts
3. Parameter adjustments: Update `config.yaml`
4. Testing: Validate against previous outputs

## Troubleshooting

### Common Issues
1. **Path errors**: Verify `config.yaml` paths match directory structure
2. **Memory errors**: Process large datasets in smaller chunks
3. **Encoding issues**: Ensure UTF-8 encoding for international data
4. **Missing years**: Check deflator data completeness

### Debugging Tips
- Enable detailed logging in scripts
- Compare intermediate outputs with expected values
- Validate input data formats before processing
- Use Excel outputs for manual verification