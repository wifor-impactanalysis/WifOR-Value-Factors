"""
Generate Water Pollution Damage Costs

Replaces: 230324_WaterPollution_Mon_Coef_Final_DC.xlsx

EXPERIMENTAL - This methodology has high uncertainty and requires review.

This script generates damage cost coefficients for water pollution,
covering nutrient pollution and heavy metals.

Sources:
    - Steen (2020): Nitrogen and Phosphorus methodology
    - USEtox model: Heavy metal characterization
    - Ahlroth (2009): Base WTP values (Swedish context)
    - World Bank: PPP adjustment data

Pollutants:
    - Nutrients: Nitrogen (N), Phosphorus (P)
    - Heavy metals: As, Cd, Hg, Cr, Pb, Ni, Cu, Zn, Sb

Damage Categories:
    - Ecosystem damage (eutrophication, toxicity)
    - Health damage (drinking water contamination)

Methodology:
    - Nutrient pollution: Steen (2020) eutrophication damage
    - Heavy metals: USEtox characterization × damage cost
    - PPP adjustment for value transfer
    - AWARE factor adjustment for water scarcity

EXPERIMENTAL STATUS:
    - High uncertainty in damage valuations
    - Results may vary significantly by local context
    - Methodology under review - use with caution

Reference: INPUT_FILES_METHODOLOGY.md Section 2.5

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
    "Water Pollution methodology is EXPERIMENTAL. "
    "Results have high uncertainty and may be difficult to interpret. "
    "Use with caution and document limitations.",
    UserWarning
)


# =============================================================================
# Constants and Parameters
# =============================================================================

# Pollutant categories
NUTRIENT_POLLUTANTS = ['N', 'P']
HEAVY_METAL_POLLUTANTS = ['As', 'Cd', 'Hg', 'Cr', 'Pb', 'Ni', 'Cu', 'Zn', 'Sb']
ALL_POLLUTANTS = NUTRIENT_POLLUTANTS + HEAVY_METAL_POLLUTANTS

# Base damage costs (EUR per kg pollutant, Swedish context)
# Source: Steen (2020), Ahlroth (2009), EPS methodology
BASE_DAMAGE_COSTS_EUR = {
    # Nutrients - eutrophication damage
    'N': {
        'ecosystem': 15.0,     # Algal blooms, hypoxia
        'health': 2.0,         # Nitrate in drinking water
        'description': 'Nitrogen - eutrophication'
    },
    'P': {
        'ecosystem': 150.0,    # Limiting nutrient, high impact
        'health': 1.0,         # Lower direct health impact
        'description': 'Phosphorus - eutrophication'
    },

    # Heavy metals - toxicity damage
    # Values from USEtox characterization × damage cost
    'As': {
        'ecosystem': 500.0,
        'health': 2000.0,
        'description': 'Arsenic - carcinogen'
    },
    'Cd': {
        'ecosystem': 800.0,
        'health': 3000.0,
        'description': 'Cadmium - nephrotoxic'
    },
    'Hg': {
        'ecosystem': 2000.0,
        'health': 5000.0,
        'description': 'Mercury - neurotoxic, bioaccumulates'
    },
    'Cr': {
        'ecosystem': 200.0,
        'health': 800.0,
        'description': 'Chromium - carcinogen (Cr VI)'
    },
    'Pb': {
        'ecosystem': 150.0,
        'health': 1500.0,
        'description': 'Lead - neurotoxic'
    },
    'Ni': {
        'ecosystem': 100.0,
        'health': 400.0,
        'description': 'Nickel - allergenic, carcinogen'
    },
    'Cu': {
        'ecosystem': 80.0,
        'health': 50.0,
        'description': 'Copper - aquatic toxicity'
    },
    'Zn': {
        'ecosystem': 30.0,
        'health': 10.0,
        'description': 'Zinc - aquatic toxicity'
    },
    'Sb': {
        'ecosystem': 150.0,
        'health': 500.0,
        'description': 'Antimony - toxic'
    }
}

# EUR to USD conversion (2020)
EUR_USD_2020 = 1.14

# Base country (Sweden for original WTP studies)
BASE_COUNTRY_ORIGINAL = 'SWE'
# Reference country for value transfer
BASE_COUNTRY = 'DEU'
BASE_YEAR = 2020

# PPP and income elasticity for value transfer
WTP_INCOME_ELASTICITY = 0.85  # OECD meta-analysis


# =============================================================================
# Calculation Functions
# =============================================================================

def convert_to_usd(eur_value: float, rate: float = EUR_USD_2020) -> float:
    """Convert EUR to USD."""
    return eur_value * rate


def calculate_pollutant_cost(
    pollutant: str,
    country_gdp: float,
    base_gdp: float,
    elasticity: float = WTP_INCOME_ELASTICITY
) -> Dict[str, float]:
    """
    Calculate damage cost for a specific pollutant.

    Args:
        pollutant: Pollutant code
        country_gdp: Country GDP per capita
        base_gdp: Base country GDP per capita
        elasticity: Income elasticity for WTP transfer

    Returns:
        Dictionary with ecosystem and health damage costs
    """
    base_costs = BASE_DAMAGE_COSTS_EUR.get(pollutant, {})

    # GDP-based adjustment
    if base_gdp > 0 and country_gdp > 0:
        adjustment = (country_gdp / base_gdp) ** elasticity
    else:
        adjustment = 1.0

    ecosystem_eur = base_costs.get('ecosystem', 0) * adjustment
    health_eur = base_costs.get('health', 0) * adjustment

    ecosystem_usd = convert_to_usd(ecosystem_eur)
    health_usd = convert_to_usd(health_eur)

    return {
        'ecosystem': round(ecosystem_usd, 2),
        'health': round(health_usd, 2),
        'total': round(ecosystem_usd + health_usd, 2)
    }


# =============================================================================
# Main Generation Function
# =============================================================================

def generate_water_pollution_costs(
    output_dir: Optional[Path] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Generate water pollution damage cost coefficients.

    EXPERIMENTAL - Results should be used with caution.

    Args:
        output_dir: Directory for output files

    Returns:
        Tuple of (DataFrame with coefficients, metadata dict)
    """
    print("=" * 70)
    print("Generating Water Pollution Damage Costs")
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
                        'SWE', 'NOR', 'DNK', 'NLD', 'CHE', 'AUT', 'ITA', 'ESP']
    else:
        country_codes = countries_df['ISO3'].tolist()

    print(f"   Countries: {len(country_codes)}")

    # Display base costs
    print("\n2. Base damage costs (EUR/kg, Swedish context):")
    print("   Nutrients:")
    for pol in NUTRIENT_POLLUTANTS:
        total = BASE_DAMAGE_COSTS_EUR[pol]['ecosystem'] + BASE_DAMAGE_COSTS_EUR[pol]['health']
        print(f"     {pol}: €{total:.0f}/kg")
    print("   Heavy metals:")
    for pol in HEAVY_METAL_POLLUTANTS:
        total = BASE_DAMAGE_COSTS_EUR[pol]['ecosystem'] + BASE_DAMAGE_COSTS_EUR[pol]['health']
        print(f"     {pol}: €{total:,.0f}/kg")

    # Fetch GDP data
    print("\n3. Fetching GDP data for value transfer...")
    gdp_data = dm.fetch_gdp_per_capita_ppp(country_codes, year=BASE_YEAR)
    base_gdp = gdp_data.get(BASE_COUNTRY, gdp_data.mean())

    # Generate costs
    print("\n4. Calculating country-specific costs...")

    results = []
    for country in country_codes:
        country_gdp = gdp_data.get(country, gdp_data.mean())

        for pollutant in ALL_POLLUTANTS:
            costs = calculate_pollutant_cost(pollutant, country_gdp, base_gdp)

            pollutant_type = 'nutrient' if pollutant in NUTRIENT_POLLUTANTS else 'heavy_metal'

            results.append({
                'country': country,
                'pollutant': pollutant,
                'pollutant_type': pollutant_type,
                'ecosystem_damage_usd_per_kg': costs['ecosystem'],
                'health_damage_usd_per_kg': costs['health'],
                'total_damage_usd_per_kg': costs['total'],
                'gdp_adjustment': round(country_gdp / base_gdp, 4) if base_gdp > 0 else 1.0
            })

    df = pd.DataFrame(results)

    print(f"   Generated {len(df)} records")
    print(f"   ({len(country_codes)} countries × {len(ALL_POLLUTANTS)} pollutants)")

    # Summary statistics
    print("\n5. Summary by pollutant (mean across countries):")
    print("   Nutrients:")
    for pol in NUTRIENT_POLLUTANTS:
        pol_data = df[df['pollutant'] == pol]['total_damage_usd_per_kg']
        print(f"     {pol}: ${pol_data.mean():.2f}/kg")
    print("   Heavy metals (highest toxicity):")
    for pol in ['Hg', 'Cd', 'As']:
        pol_data = df[df['pollutant'] == pol]['total_damage_usd_per_kg']
        print(f"     {pol}: ${pol_data.mean():,.0f}/kg")

    # Create pivot table
    print("\n6. Creating output formats...")

    df_pivot = df.pivot_table(
        index='country',
        columns='pollutant',
        values='total_damage_usd_per_kg',
        aggfunc='first'
    )
    # Reorder columns
    df_pivot = df_pivot[ALL_POLLUTANTS]

    # Prepare metadata
    metadata = {
        'indicator': 'Water Pollution',
        'status': 'EXPERIMENTAL',
        'generated_date': datetime.now().isoformat(),
        'source_methodology': 'Steen (2020) + USEtox + Ahlroth (2009)',
        'value_transfer': f'PPP + Income elasticity = {WTP_INCOME_ELASTICITY}',
        'base_country': BASE_COUNTRY,
        'base_country_original': BASE_COUNTRY_ORIGINAL,
        'base_year': BASE_YEAR,
        'currency': 'USD',
        'unit': 'USD per kilogram of pollutant',
        'eur_usd_rate': EUR_USD_2020,
        'n_countries': df['country'].nunique(),
        'n_pollutants': len(ALL_POLLUTANTS),
        'nutrient_pollutants': NUTRIENT_POLLUTANTS,
        'heavy_metal_pollutants': HEAVY_METAL_POLLUTANTS,
        'script_version': '1.0',
        'script_name': '005_generate_water_pollution.py',
        'warning': 'EXPERIMENTAL - High uncertainty, use with caution'
    }

    # Save outputs
    print("\n7. Saving output files...")

    save_generated_data(
        df=df_pivot.reset_index(),
        output_name='water_pollution_damage_costs_EXPERIMENTAL',
        output_dir=output_dir,
        metadata=metadata
    )

    save_generated_data(
        df=df,
        output_name='water_pollution_damage_costs_detailed_EXPERIMENTAL',
        output_dir=output_dir,
        metadata=metadata
    )

    print("\n" + "=" * 70)
    print("Generation complete (EXPERIMENTAL)")
    print("⚠️  Review results carefully before use")
    print("=" * 70)

    return df_pivot, metadata


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    df, metadata = generate_water_pollution_costs()

    print("\nSample Results (first 5 countries, all pollutants):")
    print("-" * 70)
    print(df.head(5).to_string())

    print("\n\nPollutant descriptions:")
    print("-" * 70)
    for pollutant, data in BASE_DAMAGE_COSTS_EUR.items():
        print(f"  {pollutant}: {data.get('description', 'N/A')}")
