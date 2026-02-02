"""
Test script for data generators using fallback data.

This script tests the generator logic without requiring external API access.
It uses pre-defined mock data for GDP, life expectancy, etc.

Organization: Transition Valuation Project under Greenings custodianship
"""

import sys
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent))

from generator_utils import (
    load_config,
    save_generated_data,
    load_tvp_country_list,
    validate_output,
    logger
)


# =============================================================================
# Mock Data (for testing without API access)
# =============================================================================

# Sample countries for testing
TEST_COUNTRIES = [
    'DEU', 'USA', 'CHN', 'IND', 'GBR', 'FRA', 'JPN', 'BRA',
    'CAN', 'AUS', 'KOR', 'MEX', 'IDN', 'TUR', 'SAU', 'ZAF',
    'ITA', 'ESP', 'NLD', 'CHE'
]

# Mock GDP per capita (PPP, USD 2020)
MOCK_GDP_DATA = {
    'DEU': 54000, 'USA': 63000, 'CHN': 18000, 'IND': 6500,
    'GBR': 47000, 'FRA': 47000, 'JPN': 42000, 'BRA': 15000,
    'CAN': 49000, 'AUS': 52000, 'KOR': 44000, 'MEX': 19000,
    'IDN': 12000, 'TUR': 31000, 'SAU': 46000, 'ZAF': 14000,
    'ITA': 43000, 'ESP': 40000, 'NLD': 57000, 'CHE': 72000
}

# Mock life expectancy (years)
MOCK_LIFE_EXP = {
    'DEU': 81.0, 'USA': 78.5, 'CHN': 77.0, 'IND': 70.0,
    'GBR': 81.0, 'FRA': 82.0, 'JPN': 84.0, 'BRA': 75.5,
    'CAN': 82.0, 'AUS': 83.0, 'KOR': 83.0, 'MEX': 75.0,
    'IDN': 72.0, 'TUR': 78.0, 'SAU': 75.0, 'ZAF': 64.0,
    'ITA': 83.0, 'ESP': 83.5, 'NLD': 82.0, 'CHE': 84.0
}


# =============================================================================
# Test Functions
# =============================================================================

def test_ohs_generator():
    """Test OHS damage cost generation with mock data."""
    print("\n" + "=" * 70)
    print("TEST: OHS Damage Cost Generator")
    print("=" * 70)

    # Parameters from 006_generate_ohs.py
    VSLY_GLOBAL = 200000
    BASE_COUNTRY = 'DEU'
    AVERAGE_AGE_AT_INCIDENT = 40

    INCIDENT_CATEGORIES = {
        'fatal': {'disability_weight': 1.0, 'duration_years': None},
        'permanent_disability': {'disability_weight': 0.60, 'duration_years': 20},
        'severe_temporary': {'disability_weight': 0.30, 'duration_years': 0.75},
        'mild_temporary': {'disability_weight': 0.10, 'duration_years': 0.08}
    }

    base_gdp = MOCK_GDP_DATA[BASE_COUNTRY]

    results = []
    for country in TEST_COUNTRIES:
        life_exp = MOCK_LIFE_EXP.get(country, 75.0)
        country_gdp = MOCK_GDP_DATA.get(country, base_gdp)

        # Calculate country VSLY
        country_vsly = VSLY_GLOBAL * (country_gdp / base_gdp)

        for category, params in INCIDENT_CATEGORIES.items():
            # Calculate DALY
            if category == 'fatal':
                daly = max(0, life_exp - AVERAGE_AGE_AT_INCIDENT)
            else:
                daly = params['disability_weight'] * params['duration_years']

            # Calculate damage cost
            damage_cost = daly * country_vsly

            results.append({
                'country': country,
                'incident_category': category,
                'daly_per_incident': round(daly, 4),
                'vsly_usd': round(country_vsly, 2),
                'damage_cost_usd_per_incident': round(damage_cost, 2)
            })

    df = pd.DataFrame(results)

    # Create pivot table
    df_pivot = df.pivot_table(
        index='country',
        columns='incident_category',
        values='damage_cost_usd_per_incident',
        aggfunc='first'
    )

    print(f"\nGenerated {len(df)} records for {len(TEST_COUNTRIES)} countries")
    print("\nSample Output (first 5 countries):")
    print(df_pivot.head().to_string())

    # Summary statistics
    print("\nSummary by Category:")
    for cat in INCIDENT_CATEGORIES.keys():
        cat_data = df[df['incident_category'] == cat]['damage_cost_usd_per_incident']
        print(f"  {cat}: min=${cat_data.min():,.0f}, max=${cat_data.max():,.0f}, mean=${cat_data.mean():,.0f}")

    # Save output
    metadata = {
        'indicator': 'OHS',
        'status': 'TEST',
        'n_countries': len(TEST_COUNTRIES),
        'generated_date': datetime.now().isoformat()
    }

    save_generated_data(
        df=df_pivot.reset_index(),
        output_name='TEST_ohs_damage_costs',
        metadata=metadata
    )

    return df_pivot


