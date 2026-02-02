"""
Generate Air Pollution Damage Costs

Replaces: 220707_Air pollution_update.xlsx

This script generates air pollution damage cost coefficients from original
sources, implementing the UBA methodology with income elasticity value transfer.

Sources:
    - UBA ProBas: Base damage costs for Germany (Methodenkonvention 3.1)
    - NEEDS EU Project: Dose-response functions
    - World Bank: GDP per capita for value transfer

Pollutants:
    - PM2.5, PM10 (Particulate Matter)
    - NOx (Nitrogen Oxides)
    - SOx (Sulfur Oxides)
    - NMVOC (Non-Methane Volatile Organic Compounds)
    - NH3 (Ammonia)

Damage Categories:
    - Health (mortality and morbidity)
    - Biodiversity (ecosystem damage)
    - Crop (agricultural yield loss)
    - Material (building/infrastructure damage)

Methodology:
    - Base costs from UBA Methodenkonvention 3.1 (Germany, 2020)
    - Value transfer via income elasticity adjustment
    - V_target = V_base × (GDP_target / GDP_base)^elasticity

Reference: INPUT_FILES_METHODOLOGY.md Section 2.1

Organization: Transition Valuation Project under Greenings custodianship
Version: 1.0
Last Updated: 2026-02-02
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple, List

import pandas as pd
import numpy as np

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent))

from generator_utils import (
    DataSourceManager,
    ValueTransfer,
    load_config,
    save_generated_data,
    load_tvp_country_list,
    validate_output,
    logger
)


# =============================================================================
# Constants and Parameters
# =============================================================================

# Pollutants covered
POLLUTANTS = ['PM2.5', 'PM10', 'NOx', 'SOx', 'NMVOC', 'NH3']

# Damage categories
DAMAGE_CATEGORIES = ['health', 'biodiversity', 'crop', 'material']

# UBA Base Damage Costs (EUR 2020, Germany)
# Source: UBA Methodenkonvention 3.1 (2020)
# Values in EUR per metric ton of pollutant
UBA_BASE_COSTS_EUR = {
    'PM2.5': {
        'health': 56800,
        'biodiversity': 0,
        'crop': 0,
        'material': 0,
        'description': 'Fine particulate matter (<2.5μm), primary health effects'
    },
    'PM10': {
        'health': 16200,
        'biodiversity': 0,
        'crop': 0,
        'material': 0,
        'description': 'Coarse particulate matter (<10μm), respiratory effects'
    },
    'NOx': {
        'health': 15400,
        'biodiversity': 2500,
        'crop': 600,
        'material': 300,
        'description': 'Nitrogen oxides, multiple impact pathways'
    },
    'SOx': {
        'health': 13900,
        'biodiversity': 2200,
        'crop': 200,
        'material': 500,
        'description': 'Sulfur oxides, acid deposition effects'
    },
    'NMVOC': {
        'health': 1600,
        'biodiversity': 1100,
        'crop': 700,
        'material': 0,
        'description': 'Non-methane VOCs, ozone precursor'
    },
    'NH3': {
        'health': 26800,
        'biodiversity': 8900,
        'crop': 0,
        'material': 0,
        'description': 'Ammonia, eutrophication and PM precursor'
    }
}

# EUR to USD conversion rate (2020 average)
EUR_USD_2020 = 1.14

# Income elasticity for health damage value transfer
# Source: Viscusi & Aldy (2003), OECD meta-analyses
INCOME_ELASTICITY_HEALTH = 1.0
INCOME_ELASTICITY_ENVIRONMENT = 1.0  # Same for ecosystem damages

# Base country for value transfer
BASE_COUNTRY = 'DEU'
BASE_COUNTRY_NAME = 'Germany'

# Reference year
BASE_YEAR = 2020


# =============================================================================
# Data Processing Functions
# =============================================================================

def convert_uba_costs_to_usd(
    uba_costs: Dict[str, Dict[str, float]],
    exchange_rate: float = EUR_USD_2020
) -> Dict[str, Dict[str, float]]:
    """
    Convert UBA base costs from EUR to USD.

    Args:
        uba_costs: Dictionary of costs in EUR
        exchange_rate: EUR/USD exchange rate

    Returns:
        Dictionary of costs in USD
    """
    usd_costs = {}

    for pollutant, categories in uba_costs.items():
        usd_costs[pollutant] = {}
        for category, value in categories.items():
            if category != 'description':
                usd_costs[pollutant][category] = value * exchange_rate
            else:
                usd_costs[pollutant][category] = value

    return usd_costs


def calculate_total_damage_cost(costs: Dict[str, float]) -> float:
    """
    Calculate total damage cost across all categories.

    Args:
        costs: Dictionary with damage costs by category

    Returns:
        Total damage cost
    """
    return sum(v for k, v in costs.items() if k in DAMAGE_CATEGORIES)


def apply_value_transfer(
    base_cost: float,
    base_gdp: float,
    target_gdp: float,
    elasticity: float
) -> float:
    """
    Apply income elasticity value transfer.

    Args:
        base_cost: Cost in base country
        base_gdp: GDP per capita in base country
        target_gdp: GDP per capita in target country
        elasticity: Income elasticity

    Returns:
        Adjusted cost for target country
    """
    return ValueTransfer.income_elasticity_adjustment(
        base_value=base_cost,
        base_gdp_per_capita=base_gdp,
        target_gdp_per_capita=target_gdp,
        elasticity=elasticity
    )


# =============================================================================
# Main Generation Functions
# =============================================================================

def fetch_required_data(
    dm: DataSourceManager,
    country_codes: List[str]
) -> pd.Series:
    """
    Fetch all required external data.

    Args:
        dm: DataSourceManager instance
        country_codes: List of ISO3 country codes

    Returns:
        Series of GDP per capita indexed by country code
    """
    logger.info("Fetching GDP per capita (PPP) data...")

    gdp_data = dm.fetch_gdp_per_capita_ppp(country_codes, year=BASE_YEAR)

    if gdp_data.empty:
        logger.warning("No GDP data retrieved, attempting fallback years...")
        for year in [2019, 2021, 2018]:
            gdp_data = dm.fetch_gdp_per_capita_ppp(country_codes, year=year)
            if not gdp_data.empty:
                logger.info(f"Using GDP data from {year}")
                break

    return gdp_data


def generate_country_costs(
    country_code: str,
    base_costs_usd: Dict[str, Dict[str, float]],
    base_gdp: float,
    country_gdp: float
) -> List[Dict]:
    """
    Generate damage costs for a single country.

    Args:
        country_code: ISO3 country code
        base_costs_usd: Base costs in USD
        base_gdp: GDP per capita in base country
        country_gdp: GDP per capita in target country

    Returns:
        List of cost records for all pollutants and categories
    """
    records = []

    for pollutant in POLLUTANTS:
        pollutant_costs = base_costs_usd[pollutant]

        adjusted_costs = {}
        for category in DAMAGE_CATEGORIES:
            base_cost = pollutant_costs.get(category, 0)

            if base_cost > 0:
                # Apply value transfer
                adjusted = apply_value_transfer(
                    base_cost=base_cost,
                    base_gdp=base_gdp,
                    target_gdp=country_gdp,
                    elasticity=INCOME_ELASTICITY_HEALTH
                )
            else:
                adjusted = 0

            adjusted_costs[category] = adjusted

        # Calculate total
        total = calculate_total_damage_cost(adjusted_costs)

        records.append({
            'country': country_code,
            'pollutant': pollutant,
            'health': round(adjusted_costs['health'], 2),
            'biodiversity': round(adjusted_costs['biodiversity'], 2),
            'crop': round(adjusted_costs['crop'], 2),
            'material': round(adjusted_costs['material'], 2),
            'total': round(total, 2),
            'gdp_per_capita_ppp': round(country_gdp, 2) if not pd.isna(country_gdp) else None
        })

    return records


def generate_air_pollution_costs(
    output_dir: Optional[Path] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Generate air pollution damage cost coefficients for all countries.

    Args:
        output_dir: Directory for output files

    Returns:
        Tuple of (DataFrame with coefficients, metadata dict)
    """
    print("=" * 70)
    print("Generating Air Pollution Damage Costs")
    print("=" * 70)

    # Initialize
    dm = DataSourceManager()
    config = load_config()

    # Convert base costs to USD
    print("\n1. Processing UBA base costs...")
    base_costs_usd = convert_uba_costs_to_usd(UBA_BASE_COSTS_EUR)

    print("   Base costs (USD per ton, Germany):")
    for pollutant in POLLUTANTS:
        total = calculate_total_damage_cost(base_costs_usd[pollutant])
        print(f"   {pollutant:8s}: ${total:,.0f}")

    # Load country list
    print("\n2. Loading country list...")
    countries_df = load_tvp_country_list()

    if countries_df.empty:
        logger.warning("Using fallback country list")
        country_codes = ['DEU', 'USA', 'CHN', 'IND', 'GBR', 'FRA', 'JPN', 'BRA',
                        'CAN', 'AUS', 'KOR', 'MEX', 'IDN', 'TUR', 'SAU', 'ZAF']
    else:
        country_codes = countries_df['ISO3'].tolist()

    print(f"   Countries: {len(country_codes)}")

    # Fetch GDP data
    print("\n3. Fetching GDP per capita data...")
    gdp_data = fetch_required_data(dm, country_codes)
    print(f"   Retrieved GDP data for {len(gdp_data)} countries")

    # Get base country GDP
    base_gdp = gdp_data.get(BASE_COUNTRY)
    if base_gdp is None or pd.isna(base_gdp):
        base_gdp = gdp_data.mean()
        logger.warning(f"Base country {BASE_COUNTRY} GDP not found, using mean: ${base_gdp:,.0f}")
    else:
        print(f"   Base country ({BASE_COUNTRY}) GDP: ${base_gdp:,.0f}")

    # Generate costs for all countries
    print("\n4. Calculating country-specific damage costs...")

    all_records = []
    countries_processed = 0
    countries_with_gdp = 0

    for country in country_codes:
        country_gdp = gdp_data.get(country)

        if country_gdp is None or pd.isna(country_gdp):
            # Use global mean as fallback
            country_gdp = gdp_data.mean()
        else:
            countries_with_gdp += 1

        records = generate_country_costs(
            country_code=country,
            base_costs_usd=base_costs_usd,
            base_gdp=base_gdp,
            country_gdp=country_gdp
        )

        all_records.extend(records)
        countries_processed += 1

    print(f"   Processed {countries_processed} countries")
    print(f"   Countries with GDP data: {countries_with_gdp}")
    print(f"   Countries using fallback GDP: {countries_processed - countries_with_gdp}")

    # Create DataFrame
    df = pd.DataFrame(all_records)

    print(f"\n   Generated {len(df)} records")
    print(f"   ({len(country_codes)} countries × {len(POLLUTANTS)} pollutants)")

    # Create summary statistics
    print("\n5. Summary statistics:")
    for pollutant in POLLUTANTS:
        pollutant_data = df[df['pollutant'] == pollutant]['total']
        print(f"   {pollutant:8s}: min=${pollutant_data.min():,.0f}, "
              f"max=${pollutant_data.max():,.0f}, mean=${pollutant_data.mean():,.0f}")

    # Create pivot table for main output
    print("\n6. Creating output formats...")

    # Wide format: country × pollutant with total costs
    df_wide = df.pivot_table(
        index='country',
        columns='pollutant',
        values='total',
        aggfunc='first'
    )
    df_wide = df_wide[POLLUTANTS]  # Ensure column order

    # Prepare metadata
    metadata = {
        'indicator': 'Air Pollution',
        'generated_date': datetime.now().isoformat(),
        'source_methodology': 'UBA Methodenkonvention 3.1 (2020)',
        'value_transfer': f'Income elasticity = {INCOME_ELASTICITY_HEALTH}',
        'base_country': BASE_COUNTRY,
        'base_country_name': BASE_COUNTRY_NAME,
        'base_year': BASE_YEAR,
        'currency': 'USD',
        'unit': 'USD per metric ton of pollutant',
        'eur_usd_rate': EUR_USD_2020,
        'n_countries': df['country'].nunique(),
        'n_pollutants': len(POLLUTANTS),
        'pollutants': POLLUTANTS,
        'damage_categories': DAMAGE_CATEGORIES,
        'script_version': '1.0',
        'script_name': '001_generate_air_pollution.py'
    }

    # Validate
    print("\n7. Validating output...")
    validation = validate_output(
        df,
        expected_countries=len(country_codes),
        value_column='total',
        allow_negative=False
    )

    if validation['errors']:
        for error in validation['errors']:
            logger.error(error)
    if validation['warnings']:
        for warning in validation['warnings']:
            logger.warning(warning)

    # Save outputs
    print("\n8. Saving output files...")

    output_paths = save_generated_data(
        df=df_wide.reset_index(),
        output_name='air_pollution_damage_costs',
        output_dir=output_dir,
        metadata=metadata
    )

    # Save detailed version with all categories
    save_generated_data(
        df=df,
        output_name='air_pollution_damage_costs_detailed',
        output_dir=output_dir,
        metadata=metadata
    )

    print("\n" + "=" * 70)
    print("Generation complete!")
    print(f"Output files saved to: {output_dir or 'generated/'}")
    print("=" * 70)

    return df_wide, metadata


