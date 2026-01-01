# Development Guide

**Author**: Dimitrij Euler (assisted by Claude)
**Based on**: WifOR Institute
**Last Updated**: 2026-01-01

## Overview

This document provides comprehensive guidance for developers working on the WifOR Value Factors preparation system. It covers architecture, setup procedures, development workflows, testing, and best practices.

---

## Architecture Overview

### System Design Principles

The WifOR Value Factors system follows these key principles:

1. **Modularity**: Each indicator has its own processing script
2. **Standardization**: Common data structures and output formats
3. **Reproducibility**: Version-controlled data and documented methodology
4. **Scalability**: Supports addition of new indicators and regions
5. **Transparency**: Clear data lineage and assumption tracking

### Component Architecture

```
WifOR-Value-Factors/
├── Indicator Scripts/       # Individual indicator processors
│   ├── 007_241001_prepare_Waste_my.py           # Waste management
│   ├── 008_241001_prepare_AirPollution_my.py    # Air pollution  
│   ├── 009_241001_prepare_WaterConsumption_my.py # Water consumption
│   ├── 010_241001_prepare_LandUse_my.py         # Land use
│   ├── 013_241014_prepare_WaterPol_my.py        # Water pollution
│   ├── 014_241016_prepare_Training_my.py        # Training (social)
│   ├── 015_241016_prepare_OHS_my.py             # Occupational health
│   └── 020_241024_prepare_GHG_my.py             # Greenhouse gases
├── Utility Scripts/         # Supporting tools
│   ├── download_assets.py   # Download data from Google Cloud Storage
│   ├── run_all_value_factors.py # Multi-threaded script executor
│   └── setup.py             # Package setup
├── input_data/             # Source data files (from GCS)
├── output/                 # Generated coefficient files
├── config.yaml            # Configuration management
├── requirements.txt        # Python dependencies
└── docs/                   # Methodology documentation
```

### Data Flow Architecture

```mermaid
graph TD
    A[Raw Data Sources] --> B[Input Validation]
    B --> C[Script Processing]
    C --> D[Coefficient Calculation]
    D --> E[Inflation Adjustment] 
    E --> F[Output Generation]
    F --> G[Quality Validation]
    G --> H[HDF5/Excel Output]
```

### Processing Pipeline

1. **Asset Download**: Fetch source data from Google Cloud Storage using `download_assets.py`
2. **Data Ingestion**: Load Excel/HDF5 files with format validation
3. **Coefficient Calculation**: Apply WifOR damage cost methodology per indicator
4. **Country Expansion**: Generate 188 country-specific coefficients
5. **Temporal Projection**: Create multi-year coefficients (2014-2030, 2050, 2100)
6. **Inflation Adjustment**: Apply World Bank deflators for temporal consistency
7. **Quality Validation**: Outlier detection and coefficient reasonableness checks
8. **Output Generation**: Save HDF5 (structured) and Excel (readable) formats

---

## Development Environment Setup

### Prerequisites

#### System Requirements
- **Python**: 3.8 or higher
- **Memory**: Minimum 8GB RAM (16GB recommended)
- **Storage**: 10GB free space for data and outputs
- **Operating System**: Windows, macOS, or Linux

#### Required Software
```bash
# Python package manager
pip >= 21.0

# Version control
git >= 2.30

# Optional but recommended
conda >= 4.10  # For environment management
```

### Installation Steps

#### 1. Clone Repository
```bash
git clone <repository-url>
cd WifOR-Value-Factors
```

#### 2. Python Environment Setup

**Option A: Using conda (recommended)**
```bash
# Create virtual environment
conda create -n wifor-vf python=3.9
conda activate wifor-vf

# Install dependencies
pip install -r requirements.txt
```

**Option B: Using venv**
```bash
# Create virtual environment
python -m venv wifor-vf
source wifor-vf/bin/activate  # Linux/macOS
# wifor-vf\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

#### 3. Configuration Setup
```bash
# Copy default configuration
cp config.yaml config.local.yaml

# Edit local configuration
# Update paths to match your local directory structure
```

#### 4. Data Setup
```bash
# Create necessary directories
mkdir -p input_data output

# Download required project assets
python download_assets.py

# This will download all required data files from Google Cloud Storage
# See DATA_DICTIONARY.md for complete file list
```

#### 5. Verify Installation
```bash
# Test Python imports
python -c "import pandas, numpy, yaml; print('Dependencies OK')"

