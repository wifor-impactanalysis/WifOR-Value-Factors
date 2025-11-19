# WifOR Value Factors Preparation Scripts

## Overview

This repository contains Python scripts for calculating environmental and social value factors used in the WifOR Economic Impact model. These scripts process raw data from various sources to generate monetized coefficients for environmental and social impacts across different countries and economic sectors.

## Scripts

| Script | Purpose | Output |
|--------|---------|---------|
| `007_241001_prepare_Waste_my.py` | Waste management coefficients | Hazardous/non-hazardous waste (incineration, landfill, recovery) |
| `008_241001_prepare_AirPollution_my.py` | Air pollution emission coefficients | Various pollutants (NH3, etc.) |
| `009_241001_prepare_WaterConsumption_my.py` | Water consumption coefficients | Blue water consumption impacts |
| `010_241001_prepare_LandUse_my.py` | Land use coefficients | Forestry and other land use types |
| `013_241014_prepare_WaterPol_my.py` | Water pollution coefficients | Various water pollutants (Antimony, etc.) |
| `014_241016_prepare_Training_my.py` | Training value coefficients | Positive value of training hours |
| `015_241016_prepare_OHS_my.py` | Occupational health & safety coefficients | Injury/disease fatalities and non-fatal incidents |
| `020_241024_prepare_GHG_my.py` | Greenhouse gas coefficients | Multiple GHG emission scenarios |

## Features

- **Multi-year coefficient calculation**: Generates coefficients for years 2014-2030, 2050, and 2100
- **Inflation adjustment**: Uses GDP deflators to adjust values across different years
- **Country-specific values**: Coefficients calculated for multiple countries and regions
- **Sector-specific application**: Values applied across different economic sectors (NACE codes)
- **Multiple output formats**: Saves results in both HDF5 and Excel formats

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

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure data paths in `config.yaml` according to your local setup

## Configuration

Edit `config.yaml` to specify:
- Data file locations
- Output directories  
- Default parameters (base year, year ranges, etc.)

## Usage

Run individual scripts as needed:

```bash
python 007_241001_prepare_Waste_my.py
python 008_241001_prepare_AirPollution_my.py
# ... etc
```

Each script will:
1. Load raw data from specified Excel/HDF5 files
2. Process and calculate coefficients
3. Apply inflation adjustments
4. Save results to both HDF5 and Excel formats

## Output

Each script generates:
- **HDF5 file**: Contains coefficient matrices and unit information
- **Excel file**: Human-readable format with separate sheets for coefficients and units

Output files are saved with timestamp prefixes (e.g., `2024-10-01_formatted_MonWaste_my.h5`)

## Data Structure

Coefficients are organized as:
- **Index**: Multi-level (Year, Variable)
- **Columns**: Multi-level (GeoRegion, NACE sector)
- **Values**: Monetized impacts in USD per unit (kg, m³, ha, hours, cases)

Most environmental coefficients are negative (representing costs/damages), while social coefficients like training are positive (representing benefits).

## Contributing

See `CONTRIBUTING.md` for guidelines on contributing to this project.

## License

This project is licensed under the Apache License 2.0 - see the `LICENSE` file for details.

## Contact

For questions about this project, please contact the WifOR development team.