def test_air_pollution_generator():
    """Test Air Pollution damage cost generation with mock data."""
    print("\n" + "=" * 70)
    print("TEST: Air Pollution Damage Cost Generator")
    print("=" * 70)

    # Parameters from 001_generate_air_pollution.py
    POLLUTANTS = ['PM2.5', 'PM10', 'NOx', 'SOx', 'NMVOC', 'NH3']
    EUR_USD = 1.14
    INCOME_ELASTICITY = 1.0
    BASE_COUNTRY = 'DEU'

    # UBA base costs (EUR per ton)
    UBA_BASE_COSTS = {
        'PM2.5': 56800, 'PM10': 16200, 'NOx': 18800,
        'SOx': 16800, 'NMVOC': 3400, 'NH3': 35700
    }

    base_gdp = MOCK_GDP_DATA[BASE_COUNTRY]

    results = []
    for country in TEST_COUNTRIES:
        country_gdp = MOCK_GDP_DATA.get(country, base_gdp)
        adjustment = (country_gdp / base_gdp) ** INCOME_ELASTICITY

        for pollutant in POLLUTANTS:
            base_cost_eur = UBA_BASE_COSTS[pollutant]
            adjusted_cost = base_cost_eur * adjustment * EUR_USD

            results.append({
                'country': country,
                'pollutant': pollutant,
                'damage_cost_usd_per_ton': round(adjusted_cost, 2),
                'gdp_adjustment': round(adjustment, 4)
            })

    df = pd.DataFrame(results)

    # Create pivot table
    df_pivot = df.pivot_table(
        index='country',
        columns='pollutant',
        values='damage_cost_usd_per_ton',
        aggfunc='first'
    )
    df_pivot = df_pivot[POLLUTANTS]

    print(f"\nGenerated {len(df)} records for {len(TEST_COUNTRIES)} countries")
    print("\nSample Output (first 5 countries):")
    print(df_pivot.head().to_string())

    # Summary statistics
    print("\nSummary by Pollutant:")
    for pol in POLLUTANTS:
        pol_data = df[df['pollutant'] == pol]['damage_cost_usd_per_ton']
        print(f"  {pol}: min=${pol_data.min():,.0f}, max=${pol_data.max():,.0f}, mean=${pol_data.mean():,.0f}")

    # Save output
    metadata = {
        'indicator': 'Air Pollution',
        'status': 'TEST',
        'n_countries': len(TEST_COUNTRIES),
        'generated_date': datetime.now().isoformat()
    }

    save_generated_data(
        df=df_pivot.reset_index(),
        output_name='TEST_air_pollution_damage_costs',
        metadata=metadata
    )

    return df_pivot


def test_waste_generator():
    """Test Waste damage cost generation with mock data."""
    print("\n" + "=" * 70)
    print("TEST: Waste Damage Cost Generator")
    print("=" * 70)

    # Parameters
    WASTE_CATEGORIES = ['hazardous', 'non_hazardous']
    TREATMENT_METHODS = ['incineration', 'landfill', 'recovery']
    BASE_COUNTRY = 'DEU'
    SCC = 185  # USD per ton CO2e

    # Base costs (USD per ton waste, Germany)
    BASE_COSTS = {
        'hazardous': {'incineration': 280, 'landfill': 450, 'recovery': 0},
        'non_hazardous': {'incineration': 150, 'landfill': 200, 'recovery': 0}
    }

    base_gdp = MOCK_GDP_DATA[BASE_COUNTRY]

    results = []
    for country in TEST_COUNTRIES:
        country_gdp = MOCK_GDP_DATA.get(country, base_gdp)
        adjustment = country_gdp / base_gdp

        for category in WASTE_CATEGORIES:
            for treatment in TREATMENT_METHODS:
                base_cost = BASE_COSTS[category][treatment]
                adjusted_cost = base_cost * adjustment

                results.append({
                    'country': country,
                    'waste_category': category,
                    'treatment_method': treatment,
                    'damage_cost_usd_per_ton': round(adjusted_cost, 2)
                })

    df = pd.DataFrame(results)

    # Create pivot
    df_pivot = df.pivot_table(
        index=['country', 'waste_category'],
        columns='treatment_method',
        values='damage_cost_usd_per_ton',
        aggfunc='first'
    )

    print(f"\nGenerated {len(df)} records for {len(TEST_COUNTRIES)} countries")
    print("\nSample Output (first 10 rows):")
    print(df_pivot.head(10).to_string())

    # Save output
    save_generated_data(
        df=df_pivot.reset_index(),
        output_name='TEST_waste_damage_costs',
        metadata={'indicator': 'Waste', 'status': 'TEST'}
    )

    return df_pivot