# Test multi-threaded executor (list scripts only)
python run_all_value_factors.py --list-scripts

# Test basic script execution (requires data download first)
python 007_241001_prepare_Waste_my.py
```

### IDE Configuration

#### Visual Studio Code
Recommended extensions:
```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.pylint", 
    "ms-toolsai.jupyter",
    "redhat.vscode-yaml"
  ]
}
```

**Settings (.vscode/settings.json)**:
```json
{
  "python.defaultInterpreterPath": "./wifor-vf/bin/python",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.formatting.provider": "black",
  "files.associations": {
    "*.yaml": "yaml"
  }
}
```

#### PyCharm
1. **Interpreter**: Configure to use virtual environment
2. **Code Style**: PEP 8 compliance
3. **Plugins**: YAML/Ansible Support, Pandas DataFrame viewer

---

## Development Workflow

### Git Workflow

#### Branch Strategy
```
main                    # Production-ready code
├── develop            # Integration branch
├── feature/indicator-x # New indicator development  
├── feature/enhancement-y # Feature enhancements
├── hotfix/bug-fix-z   # Critical bug fixes
└── release/v2.1       # Release preparation
```

#### Commit Conventions
Use conventional commits format:
```
type(scope): description

Examples:
feat(waste): add recycling coefficient calculation
fix(config): correct path resolution on Windows
docs(api): update script documentation
test(validation): add outlier detection tests
```

#### Development Process
1. **Create Feature Branch**
   ```bash
   git checkout -b feature/new-indicator
   ```

2. **Development Cycle**
   ```bash
   # Make changes
   git add .
   git commit -m "feat(indicator): implement basic calculation"
   
   # Push regularly
   git push origin feature/new-indicator
   ```

3. **Pull Request**
   - Ensure all tests pass
   - Update documentation
   - Request code review
   - Address feedback

4. **Merge and Deploy**
   ```bash
   git checkout develop
   git merge feature/new-indicator
   git push origin develop
   ```

### Code Standards

#### Python Coding Style
Follow PEP 8 with these additions:

```python
# File header template
"""
Script: 025_YYYYMMDD_prepare_NewIndicator_my.py
Purpose: Calculate damage cost coefficients for [specific environmental/social indicator]
Author: Developer Name
Date: 2024-XX-XX
Version: 1.0

Methodology: WifOR Impact Valuation Framework
Indicator Type: [Environmental/Social]
Coverage: 188 countries, NACE sectors, years 2014-2030/2050/2100

Dependencies:
- pandas >= 1.3.0
- numpy >= 1.20.0
- yaml >= 5.4.0
"""

# Import organization
# Standard library
import os
import sys
from pathlib import Path

# Third-party
import pandas as pd
import numpy as np
import yaml

# Local modules (if any)
from utils import validation, formatting
```

#### Naming Conventions
```python
# Constants (module level)
DEFAULT_BASE_YEAR = 2020
SUPPORTED_CURRENCIES = ['USD', 'EUR']

# Functions
def calculate_coefficient(data, parameters):
    """Calculate monetized coefficient from input data."""
    pass

def load_source_data(file_path):
    """Load and validate source data file.""" 
    pass

# Variables
input_data_file = "waste_data.xlsx"
coefficient_matrix = pd.DataFrame()
inflation_factors = {}

# Classes (if used)
class CoefficientCalculator:
    """Base class for coefficient calculations."""
    pass
```

#### Documentation Standards
```python
def calculate_environmental_damage(
    emissions_data: pd.DataFrame,
    damage_factors: dict,
    base_year: int = 2020
) -> pd.DataFrame:
    """
    Calculate environmental damage coefficients.
    
    Args:
        emissions_data: DataFrame with emission quantities by region/sector
        damage_factors: Dictionary mapping pollutants to damage per unit
        base_year: Reference year for monetary values
    
    Returns:
        DataFrame with damage coefficients (USD per unit emission)
        
    Raises:
        ValueError: If emissions_data missing required columns
        KeyError: If damage_factors missing pollutants in emissions_data
        
    Example:
        >>> emissions = pd.DataFrame({'CO2': [100, 200], 'region': ['US', 'DE']})
        >>> factors = {'CO2': 50.0}  # USD per ton
        >>> damages = calculate_environmental_damage(emissions, factors)
    """
    pass
