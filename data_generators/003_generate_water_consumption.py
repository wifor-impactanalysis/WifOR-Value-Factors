"""
Generate Water Consumption Damage Costs

Replaces: 220511_Water consumption_update.xlsx

EXPERIMENTAL - This methodology has high uncertainty and requires review.

This script generates damage cost coefficients for freshwater consumption,
implementing a combined shadow pricing and DALY-based approach.

Sources:
    - WULCA: AWARE scarcity factors
    - Ligthart & van Harmelen (2019): Shadow pricing methodology
    - Debarre et al. (2022): Health damage methodology
    - GBD Study: DALYs from water scarcity

Damage Components:
    - Economic damages (shadow price of water scarcity)
    - Health damages (DALYs from inadequate water access)

Methodology:
    - AWARE factors characterize local water scarcity (0.1 to 100)
    - Shadow price reflects economic value in water-scarce regions
    - Health damages valued via DALY × VSLY

EXPERIMENTAL STATUS:
    - High uncertainty in both economic and health damage estimates
    - Results may be difficult to explain for some countries
    - Methodology under review - use with caution

Reference: INPUT_FILES_METHODOLOGY.md Section 2.3

Organization: Transition Valuation Project under Greenings custodianship
Version: 1.0 (EXPERIMENTAL)
Last Updated: 2026-02-02
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple, List
import warnings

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
# EXPERIMENTAL WARNING
# =============================================================================

warnings.warn(
    "Water Consumption methodology is EXPERIMENTAL. "
    "Results have high uncertainty and may be difficult to interpret. "
    "Use with caution and document limitations.",
    UserWarning
)


# =============================================================================
# Constants and Parameters
# =============================================================================

# Global average water price (USD per cubic meter)
# Used as base for shadow pricing
GLOBAL_AVG_WATER_PRICE = 0.50

# AWARE factor ranges
# AWARE = Available Water Remaining (inverse of scarcity)
# Low values = water abundant, High values = water scarce
AWARE_RANGES = {
    'abundant': (0.1, 1.0),
    'moderate': (1.0, 10.0),
    'scarce': (10.0, 50.0),
    'extreme_scarcity': (50.0, 100.0)
}

# Simplified AWARE factors by region
# In production, these should come from WULCA database at watershed level
COUNTRY_AWARE_FACTORS = {
    # Water-scarce countries (high AWARE = high scarcity)
    'SAU': 80.0,
    'ARE': 75.0,
    'KWT': 70.0,
    'QAT': 75.0,
    'BHR': 72.0,
    'YEM': 65.0,
    'JOR': 60.0,
    'ISR': 45.0,
    'PSE': 50.0,
    'LBY': 55.0,
    'EGY': 40.0,
    'DZA': 35.0,
    'TUN': 30.0,
    'MAR': 25.0,
    'PAK': 35.0,
    'IRN': 40.0,
    'IRQ': 35.0,
    'SYR': 45.0,
    'AFG': 30.0,
    'ZAF': 25.0,
    'AUS': 20.0,  # Varies greatly by region
    'ESP': 15.0,
    'MEX': 18.0,
    'USA': 12.0,  # National average, varies greatly

    # Water-abundant countries (low AWARE = low scarcity)
    'BRA': 2.0,
    'CAN': 1.5,
    'RUS': 3.0,
    'NOR': 0.5,
    'SWE': 0.8,
    'FIN': 0.6,
    'ISL': 0.3,
    'NZL': 1.0,
    'COL': 1.5,
    'PER': 2.5,
    'CHL': 8.0,  # Varies north to south
    'ARG': 3.0,
    'VEN': 2.0,
    'COD': 1.0,
    'COG': 0.8,
    'GAB': 0.5,
    'CMR': 1.2,
    'IDN': 2.0,
    'MYS': 1.5,
    'PNG': 0.5,
}
# Default AWARE factor for unlisted countries
DEFAULT_AWARE = 10.0

# Shadow price multiplier based on AWARE
# Higher scarcity = higher shadow price
def calculate_shadow_price_multiplier(aware_factor: float) -> float:
    """Calculate shadow price multiplier from AWARE factor."""
    # Logarithmic relationship to avoid extreme values
    return 1 + np.log10(max(1, aware_factor))

# Health damage parameters
# DALYs per cubic meter of water scarcity (global average estimate)
# This is highly uncertain and location-dependent
DALY_PER_M3_SCARCITY = 0.00001  # Very rough estimate

# Value of Statistical Life Year
VSLY_GLOBAL = 200000

# Base country
BASE_COUNTRY = 'DEU'
BASE_YEAR = 2020


# =============================================================================
# Calculation Functions
# =============================================================================

def get_aware_factor(country_code: str) -> float:
    """
    Get AWARE factor for a country.

    Note: In production, this should use watershed-level AWARE data.

    Args:
        country_code: ISO3 country code

    Returns:
        AWARE factor (0.1 to 100)
    """
    return COUNTRY_AWARE_FACTORS.get(country_code, DEFAULT_AWARE)


def calculate_economic_damage(
    aware_factor: float,
    base_price: float = GLOBAL_AVG_WATER_PRICE
) -> float:
    """
    Calculate economic damage (shadow price) per cubic meter.

    Args:
        aware_factor: AWARE scarcity factor
        base_price: Base water price (USD/m³)

    Returns:
        Shadow price in USD per cubic meter
    """
    multiplier = calculate_shadow_price_multiplier(aware_factor)
    return base_price * multiplier


def calculate_health_damage(
    aware_factor: float,
    vsly: float = VSLY_GLOBAL
) -> float:
    """
    Calculate health damage per cubic meter consumed.

    Higher water scarcity leads to greater health impacts from
    water stress on populations.

    Args:
        aware_factor: AWARE scarcity factor
        vsly: Value of Statistical Life Year

    Returns:
        Health damage in USD per cubic meter
    """
    # Scale DALY impact by scarcity
    # More scarcity = more health impact per unit consumed
    scarcity_factor = min(aware_factor / 10, 10)  # Cap at 10x
    daly_per_m3 = DALY_PER_M3_SCARCITY * scarcity_factor

    return daly_per_m3 * vsly


def calculate_water_damage_cost(
    country_code: str,
    country_gdp: float,
    base_gdp: float
) -> Dict[str, float]:
    """
    Calculate total water consumption damage cost for a country.

    Args:
        country_code: ISO3 country code
        country_gdp: Country GDP per capita
        base_gdp: Base country GDP per capita

    Returns:
        Dictionary with damage components
    """
    aware_factor = get_aware_factor(country_code)

    # Economic damage (shadow price)
    economic = calculate_economic_damage(aware_factor)

    # Health damage (DALY-based)
    # Adjust VSLY for income
    if base_gdp > 0 and country_gdp > 0:
        country_vsly = VSLY_GLOBAL * (country_gdp / base_gdp)
    else:
        country_vsly = VSLY_GLOBAL

    health = calculate_health_damage(aware_factor, country_vsly)

    return {
        'economic_damage': round(economic, 4),
        'health_damage': round(health, 4),
        'total': round(economic + health, 4),
        'aware_factor': aware_factor
    }


# =============================================================================
# Main Generation Function
# =============================================================================

def generate_water_consumption_costs(
    output_dir: Optional[Path] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Generate water consumption damage cost coefficients.

    EXPERIMENTAL - Results should be used with caution.

    Args:
        output_dir: Directory for output files

    Returns:
        Tuple of (DataFrame with coefficients, metadata dict)
    """
    print("=" * 70)
    print("Generating Water Consumption Damage Costs")
    print("=" * 70)
    print("\n⚠️  WARNING: This methodology is EXPERIMENTAL")
    print("   Results have high uncertainty - use with caution\n")

    # Initialize
    dm = DataSourceManager()

    # Load country list
    print("1. Loading country list...")
    countries_df = load_tvp_country_list()

    if countries_df.empty:
        logger.warning("Using fallback country list")
        country_codes = ['DEU', 'USA', 'CHN', 'IND', 'GBR', 'FRA', 'JPN', 'BRA',
                        'SAU', 'ARE', 'AUS', 'ZAF', 'EGY', 'ISR', 'MEX', 'CAN']
    else:
        country_codes = countries_df['ISO3'].tolist()

    print(f"   Countries: {len(country_codes)}")

    # Fetch GDP data
    print("\n2. Fetching GDP data...")
    gdp_data = dm.fetch_gdp_per_capita_ppp(country_codes, year=BASE_YEAR)
    base_gdp = gdp_data.get(BASE_COUNTRY, gdp_data.mean())

    # Generate costs
    print("\n3. Calculating damage costs...")

    results = []
    for country in country_codes:
        country_gdp = gdp_data.get(country, gdp_data.mean())

        costs = calculate_water_damage_cost(country, country_gdp, base_gdp)

        results.append({
            'country': country,
            'aware_factor': costs['aware_factor'],
            'economic_damage_usd_per_m3': costs['economic_damage'],
            'health_damage_usd_per_m3': costs['health_damage'],
            'total_damage_usd_per_m3': costs['total'],
            'gdp_per_capita_ppp': round(country_gdp, 2) if not pd.isna(country_gdp) else None
        })

    df = pd.DataFrame(results)

    print(f"   Generated {len(df)} records")

    # Summary statistics
    print("\n4. Summary by AWARE range:")
    for name, (low, high) in AWARE_RANGES.items():
        subset = df[(df['aware_factor'] >= low) & (df['aware_factor'] < high)]
        if len(subset) > 0:
            print(f"   {name}: {len(subset)} countries, "
                  f"mean cost=${subset['total_damage_usd_per_m3'].mean():.4f}/m³")

    # Prepare metadata
    metadata = {
        'indicator': 'Water Consumption',
        'status': 'EXPERIMENTAL',
        'generated_date': datetime.now().isoformat(),
        'source_methodology': 'AWARE-based shadow pricing + DALY health damages',
        'base_country': BASE_COUNTRY,
        'base_year': BASE_YEAR,
        'currency': 'USD',
        'unit': 'USD per cubic meter',
        'n_countries': df['country'].nunique(),
        'global_avg_water_price': GLOBAL_AVG_WATER_PRICE,
        'vsly_used': VSLY_GLOBAL,
        'script_version': '1.0',
        'script_name': '003_generate_water_consumption.py',
        'warning': 'EXPERIMENTAL - High uncertainty, use with caution'
    }

    # Save outputs
    print("\n5. Saving output files...")

    save_generated_data(
        df=df,
        output_name='water_consumption_damage_costs_EXPERIMENTAL',
        output_dir=output_dir,
        metadata=metadata
    )

    print("\n" + "=" * 70)
    print("Generation complete (EXPERIMENTAL)")
    print("⚠️  Review results carefully before use")
    print("=" * 70)

    return df, metadata


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    df, metadata = generate_water_consumption_costs()

    print("\nSample Results (sorted by total damage):")
    print("-" * 70)
    print(df.nlargest(15, 'total_damage_usd_per_m3').to_string(index=False))

    print("\n\nCountries with lowest water damage costs:")
    print("-" * 70)
    print(df.nsmallest(10, 'total_damage_usd_per_m3').to_string(index=False))