def test_land_use_generator():
    """Test Land Use damage cost generation with mock data."""
    print("\n" + "=" * 70)
    print("TEST: Land Use Damage Cost Generator")
    print("=" * 70)

    LAND_USE_TYPES = ['urban', 'arable', 'pasture', 'forest']
    BASE_COUNTRY = 'DEU'
    EUR_USD = 1.14

    # EPS base costs (EUR per hectare per year)
    EPS_BASE_COSTS = {
        'urban': 3300, 'arable': 1100, 'pasture': 550, 'forest': 0
    }

    base_gdp = MOCK_GDP_DATA[BASE_COUNTRY]

    results = []
    for country in TEST_COUNTRIES:
        country_gdp = MOCK_GDP_DATA.get(country, base_gdp)
        adjustment = country_gdp / base_gdp

        for land_type in LAND_USE_TYPES:
            base_cost = EPS_BASE_COSTS[land_type]
            adjusted_cost = base_cost * adjustment * EUR_USD

            results.append({
                'country': country,
                'land_use_type': land_type,
                'damage_cost_usd_per_ha_year': round(adjusted_cost, 2)
            })

    df = pd.DataFrame(results)

    df_pivot = df.pivot_table(
        index='country',
        columns='land_use_type',
        values='damage_cost_usd_per_ha_year',
        aggfunc='first'
    )

    print(f"\nGenerated {len(df)} records for {len(TEST_COUNTRIES)} countries")
    print("\nSample Output (first 5 countries):")
    print(df_pivot.head().to_string())

    save_generated_data(
        df=df_pivot.reset_index(),
        output_name='TEST_land_use_damage_costs',
        metadata={'indicator': 'Land Use', 'status': 'TEST'}
    )

    return df_pivot


def compare_results():
    """Compare test results across generators."""
    print("\n" + "=" * 70)
    print("COMPARISON: Sample Damage Costs by Country")
    print("=" * 70)

    # Load generated test files
    generated_dir = Path(__file__).parent / "generated"

    comparison = []
    for country in ['DEU', 'USA', 'CHN', 'IND', 'BRA']:
        row = {'Country': country, 'GDP/capita': MOCK_GDP_DATA.get(country, 0)}

        # OHS - fatal incident cost
        try:
            ohs_df = pd.read_excel(list(generated_dir.glob('*TEST_ohs*.xlsx'))[0],
                                   sheet_name='Coefficients', index_col=0)
            row['OHS Fatal ($/incident)'] = f"${ohs_df.loc[country, 'fatal']:,.0f}"
        except:
            row['OHS Fatal'] = 'N/A'

        # Air Pollution - PM2.5
        try:
            air_df = pd.read_excel(list(generated_dir.glob('*TEST_air*.xlsx'))[0],
                                   sheet_name='Coefficients', index_col=0)
            row['Air PM2.5 ($/ton)'] = f"${air_df.loc[country, 'PM2.5']:,.0f}"
        except:
            row['Air PM2.5'] = 'N/A'

        comparison.append(row)

    comp_df = pd.DataFrame(comparison)
    print("\n" + comp_df.to_string(index=False))

    print("\n\nKey Observations:")
    print("-" * 70)
    print("1. Higher GDP → Higher damage costs (income elasticity effect)")
    print("2. DEU (Germany) is the base country for value transfer")
    print("3. All values are in 2020 USD")


# =============================================================================
# Main
# =============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("DATA GENERATOR TEST SUITE")
    print("Testing with mock data (no external API calls)")
    print("=" * 70)

    # Run all tests
    ohs_df = test_ohs_generator()
    air_df = test_air_pollution_generator()
    waste_df = test_waste_generator()
    land_df = test_land_use_generator()

    # Compare results
    compare_results()

    print("\n" + "=" * 70)
    print("ALL TESTS COMPLETE")
    print("Output files saved to: generated/")
    print("=" * 70)