```

### Testing Framework

#### Test Structure
```
tests/
├── unit/                   # Unit tests for individual functions
│   ├── test_calculations.py
│   ├── test_validation.py
│   └── test_data_loading.py
├── integration/            # Integration tests for full workflows  
│   ├── test_waste_pipeline.py
│   └── test_output_generation.py
├── data/                   # Test data files
│   ├── sample_waste_data.xlsx
│   └── mock_deflator.h5
└── conftest.py            # Pytest configuration
```

#### Unit Testing Example
```python
import pytest
import pandas as pd
import numpy as np
from unittest.mock import patch, MagicMock

# Import function to test
from scripts.waste_preparation import calculate_waste_coefficient


class TestWasteCoefficients:
    """Test waste coefficient calculations."""
    
    def test_basic_calculation(self):
        """Test basic coefficient calculation."""
        # Arrange
        input_data = pd.DataFrame({
            'country': ['US', 'DE'],
            'waste_type': ['hazardous', 'non-hazardous'],
            'treatment': ['incineration', 'landfill'],
            'cost_per_kg': [0.5, 0.2]
        })
        
        # Act
        result = calculate_waste_coefficient(input_data)
        
        # Assert
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2
        assert all(result['coefficient'] < 0)  # Environmental costs are negative
    
    def test_missing_data_handling(self):
        """Test handling of missing data."""
        # Arrange
        input_data = pd.DataFrame({
            'country': ['US', 'DE'],
            'waste_type': ['hazardous', None],  # Missing value
            'cost_per_kg': [0.5, 0.2]
        })
        
        # Act & Assert
        with pytest.raises(ValueError, match="Missing required data"):
            calculate_waste_coefficient(input_data)
    
    @patch('pandas.read_excel')
    def test_file_loading(self, mock_read):
        """Test data file loading with mocking."""
        # Arrange
        mock_data = pd.DataFrame({'col1': [1, 2], 'col2': [3, 4]})
        mock_read.return_value = mock_data
        
        # Act
        result = load_waste_data('dummy_path.xlsx')
        
        # Assert
        mock_read.assert_called_once_with('dummy_path.xlsx')
        pd.testing.assert_frame_equal(result, mock_data)


# Fixture for commonly used test data
@pytest.fixture
def sample_coefficient_data():
    """Sample coefficient data for testing."""
    return pd.DataFrame({
        'year': [2020, 2021, 2022],
        'coefficient': [-0.5, -0.52, -0.54],
        'country': ['US', 'US', 'US']
    })
```

#### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=scripts --cov-report=html

# Run specific test file
pytest tests/unit/test_calculations.py

# Run specific test
pytest tests/unit/test_calculations.py::test_basic_calculation

# Run with verbose output
pytest -v
```

### Code Quality Tools

#### Pre-commit Hooks
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 22.3.0
    hooks:
      - id: black
        language_version: python3
        
  - repo: https://github.com/pycqa/flake8  
    rev: 4.0.1
    hooks:
      - id: flake8
        args: [--max-line-length=88]
        
  - repo: https://github.com/pycqa/isort
    rev: 5.10.1
    hooks:
      - id: isort
        args: [--profile=black]
```

Install and setup:
```bash
pip install pre-commit
pre-commit install
```

#### Static Analysis
```bash
# Code formatting
black scripts/

# Import sorting  
isort scripts/

# Linting
flake8 scripts/

# Type checking (optional)
mypy scripts/ --ignore-missing-imports
```

---

## Debugging and Troubleshooting

### Common Development Issues

#### 1. Data Loading Errors
**Problem**: `FileNotFoundError` or `PermissionError`

**Debug Steps**:
```python
import os
from pathlib import Path

# Check file existence
file_path = "input_data/waste_data.xlsx"
print(f"File exists: {Path(file_path).exists()}")
print(f"File readable: {os.access(file_path, os.R_OK)}")
print(f"Working directory: {os.getcwd()}")

# Check pandas version compatibility
import pandas as pd
print(f"Pandas version: {pd.__version__}")

# Try reading with error handling
try:
    data = pd.read_excel(file_path)
    print(f"Successfully loaded {len(data)} rows")
except Exception as e:
    print(f"Error: {e}")
    print(f"Error type: {type(e).__name__}")
