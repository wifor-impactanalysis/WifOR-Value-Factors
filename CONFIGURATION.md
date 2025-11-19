# Configuration Documentation

## Overview

This document provides comprehensive documentation for the `config.yaml` configuration file used in the WifOR Value Factors preparation system. The configuration file centralizes all paths, parameters, and settings to ensure consistent execution across different environments.

---

## Configuration File Structure

### File Location
- **Primary**: `config.yaml` (project root)
- **Environment-specific**: `config.{environment}.yaml` (optional overrides)
- **Local overrides**: `config.local.yaml` (git-ignored, for local development)

### YAML Structure
```yaml
data_paths:          # File and directory paths
parameters:          # Default calculation parameters  
scripts:            # Script-specific settings
logging:            # Logging configuration
```

---

## Data Paths Configuration

### Section: `data_paths`

Controls all file and directory locations. Supports both relative and absolute paths.

#### Base Directories
```yaml
data_paths:
  # Base directory for all input data
  base_data_dir: "../../02 Data and literature"
  
  # Directory for calculation results
  results_dir: "../../03 Results"
```

**Configuration Options**:
- **Relative paths**: Relative to the script execution directory
- **Absolute paths**: Full filesystem paths (platform-dependent)
- **Environment variables**: Use `${ENV_VAR}` syntax for dynamic paths

#### System Files
```yaml
data_paths:
  # Core model structure definitions
  definitions_file: "../../../../03 Data prepared for calculations/own table/Model_definitions_owntable.h5"
  
  # GDP deflator for inflation adjustments
  deflator_file: "../../../../05 Jahresquoten/GDP deflator/GDP_Deflator_Weltbank_USD_VS/241001_worldbank_deflator.h5"
```

**Usage**:
- `definitions_file`: Contains country codes, NACE sectors, and years
- `deflator_file`: GDP deflators for converting between price years

**Validation Requirements**:
- Files must exist and be readable
- HDF5 files must contain required keys
- File format must match expected schema

#### Indicator-Specific Data Files
```yaml
data_paths:
  # Environmental indicators
  waste_data: "../../02 Data and literature/02 Environmental/Waste/220509_Waste figures merged_update.xlsx"
  air_pollution_data: "../../02 Data and literature/02 Environmental/Air Pollution/220707_Air pollution_update.xlsx"
  water_consumption_data: "../../02 Data and literature/02 Environmental/Water Consumption/220511_Water consumption_update.xlsx"
  land_use_data: "../../02 Data and literature/02 Environmental/Land Use/230317_Landuse_update_ZK.xlsx"
  water_pollution_data: "../../02 Data and literature/02 Environmental/Water Pollution/Calculation/230324_WaterPollution_Mon_Coef_Final_DC.xlsx"
  ghg_data: "../../02 Data and Literature/02 Environmental/GHG/SCC/20241022_scc_nordhaus.h5"
  
  # Social indicators  
  training_data: "../../02 Data and literature/03 Social/Training/220529_training_value_per_hour_bysector.h5"
  ohs_data: "../../02 Data and literature/03 Social/Injury and Disease/220616_monetization_value_per_incident_NEW.xlsx"
```

**Path Resolution Order**:
1. Absolute path (if starts with `/` or drive letter)
2. Relative to `base_data_dir` (if specified)
3. Relative to current working directory
4. Environment variable substitution

---

## Parameters Configuration

### Section: `parameters`

Default parameters used across all scripts.

#### Temporal Configuration
```yaml
parameters:
  # Base year for all monetary values
  default_data_year: "2020"
  
  # Year range for coefficient calculation
  year_range:
    start: 2014              # First year of coefficients
    end: 2030               # Last year of regular series
    future_years: [2050, 2100]  # Additional future projections
```

**Configuration Details**:
- `default_data_year`: Base year for price deflation
- `start`/`end`: Continuous year range with annual coefficients
- `future_years`: Sparse projections for long-term analysis

**Validation Rules**:
- `start` must be ≤ `end`
- `future_years` must be > `end`
- All years must be reasonable (e.g., 2000-2200)

#### Output Settings
```yaml
parameters:
  output:
    date_prefix: true           # Add YYYY-MM-DD prefix to output files
    excel_freeze_panes: true    # Freeze top rows/left columns in Excel
    compression: "gzip"         # HDF5 compression algorithm
    float_precision: "%.6g"     # Numerical precision for text output
```

**Output Options**:
- `date_prefix`: Ensures unique filenames for different runs
- `excel_freeze_panes`: Improves readability of large spreadsheets
- `compression`: Reduces file size (options: gzip, lzf, szip)
- `float_precision`: Controls rounding in human-readable outputs

