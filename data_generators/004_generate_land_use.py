"""
Generate Land Use Damage Costs

Replaces: 230317_Landuse_update_ZK.xlsx

This script generates damage cost coefficients for land use changes,
implementing the EPS (Environmental Priority Strategies) methodology.

Sources:
    - EPS System: Ecosystem service monetization
    - LANCA: Land Use Indicator Calculation
    - Steen (2020): Environmental valuation methodology

Land Use Categories:
    - Urban/Built-up
    - Agricultural (arable, permanent crops, pasture)
    - Forest
    - Wetland
    - Other natural land

Ecosystem Services Valued:
    - Working capacity (soil functions)
    - Water treatment (filtration, purification)
    - Crop growth potential
    - Biodiversity (species richness, habitat)

Methodology:
    - EPS: Environmental Load Units (ELU) × Monetary valuation
    - LANCA characterization factors for local adjustment
    - Values represent cost of ecosystem service loss

Reference: INPUT_FILES_METHODOLOGY.md Section 2.4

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

# Land use types
LAND_USE_TYPES = [
    'urban',
    'arable',
    'permanent_crops',
    'pasture',
    'forest',
    'wetland',
    'other_natural'
]

# Ecosystem service categories
ECOSYSTEM_SERVICES = [
    'working_capacity',
    'water_treatment',
    'crop_growth',
    'biodiversity'
]

# EPS Base Values (EUR per hectare per year, global average)
# Source: EPS 2015d system, Steen (2020)
# These represent the loss of ecosystem services when land is converted
EPS_BASE_VALUES_EUR = {
    'urban': {
        'working_capacity': 500,
        'water_treatment': 800,
        'crop_growth': 0,
        'biodiversity': 2000,
        'description': 'Built-up/sealed surface - maximum ecosystem loss'
    },
    'arable': {
        'working_capacity': 100,
        'water_treatment': 200,
        'crop_growth': 0,  # Land is productive
        'biodiversity': 800,
        'description': 'Cultivated cropland - moderate ecosystem loss'
    },
    'permanent_crops': {
        'working_capacity': 80,
        'water_treatment': 150,
        'crop_growth': 0,
        'biodiversity': 600,
        'description': 'Orchards, vineyards - some ecosystem services remain'
    },
    'pasture': {
        'working_capacity': 50,
        'water_treatment': 100,
        'crop_growth': 0,
        'biodiversity': 400,
        'description': 'Grassland/pasture - retains many ecosystem functions'
    },
    'forest': {
        'working_capacity': 0,
        'water_treatment': 0,
        'crop_growth': 0,
        'biodiversity': 0,
        'description': 'Natural forest - reference state (no loss)'
    },
    'wetland': {
        'working_capacity': 0,
        'water_treatment': 0,
        'crop_growth': 0,
        'biodiversity': 0,
        'description': 'Wetland - reference state (no loss)'
    },
    'other_natural': {
        'working_capacity': 0,
        'water_treatment': 0,
        'crop_growth': 0,
        'biodiversity': 0,
        'description': 'Other natural land - reference state'
    }
}

# EUR to USD conversion (2020)
EUR_USD_2020 = 1.14

# LANCA Regional Adjustment Factors
# Adjusts EPS global values to regional conditions
# Based on ecosystem sensitivity and species richness
LANCA_REGIONAL_FACTORS = {
    'high_biodiversity': 1.5,    # Tropical, biodiversity hotspots
    'medium_biodiversity': 1.0,  # Temperate regions
    'low_biodiversity': 0.7,     # Arid, polar regions
}

# Country biodiversity classification (simplified)
# In production, this would come from CBD or IBAT data
COUNTRY_BIODIVERSITY_CLASS = {
    # High biodiversity (tropical, hotspots)
    'BRA': 'high_biodiversity',
    'COL': 'high_biodiversity',
    'IDN': 'high_biodiversity',
    'MEX': 'high_biodiversity',
    'PER': 'high_biodiversity',
    'COD': 'high_biodiversity',
    'ECU': 'high_biodiversity',
    'MYS': 'high_biodiversity',
    'PHL': 'high_biodiversity',
    'VNM': 'high_biodiversity',
    'IND': 'high_biodiversity',
    'MMR': 'high_biodiversity',
    'THA': 'high_biodiversity',
    'KEN': 'high_biodiversity',
    'TZA': 'high_biodiversity',
    'MDG': 'high_biodiversity',
    'AUS': 'high_biodiversity',
    'PNG': 'high_biodiversity',

    # Low biodiversity (arid, polar)
    'SAU': 'low_biodiversity',
    'ARE': 'low_biodiversity',
    'EGY': 'low_biodiversity',
    'LBY': 'low_biodiversity',
    'IRQ': 'low_biodiversity',
    'ISL': 'low_biodiversity',
    'GRL': 'low_biodiversity',
    'MNG': 'low_biodiversity',
    'KAZ': 'low_biodiversity',
}
# Default is medium_biodiversity for unlisted countries

# Base country
BASE_COUNTRY = 'DEU'
BASE_YEAR = 2020


# =============================================================================
# Calculation Functions
# =============================================================================

def get_biodiversity_class(country_code: str) -> str:
    """
    Get biodiversity classification for a country.

    Args:
        country_code: ISO3 country code

    Returns:
        Biodiversity class string
    """
    return COUNTRY_BIODIVERSITY_CLASS.get(country_code, 'medium_biodiversity')


def get_lanca_factor(country_code: str) -> float:
    """
    Get LANCA regional adjustment factor for a country.

    Args:
        country_code: ISO3 country code

    Returns:
        Adjustment factor
    """
    bio_class = get_biodiversity_class(country_code)
    return LANCA_REGIONAL_FACTORS.get(bio_class, 1.0)


def convert_to_usd(eur_value: float, rate: float = EUR_USD_2020) -> float:
    """Convert EUR to USD."""
    return eur_value * rate


def calculate_land_use_cost(
    land_type: str,
    country_code: str,
    gdp_adjustment: float = 1.0
) -> Dict[str, float]:
    """
    Calculate land use damage cost for a specific land type and country.

    Args:
        land_type: Land use type
        country_code: ISO3 country code
        gdp_adjustment: GDP-based adjustment factor

    Returns:
        Dictionary with costs by ecosystem service
    """
    base_costs = EPS_BASE_VALUES_EUR.get(land_type, {})
    lanca_factor = get_lanca_factor(country_code)

    costs = {}
    total = 0

    for service in ECOSYSTEM_SERVICES:
        base_eur = base_costs.get(service, 0)
        # Apply LANCA adjustment and GDP adjustment
        adjusted_eur = base_eur * lanca_factor * gdp_adjustment
        adjusted_usd = convert_to_usd(adjusted_eur)

        costs[service] = round(adjusted_usd, 2)
        total += adjusted_usd

    costs['total'] = round(total, 2)
    return costs


# =============================================================================
# Main Generation Function
# =============================================================================

def generate_land_use_costs(
    output_dir: Optional[Path] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Generate land use damage cost coefficients.

    Args:
        output_dir: Directory for output files

    Returns:
        Tuple of (DataFrame with coefficients, metadata dict)
    """
    print("=" * 70)
    print("Generating Land Use Damage Costs")
    print("=" * 70)

    # Initialize
    dm = DataSourceManager()

    # Load country list
    print("\n1. Loading country list...")
    countries_df = load_tvp_country_list()

    if countries_df.empty:
        logger.warning("Using fallback country list")
        country_codes = ['DEU', 'USA', 'CHN', 'IND', 'GBR', 'FRA', 'JPN', 'BRA',
                        'IDN', 'MEX', 'AUS', 'SAU', 'ZAF', 'KEN', 'COL', 'PER']
    else:
        country_codes = countries_df['ISO3'].tolist()

    print(f"   Countries: {len(country_codes)}")

    # Display base costs
    print("\n2. Base EPS costs (EUR/ha/year, global average):")
    for land_type in LAND_USE_TYPES:
        if land_type in EPS_BASE_VALUES_EUR:
            total_eur = sum(v for k, v in EPS_BASE_VALUES_EUR[land_type].items()
                          if k in ECOSYSTEM_SERVICES)
            print(f"   {land_type:18s}: €{total_eur:,.0f}")

    # Fetch GDP data
    print("\n3. Fetching GDP data for value transfer...")
    gdp_data = dm.fetch_gdp_per_capita_ppp(country_codes, year=BASE_YEAR)
    print(f"   Retrieved data for {len(gdp_data)} countries")

    base_gdp = gdp_data.get(BASE_COUNTRY, gdp_data.mean())

    # Generate costs for all countries
    print("\n4. Calculating country-specific costs...")

    results = []

    for country in country_codes:
        country_gdp = gdp_data.get(country, gdp_data.mean())

        # GDP adjustment (income elasticity = 1.0)
        if base_gdp > 0 and country_gdp > 0:
            gdp_adjustment = country_gdp / base_gdp
        else:
            gdp_adjustment = 1.0

        lanca_factor = get_lanca_factor(country)
        bio_class = get_biodiversity_class(country)

        for land_type in LAND_USE_TYPES:
            costs = calculate_land_use_cost(land_type, country, gdp_adjustment)

            results.append({
                'country': country,
                'land_use_type': land_type,
                'working_capacity': costs['working_capacity'],
                'water_treatment': costs['water_treatment'],
                'crop_growth': costs['crop_growth'],
                'biodiversity': costs['biodiversity'],
                'total_usd_per_ha_year': costs['total'],
                'lanca_factor': lanca_factor,
                'biodiversity_class': bio_class,
                'gdp_adjustment': round(gdp_adjustment, 4)
            })

    # Create DataFrame
    df = pd.DataFrame(results)

    print(f"   Generated {len(df)} records")
    print(f"   ({len(country_codes)} countries × {len(LAND_USE_TYPES)} land types)")

    # Create summary statistics
    print("\n5. Summary by land use type (mean across countries):")
    for land_type in LAND_USE_TYPES:
        land_data = df[df['land_use_type'] == land_type]['total_usd_per_ha_year']
        if land_data.max() > 0:
            print(f"   {land_type:18s}: min=${land_data.min():,.0f}, "
                  f"max=${land_data.max():,.0f}, mean=${land_data.mean():,.0f}")

    # Create pivot table
    print("\n6. Creating output formats...")

    df_pivot = df.pivot_table(
        index='country',
        columns='land_use_type',
        values='total_usd_per_ha_year',
        aggfunc='first'
    )
    df_pivot = df_pivot[LAND_USE_TYPES]

    # Prepare metadata
    metadata = {
        'indicator': 'Land Use',
        'generated_date': datetime.now().isoformat(),
        'source_methodology': 'EPS 2015d + LANCA characterization factors',
        'base_country': BASE_COUNTRY,
        'base_year': BASE_YEAR,
        'currency': 'USD',
        'unit': 'USD per hectare per year',
        'eur_usd_rate': EUR_USD_2020,
        'n_countries': df['country'].nunique(),
        'land_use_types': LAND_USE_TYPES,
        'ecosystem_services': ECOSYSTEM_SERVICES,
        'script_version': '1.0',
        'script_name': '004_generate_land_use.py',
        'notes': 'Natural land types (forest, wetland, other_natural) have zero cost as reference state'
    }

    # Validate
    print("\n7. Validating output...")
    validation = validate_output(df, expected_countries=len(country_codes))

    # Save outputs
    print("\n8. Saving output files...")

    save_generated_data(
        df=df_pivot.reset_index(),
        output_name='land_use_damage_costs',
        output_dir=output_dir,
        metadata=metadata
    )

    save_generated_data(
        df=df,
        output_name='land_use_damage_costs_detailed',
        output_dir=output_dir,
        metadata=metadata
    )

    print("\n" + "=" * 70)
    print("Generation complete!")
    print("=" * 70)

    return df_pivot, metadata


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    df, metadata = generate_land_use_costs()

    print("\nSample Results (first 10 countries):")
    print("-" * 70)
    print(df.head(10).to_string())

    print("\nLand use type descriptions:")
    print("-" * 70)
    for land_type, data in EPS_BASE_VALUES_EUR.items():
        desc = data.get('description', 'N/A')
        print(f"  {land_type}: {desc}")

    print("\nBiodiversity regional factors:")
    print("-" * 70)
    for bio_class, factor in LANCA_REGIONAL_FACTORS.items():
        print(f"  {bio_class}: {factor}x")