```

#### 2. Memory Issues with Large Datasets
**Problem**: `MemoryError` or system slowdown

**Solutions**:
```python
# Use chunked processing
def process_large_dataset(file_path, chunk_size=10000):
    """Process large files in chunks."""
    results = []
    
    for chunk in pd.read_excel(file_path, chunksize=chunk_size):
        processed_chunk = process_data_chunk(chunk)
        results.append(processed_chunk)
    
    return pd.concat(results, ignore_index=True)

# Monitor memory usage
import psutil
import os

def log_memory_usage(step_name):
    """Log current memory usage."""
    process = psutil.Process(os.getpid())
    memory_mb = process.memory_info().rss / 1024 / 1024
    print(f"{step_name}: {memory_mb:.1f} MB")

# Use more efficient data types
def optimize_dataframe(df):
    """Optimize DataFrame memory usage."""
    # Convert to smaller integer types where possible
    for col in df.select_dtypes(include=['int64']):
        df[col] = pd.to_numeric(df[col], downcast='integer')
    
    # Convert to smaller float types
    for col in df.select_dtypes(include=['float64']):
        df[col] = pd.to_numeric(df[col], downcast='float')
    
    return df
```

#### 3. Configuration Issues
**Problem**: Incorrect paths or missing parameters

**Debug Configuration**:
```python
import yaml
from pathlib import Path

def debug_configuration():
    """Debug configuration loading."""
    
    # Check config file existence
    config_files = ['config.yaml', 'config.local.yaml']
    for config_file in config_files:
        exists = Path(config_file).exists()
        print(f"{config_file}: {'EXISTS' if exists else 'MISSING'}")
    
    # Load and validate configuration
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        print("Configuration loaded successfully")
        
        # Check required sections
        required = ['data_paths', 'parameters', 'scripts']
        for section in required:
            if section in config:
                print(f"✓ {section} section found")
            else:
                print(f"✗ {section} section MISSING")
                
    except Exception as e:
        print(f"Configuration error: {e}")

# Run debug
debug_configuration()
```

### Performance Optimization

#### Profiling Scripts
```python
import cProfile
import pstats
from functools import wraps