---

## Script-Specific Settings

### Section: `scripts`

Configuration specific to individual indicator scripts.

#### Waste Management Settings
```yaml
scripts:
  waste:
    indicators:
      - "COEFFICIENT Waste_hazardous_incinerated, in USD (WifOR)"
      - "COEFFICIENT Waste_hazardous_landfill, in USD (WifOR)"
      - "COEFFICIENT Waste_hazardous_recovered, in USD (WifOR)"
      - "COEFFICIENT Waste_nonhazardous_incinerated, in USD (WifOR)"
      - "COEFFICIENT Waste_nonhazardous_landfill, in USD (WifOR)"
      - "COEFFICIENT Waste_nonhazardous_recovered, in USD (WifOR)"
    unit: "USD/kg"
    treatment_hierarchy:          # Preference order for waste treatment
      - "Recovery"
      - "Incineration" 
      - "Landfill"
```

#### Training Settings
```yaml
scripts:
  training:
    positive_coefficient: true   # Training creates positive value
    unit: "USD/h"
    skill_categories:           # Training effectiveness by skill level
      - "Low-skilled"
      - "Medium-skilled"  
      - "High-skilled"
    productivity_multiplier: 1.2 # Expected productivity gain
```

#### Greenhouse Gas Settings
```yaml
scripts:
  ghg:
    unit_conversion: 1000       # Convert $/t CO2e to $/kg CO2e
    data_year: "2019"          # Base year for SCC data
    unit: "USD/kg"
    discount_rates: [0.014, 0.025, 0.030, 0.050]  # Social discount rates
    climate_scenarios:          # IPCC scenario compatibility
      - "RCP2.6"
      - "RCP4.5"
      - "RCP8.5"
```

#### Air Pollution Settings
```yaml
scripts:
  air_pollution:
    pollutants:
      - name: "NH3"
        molecular_weight: 17.031    # g/mol, for unit conversions
        health_fraction: 0.85       # Fraction of damage from health effects
      - name: "PM2.5"
        molecular_weight: null      # Mixed composition
        health_fraction: 0.90
    unit: "USD/kg"
    dose_response_source: "WHO_2021"  # Health impact assessment source
```

---

## Environment-Specific Configuration

### Development Environment
```yaml
# config.development.yaml
data_paths:
  base_data_dir: "./test_data"
  results_dir: "./test_output"

parameters:
  year_range:
    start: 2018
    end: 2022                   # Shorter range for testing
    future_years: [2030]

logging:
  level: "DEBUG"                # Verbose logging for development
  console_output: true
```

### Production Environment  
```yaml
# config.production.yaml
data_paths:
  base_data_dir: "/data/wifor/input"
  results_dir: "/data/wifor/results"
  
parameters:
  output:
    compression: "gzip"         # Maximum compression for storage
    validate_outputs: true      # Full validation of results
    
logging:
  level: "INFO"
  file_output: "/logs/wifor/value_factors.log"
```

### Local Development Override
```yaml
# config.local.yaml (git-ignored)
data_paths:
  base_data_dir: "C:/Users/username/WifOR_Data"  # Windows local path
  
parameters:
  year_range:
    start: 2020
    end: 2025                   # Local testing subset

logging:
  level: "DEBUG"
  console_output: true
```

---

## Logging Configuration

### Section: `logging`

```yaml
logging:
  level: "INFO"                 # DEBUG, INFO, WARNING, ERROR, CRITICAL
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  
  # File logging (optional)
  file_output: null             # Path to log file, null = console only
  max_file_size: "10MB"         # Rotate log files at this size
  backup_count: 5               # Keep this many old log files
  
  # Console logging
  console_output: true          # Print to console/terminal
  color_output: true            # Colored output (if terminal supports)
  
  # Script-specific logging
  script_logging:
    waste: "DEBUG"              # Override level for specific scripts
    training: "INFO"
```

**Logging Levels**:
- **DEBUG**: Detailed diagnostic information
- **INFO**: General information about script progress  
- **WARNING**: Potential issues that don't halt execution
- **ERROR**: Errors that prevent completion
- **CRITICAL**: System-level failures

---

## Configuration Loading and Validation

### Loading Priority (highest to lowest)
1. Command-line arguments (if script supports)
2. `config.local.yaml` (local development overrides)
3. `config.{environment}.yaml` (environment-specific)
4. `config.yaml` (base configuration)
5. Built-in defaults

