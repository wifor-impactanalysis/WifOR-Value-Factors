"""
Generate Occupational Health & Safety (OHS) Damage Costs

Replaces: 220616_monetization_value_per_incident_NEW.xlsx

This script fetches OHS data from original sources and calculates
DALY-based damage costs for workplace incidents.

Sources:
    - Eurostat: Accident rates by NACE sector
    - WHO: Life expectancy data
    - GBD Study: Disability weights
    - WifOR: VSLY methodology

Methodology:
    - DALY = YLL (Years of Life Lost) + YLD (Years Lived with Disability)
    - Monetary value = DALY × VSLY (Value of Statistical Life Year)
    - Value transfer via income elasticity adjustment

Reference: INPUT_FILES_METHODOLOGY.md Section 3.2

Organization: Transition Valuation Project under Greenings custodianship
Version: 1.0
Last Updated: 2026-02-02
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple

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

# Global VSLY from WifOR methodology (USD 2020)
VSLY_GLOBAL = 200000

# Incident categories with disability weights and durations
# Source: GBD 2019 disability weights, WifOR methodology
INCIDENT_CATEGORIES = {
    'fatal': {
        'disability_weight': 1.0,
        'duration_years': None,  # Calculated from life expectancy
        'description': 'Fatal accidents at work'
    },
    'permanent_disability': {
        'disability_weight': 0.60,
        'duration_years': 20,  # Average remaining working years
        'description': 'Accidents causing permanent disability'
    },
    'severe_temporary': {
        'disability_weight': 0.30,
        'duration_years': 0.75,  # 9 months average
        'description': 'Severe temporary disability (>6 months)'
    },
    'mild_temporary': {
        'disability_weight': 0.10,
        'duration_years': 0.08,  # ~1 month average
        'description': 'Mild temporary disability (<6 months)'
    }
}

# Average age at workplace incident (for YLL calculation)
AVERAGE_AGE_AT_INCIDENT = 40

# Income elasticity for VSL transfer
VSL_INCOME_ELASTICITY = 1.0

# Base country for value transfer
BASE_COUNTRY = 'DEU'


# =============================================================================
# Data Fetching Functions
# =============================================================================

def fetch_life_expectancy(dm: DataSourceManager, countries: list) -> pd.Series:
    """
    Fetch life expectancy at birth from World Bank (with fallback).

    Args:
        dm: DataSourceManager instance
        countries: List of ISO3 country codes

    Returns:
        Series of life expectancy indexed by country code
    """
    logger.info("Fetching life expectancy data from World Bank...")

    # Use DataSourceManager's method which has fallback support
    life_exp = dm.fetch_life_expectancy(countries=countries, use_fallback=True)

    if life_exp.empty:
        logger.warning("No life expectancy data found, using default 75 years")
        return pd.Series({c: 75.0 for c in countries})

    return life_exp


def fetch_gdp_per_capita(dm: DataSourceManager, countries: list, year: int = 2020) -> pd.Series:
    """
    Fetch GDP per capita (PPP) for value transfer (with fallback).

    Args:
        dm: DataSourceManager instance
        countries: List of ISO3 country codes
        year: Reference year

    Returns:
        Series of GDP per capita indexed by country code
    """
    logger.info(f"Fetching GDP per capita (PPP) for {year}...")

    return dm.fetch_gdp_per_capita_ppp(countries, year, use_fallback=True)


def get_disability_weights() -> Dict[str, float]:
    """
    Get disability weights for incident categories.

    Note: In production, these should be fetched from GBD database.
    Currently using literature values from WifOR methodology.

    Returns:
        Dictionary mapping incident category to disability weight
    """
    return {cat: params['disability_weight'] for cat, params in INCIDENT_CATEGORIES.items()}


# =============================================================================
# DALY Calculation Functions
# =============================================================================

def calculate_yll(
    life_expectancy: float,
    age_at_death: float = AVERAGE_AGE_AT_INCIDENT,
    discount_rate: float = 0.0
) -> float:
    """
    Calculate Years of Life Lost (YLL) for fatal incidents.

    Args:
        life_expectancy: Life expectancy at birth
        age_at_death: Age at time of fatal incident
        discount_rate: Social discount rate (0 for undiscounted)

    Returns:
        Years of life lost
    """
    remaining_years = max(0, life_expectancy - age_at_death)

    if discount_rate > 0:
        # Apply discounting: PV = sum(1/(1+r)^t) for t=1 to remaining_years
        yll = sum(1 / (1 + discount_rate) ** t for t in range(1, int(remaining_years) + 1))
    else:
        yll = remaining_years

    return yll


def calculate_yld(
    disability_weight: float,
    duration_years: float
) -> float:
    """
    Calculate Years Lived with Disability (YLD) for non-fatal incidents.

    Args:
        disability_weight: GBD disability weight (0-1)
        duration_years: Duration of disability in years

    Returns:
        Years lived with disability
    """
    return disability_weight * duration_years


def calculate_daly_per_incident(
    incident_category: str,
    life_expectancy: float,
    age_at_incident: float = AVERAGE_AGE_AT_INCIDENT
) -> float:
    """
    Calculate DALY per incident for a given category.

    Args:
        incident_category: Category name (fatal, permanent_disability, etc.)
        life_expectancy: Life expectancy in years
        age_at_incident: Age at time of incident

    Returns:
        DALY value per incident
    """
    params = INCIDENT_CATEGORIES.get(incident_category)
    if params is None:
        raise ValueError(f"Unknown incident category: {incident_category}")

    dw = params['disability_weight']

    if incident_category == 'fatal':
        # YLL only for fatal incidents
        return calculate_yll(life_expectancy, age_at_incident)
    else:
        # YLD for non-fatal incidents
        duration = params['duration_years']
        return calculate_yld(dw, duration)


# =============================================================================
# Damage Cost Calculation
# =============================================================================

def calculate_damage_cost_per_incident(
    incident_category: str,
    life_expectancy: float,
    vsly: float,
    age_at_incident: float = AVERAGE_AGE_AT_INCIDENT
) -> float:
    """
    Calculate monetary damage cost per incident.

    Args:
        incident_category: Category name
        life_expectancy: Life expectancy in years
        vsly: Value of Statistical Life Year (country-specific)
        age_at_incident: Age at time of incident

    Returns:
        Damage cost in USD per incident
    """
    daly = calculate_daly_per_incident(incident_category, life_expectancy, age_at_incident)
    return daly * vsly


def calculate_country_vsly(
    base_vsly: float,
    base_gdp: float,
    country_gdp: float,
    elasticity: float = VSL_INCOME_ELASTICITY
) -> float:
    """
    Calculate country-specific VSLY using income elasticity.

    Args:
        base_vsly: VSLY in base country (USD)
        base_gdp: GDP per capita in base country
        country_gdp: GDP per capita in target country
        elasticity: Income elasticity of VSL

    Returns:
        Country-specific VSLY in USD
    """
    return ValueTransfer.income_elasticity_adjustment(
        base_value=base_vsly,
        base_gdp_per_capita=base_gdp,
        target_gdp_per_capita=country_gdp,
        elasticity=elasticity
    )


# =============================================================================
# Main Generation Function
# =============================================================================

def generate_ohs_damage_costs(
    output_dir: Optional[Path] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Generate OHS damage cost coefficients for all countries and incident types.

    Args:
        output_dir: Directory for output files

    Returns:
        Tuple of (DataFrame with coefficients, metadata dict)
    """
    print("=" * 70)
    print("Generating Occupational Health & Safety Damage Costs")
    print("=" * 70)

    # Initialize
    dm = DataSourceManager()
    config = load_config()

    # Load country list
    print("\n1. Loading country list...")
    countries_df = load_tvp_country_list()

    if countries_df.empty:
        # Fallback: use a minimal list for testing
        logger.warning("Using fallback country list")
        country_codes = ['DEU', 'USA', 'CHN', 'IND', 'GBR', 'FRA', 'JPN', 'BRA']
    else:
        country_codes = countries_df['ISO3'].tolist()

    print(f"   Countries: {len(country_codes)}")

    # Fetch data
    print("\n2. Fetching external data...")

    print("   - Life expectancy...")
    life_exp = fetch_life_expectancy(dm, country_codes)
    print(f"     Retrieved for {len(life_exp)} countries")

    print("   - GDP per capita (PPP)...")
    gdp_data = fetch_gdp_per_capita(dm, country_codes, year=2020)
    print(f"     Retrieved for {len(gdp_data)} countries")

    # Get base country GDP
    base_gdp = gdp_data.get(BASE_COUNTRY)
    if base_gdp is None or pd.isna(base_gdp):
        base_gdp = gdp_data.mean()
        logger.warning(f"Base country {BASE_COUNTRY} GDP not found, using mean: {base_gdp:.0f}")

    # Calculate damage costs
    print("\n3. Calculating damage costs...")

    results = []
    incident_categories = list(INCIDENT_CATEGORIES.keys())

    for country in country_codes:
        # Get country data (with fallbacks)
        country_life_exp = life_exp.get(country, 75.0)
        country_gdp = gdp_data.get(country, gdp_data.mean())

        # Calculate country-specific VSLY
        country_vsly = calculate_country_vsly(VSLY_GLOBAL, base_gdp, country_gdp)

        for category in incident_categories:
            # Calculate damage cost
            damage_cost = calculate_damage_cost_per_incident(
                incident_category=category,
                life_expectancy=country_life_exp,
                vsly=country_vsly
            )

            # Calculate DALY for reference
            daly = calculate_daly_per_incident(category, country_life_exp)

            results.append({
                'country': country,
                'incident_category': category,
                'daly_per_incident': round(daly, 4),
                'vsly_usd': round(country_vsly, 2),
                'damage_cost_usd_per_incident': round(damage_cost, 2),
                'life_expectancy': round(country_life_exp, 1),
                'gdp_per_capita_ppp': round(country_gdp, 2) if not pd.isna(country_gdp) else None
            })

    # Create DataFrame
    df = pd.DataFrame(results)

    print(f"   Generated {len(df)} records")
    print(f"   Countries: {df['country'].nunique()}")
    print(f"   Categories: {df['incident_category'].nunique()}")

    # Create pivot table for easier use
    print("\n4. Creating output formats...")

    df_pivot = df.pivot_table(
        index='country',
        columns='incident_category',
        values='damage_cost_usd_per_incident',
        aggfunc='first'
    )

    # Reorder columns (handle case where some categories might be missing)
    available_cols = [c for c in incident_categories if c in df_pivot.columns]
    if available_cols:
        df_pivot = df_pivot[available_cols]
        # Add any missing columns with NaN
        for cat in incident_categories:
            if cat not in df_pivot.columns:
                df_pivot[cat] = np.nan
        df_pivot = df_pivot[incident_categories]
    else:
        # If no columns available, create empty DataFrame with expected structure
        logger.warning("No valid damage cost data generated, creating empty structure")
        df_pivot = pd.DataFrame(index=country_codes, columns=incident_categories)

    # Add summary columns
    df_pivot['mean_cost'] = df_pivot[incident_categories].mean(axis=1)

    # Prepare metadata
    metadata = {
        'indicator': 'Occupational Health & Safety',
        'generated_date': datetime.now().isoformat(),
        'source_methodology': 'DALY-based valuation (YLL + YLD)',
        'value_transfer': f'Income elasticity = {VSL_INCOME_ELASTICITY}',
        'base_country': BASE_COUNTRY,
        'base_vsly_usd': VSLY_GLOBAL,
        'base_year': 2020,
        'currency': 'USD',
        'n_countries': df['country'].nunique(),
        'n_categories': len(incident_categories),
        'categories': incident_categories,
        'average_age_at_incident': AVERAGE_AGE_AT_INCIDENT,
        'script_version': '1.0',
        'script_name': '006_generate_ohs.py'
    }

    # Validate
    print("\n5. Validating output...")
    validation = validate_output(df, expected_countries=len(country_codes))
    if validation['errors']:
        for error in validation['errors']:
            logger.error(error)
    if validation['warnings']:
        for warning in validation['warnings']:
            logger.warning(warning)

    stats = validation['stats']
    if 'min' in stats:
        print(f"   Min damage cost: ${stats['min']:,.0f}")
        print(f"   Max damage cost: ${stats['max']:,.0f}")
        print(f"   Mean damage cost: ${stats['mean']:,.0f}")
    else:
        print("   Stats: Calculated from damage_cost_usd_per_incident column")
        cost_col = 'damage_cost_usd_per_incident'
        if cost_col in df.columns:
            print(f"   Min: ${df[cost_col].min():,.0f}")
            print(f"   Max: ${df[cost_col].max():,.0f}")
            print(f"   Mean: ${df[cost_col].mean():,.0f}")

    # Save output
    print("\n6. Saving output files...")

    output_paths = save_generated_data(
        df=df_pivot.reset_index(),
        output_name='ohs_damage_costs',
        output_dir=output_dir,
        metadata=metadata
    )

    # Also save detailed version
    save_generated_data(
        df=df,
        output_name='ohs_damage_costs_detailed',
        output_dir=output_dir,
        metadata=metadata
    )

    print("\n" + "=" * 70)
    print("Generation complete!")
    print(f"Output files saved to: {output_dir or 'generated/'}")
    print("=" * 70)

    return df_pivot, metadata


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    # Run generation
    df, metadata = generate_ohs_damage_costs()

    # Print sample results
    print("\nSample Results (first 10 countries):")
    print("-" * 70)
    print(df.head(10).to_string())

    print("\nMetadata:")
    print("-" * 70)
    for key, value in metadata.items():
        print(f"  {key}: {value}")