# =============================================================================
# Comparison with Excel File (Validation)
# =============================================================================

def compare_with_excel(
    generated_df: pd.DataFrame,
    excel_path: Optional[str] = None
) -> pd.DataFrame:
    """
    Compare generated values with original Excel file for validation.

    Args:
        generated_df: Generated DataFrame
        excel_path: Path to original Excel file

    Returns:
        DataFrame with comparison results
    """
    if excel_path is None or not Path(excel_path).exists():
        logger.warning("Excel file not found for comparison")
        return pd.DataFrame()

    try:
        excel_df = pd.read_excel(excel_path)
        # Implement comparison logic based on Excel structure
        # This would need to be customized based on actual Excel format
        logger.info("Comparison with Excel file not yet implemented")
        return pd.DataFrame()
    except Exception as e:
        logger.error(f"Error comparing with Excel: {e}")
        return pd.DataFrame()


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    # Run generation
    df, metadata = generate_air_pollution_costs()

    # Print sample results
    print("\nSample Results (first 10 countries):")
    print("-" * 70)
    print(df.head(10).to_string())

    print("\nPollutant descriptions:")
    print("-" * 70)
    for pollutant, data in UBA_BASE_COSTS_EUR.items():
        print(f"  {pollutant}: {data.get('description', 'N/A')}")

    print("\nMetadata:")
    print("-" * 70)
    for key, value in metadata.items():
        if not isinstance(value, list):
            print(f"  {key}: {value}")