def profile_function(func):
    """Decorator to profile function execution."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        pr = cProfile.Profile()
        pr.enable()
        
        result = func(*args, **kwargs)
        
        pr.disable()
        stats = pstats.Stats(pr)
        stats.sort_stats('cumtime')
        stats.print_stats(20)  # Top 20 functions
        
        return result
    return wrapper

# Usage
@profile_function
def calculate_coefficients(data):
    """Your calculation function."""
    pass
```

#### Performance Best Practices
```python
# Use vectorized operations instead of loops
# Instead of:
for i, row in df.iterrows():
    df.loc[i, 'result'] = row['value'] * 2

# Use:
df['result'] = df['value'] * 2

# Use efficient data structures
# For lookups, use dictionaries or Series with indexes
lookup_dict = dict(zip(df['key'], df['value']))
result = lookup_dict[search_key]

# Use appropriate data types
df = df.astype({
    'year': 'int16',           # Years don't need int64
    'coefficient': 'float32',  # Reduce precision if acceptable
    'country': 'category'      # Categorical for repeated strings
})
```

---

## Adding New Indicators

### Step-by-Step Process

#### 1. Planning Phase
```markdown
New Indicator Checklist:
□ Define indicator scope and methodology
□ Identify data sources
□ Design coefficient calculation approach
□ Plan output structure
□ Estimate development time
□ Review with team
```

#### 2. Script Development
```python
#!/usr/bin/env python3
"""
Script: 025_YYYYMMDD_prepare_NewIndicator_my.py
Purpose: [Brief description of indicator]
Author: [Your name]
Date: [Creation date]
"""

# Standard template structure
import pandas as pd
import numpy as np
import yaml
from pathlib import Path

# Configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Data paths
INPUT_DATA = config['data_paths']['new_indicator_data']
DEFLATOR_FILE = config['data_paths']['deflator_file']
DEFINITIONS_FILE = config['data_paths']['definitions_file']

# Output paths  
TODAY = "2024-XX-XX"  # Update to actual date
OUTPUT_H5 = f"{TODAY}_formatted_MonNewIndicator_my.h5"
OUTPUT_EXCEL = f"output/{TODAY}_coefficients_NewIndicator.xlsx"

def main():
    """Main processing function."""
    
    # 1. Load data
    print("Loading input data...")
    raw_data = load_input_data()
    
    # 2. Process and calculate coefficients  
    print("Calculating coefficients...")
    coefficients = calculate_coefficients(raw_data)
    
    # 3. Apply inflation adjustments
    print("Applying inflation adjustments...")
    adjusted_coefficients = apply_deflators(coefficients)
    
    # 4. Format output
    print("Formatting output...")
    formatted_output = format_output(adjusted_coefficients)
    
    # 5. Save results
    print("Saving results...")
    save_results(formatted_output)
    
    print("Processing complete!")

if __name__ == "__main__":
    main()
```

#### 3. Testing and Validation
```python
# Add to tests/integration/
def test_new_indicator_pipeline():
    """Test complete new indicator processing."""
    
    # Use sample test data
    test_data_path = "tests/data/sample_new_indicator.xlsx"
    
    # Run processing
    result = process_new_indicator(test_data_path)
    
    # Validate output structure
    assert isinstance(result, pd.DataFrame)
    assert 'coefficient' in result.columns
    assert len(result) > 0
    
    # Validate coefficient signs (positive/negative as expected)
    if INDICATOR_SHOULD_BE_NEGATIVE:
        assert all(result['coefficient'] <= 0)
    
    # Validate units
    expected_unit = "USD/unit"
    assert result.attrs.get('unit') == expected_unit
```

#### 4. Documentation Updates
Update the following files:
- `README.md`: Add script to table
- `API_DOCUMENTATION.md`: Add detailed script documentation
- `DATA_DICTIONARY.md`: Add input/output data specifications
- `config.yaml`: Add indicator-specific settings

#### 5. Integration
```bash
# Add to version control
git add 025_*_prepare_NewIndicator_my.py
git add tests/integration/test_new_indicator.py
git add tests/data/sample_new_indicator.xlsx

# Update documentation
git add README.md API_DOCUMENTATION.md DATA_DICTIONARY.md

# Commit with conventional format
git commit -m "feat(indicator): add new environmental indicator processing

- Implement coefficient calculation methodology
- Add comprehensive test coverage  
- Update documentation and configuration
- Validate against sample dataset"
```

---

## Release Management

### Version Numbering
Follow Semantic Versioning (SemVer):
- **Major (X.0.0)**: Breaking changes to methodology or output format
- **Minor (X.Y.0)**: New indicators or backward-compatible enhancements  
- **Patch (X.Y.Z)**: Bug fixes and documentation updates

### Release Process

#### 1. Prepare Release Branch
```bash
git checkout develop
git pull origin develop
git checkout -b release/v2.1.0
```

#### 2. Update Version Information
```python
# Update version in setup.py
VERSION = "2.1.0"

# Update CHANGELOG.md
## [2.1.0] - 2024-XX-XX
### Added
- New biodiversity impact indicator
- Enhanced configuration validation
- Comprehensive API documentation

### Changed  
- Improved memory efficiency for large datasets
- Updated deflator calculation methodology

### Fixed
- Path resolution issues on Windows
- Missing data handling in training coefficients
```

#### 3. Quality Assurance
```bash
# Run full test suite
pytest tests/ --cov=scripts

# Run integration tests with real data
python -m pytest tests/integration/ -v

# Validate all scripts run successfully  
./scripts/run_all_indicators.sh

# Check documentation completeness
./scripts/validate_docs.sh
```

#### 4. Create Release
```bash
# Merge to main
git checkout main
git merge release/v2.1.0 --no-ff
git tag -a v2.1.0 -m "Release version 2.1.0"

# Push to repository
git push origin main --tags

# Merge back to develop
git checkout develop  
git merge main
git push origin develop
```

#### 5. Post-Release
- Update deployment environments
- Notify stakeholders
- Monitor for issues
- Update project documentation

---

## Best Practices Summary

### Code Organization
- ✅ One indicator per script
- ✅ Consistent naming conventions  
- ✅ Modular, reusable functions
- ✅ Clear separation of concerns

### Data Management
- ✅ Version control for all data files
- ✅ Documented data lineage
- ✅ Comprehensive validation
- ✅ Backup and recovery procedures

### Documentation
- ✅ Keep documentation up-to-date
- ✅ Include examples and use cases
- ✅ Document assumptions and limitations
- ✅ Provide troubleshooting guides

### Testing
- ✅ Unit tests for all functions
- ✅ Integration tests for workflows
- ✅ Data validation tests  
- ✅ Performance regression tests

### Collaboration
- ✅ Use clear commit messages
- ✅ Review all code changes
- ✅ Maintain consistent code style
- ✅ Communicate changes effectively