### Python Configuration Loading
```python
import yaml
import os
from pathlib import Path

def load_config(config_name='config.yaml'):
    """Load configuration with environment overrides"""
    
    # Base configuration
    config_path = Path(config_name)
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Environment override
    env = os.getenv('WIFOR_ENV', 'development')
    env_config_path = Path(f'config.{env}.yaml')
    if env_config_path.exists():
        with open(env_config_path, 'r') as f:
            env_config = yaml.safe_load(f)
        config = merge_configs(config, env_config)
    
    # Local override
    local_config_path = Path('config.local.yaml')
    if local_config_path.exists():
        with open(local_config_path, 'r') as f:
            local_config = yaml.safe_load(f)
        config = merge_configs(config, local_config)
        
    return validate_config(config)
```

### Configuration Validation
```python
def validate_config(config):
    """Validate configuration structure and values"""
    
    required_sections = ['data_paths', 'parameters', 'scripts', 'logging']
    for section in required_sections:
        if section not in config:
            raise ValueError(f"Missing required config section: {section}")
    
    # Validate file paths exist
    for path_key, path_value in config['data_paths'].items():
        if path_key.endswith('_file') or path_key.endswith('_data'):
            if not Path(path_value).exists():
                warnings.warn(f"Config path does not exist: {path_value}")
    
    # Validate year ranges
    year_range = config['parameters']['year_range']
    if year_range['start'] > year_range['end']:
        raise ValueError("Year range start must be <= end")
        
    return config
```

---

## Troubleshooting Configuration Issues

### Common Problems

#### Path Issues
**Problem**: `FileNotFoundError` when loading data
```
FileNotFoundError: No such file or directory: '../../data/input.xlsx'
```

**Solutions**:
1. Check current working directory: `os.getcwd()`
2. Use absolute paths in configuration
3. Verify relative path calculation
4. Check file permissions

**Example Fix**:
```yaml
# Instead of relative path that may break
data_paths:
  waste_data: "../../data/waste.xlsx"
  
# Use absolute path or environment variable
data_paths:
  waste_data: "${WIFOR_DATA_DIR}/waste/waste.xlsx"
```

#### YAML Syntax Errors
**Problem**: Configuration file won't parse
```
yaml.scanner.ScannerError: while parsing a block mapping
```

**Common Causes**:
- Inconsistent indentation (mix of tabs/spaces)
- Missing quotes around special characters
- Invalid YAML structure

**Example Fix**:
```yaml
# Incorrect - inconsistent indentation
data_paths:
  base_dir: "/data"
    sub_dir: "/input"  # Wrong indentation
    
# Correct
data_paths:
  base_dir: "/data"
  sub_dir: "/input"
```

#### Missing Environment Variables
**Problem**: Environment variable substitution fails
```yaml
data_paths:
  base_data_dir: "${WIFOR_DATA_ROOT}/input"
```

**Solution**: Set environment variable before running
```bash
export WIFOR_DATA_ROOT="/path/to/data"
python script.py
```

### Validation Commands

#### Check Configuration Syntax
```bash
# Validate YAML syntax
python -c "import yaml; yaml.safe_load(open('config.yaml'))"
```

#### Verify File Paths
```python
# Check all configured paths exist
import yaml
from pathlib import Path

config = yaml.safe_load(open('config.yaml'))
for key, path in config['data_paths'].items():
    if not Path(path).exists():
        print(f"Missing: {key} -> {path}")
```

#### Test Configuration Loading
```python
# Test full configuration loading
from your_module import load_config

try:
    config = load_config()
    print("Configuration loaded successfully")
    print(f"Base data directory: {config['data_paths']['base_data_dir']}")
except Exception as e:
    print(f"Configuration error: {e}")
```

---

## Advanced Configuration Features

### Template Variables
Support for dynamic configuration using template variables:

```yaml
data_paths:
  base_data_dir: "${DATA_ROOT}/wifor"
  waste_data: "${base_data_dir}/environmental/waste.xlsx"
  
parameters:
  current_year: 2024
  base_year: "${current_year}"
  output_filename: "results_${current_year}.h5"
```

### Conditional Configuration
Environment-dependent settings:

```yaml
# Use different settings based on environment
parameters:
  year_range:
    start: !if-env
      production: 2014
      development: 2020
      default: 2018
```

### Configuration Profiles
Pre-defined configuration sets:

```yaml
profiles:
  quick_test:
    parameters:
      year_range: {start: 2020, end: 2022, future_years: []}
    scripts:
      waste: {indicators: ["COEFFICIENT Waste_hazardous_incinerated, in USD (WifOR)"]}
      
  full_calculation:
    parameters:
      year_range: {start: 2014, end: 2030, future_years: [2050, 2100]}
    # ... full indicator set
```

**Usage**:
```bash
python script.py --profile quick_test
```