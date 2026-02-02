"""
Generate Waste Management Damage Costs

Replaces: 220509_Waste figures merged_update.xlsx

This script generates damage cost coefficients for waste management
by treatment method and waste category.

Sources:
    - IPCC: Methane emission factors for landfills
    - UBA: Incineration emission costs
    - EXIOBASE: Environmental accounts
    - PwC: Disamenity costs research

Waste Categories:
    - Hazardous waste
    - Non-hazardous waste

Treatment Methods:
    - Incineration
    - Landfill
    - Recovery (recycling)

Damage Components:
    - GHG emissions (landfill methane, incineration CO2)
    - Air pollution (incineration emissions)
    - Disamenity (landfill nuisance)
    - Leachate contamination (landfill)

Methodology:
    - Landfill: Methane emissions × SCC + disamenity + leachate risk
    - Incineration: Air pollution damage costs (UBA methodology)
    - Recovery: Assumed zero or negative (avoided impact)

Reference: INPUT_FILES_METHODOLOGY.md Section 2.2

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

# Waste categories
WASTE_CATEGORIES = ['hazardous', 'non_hazardous']

# Treatment methods
TREATMENT_METHODS = ['incineration', 'landfill', 'recovery']

# Social Cost of Carbon (USD per ton CO2e, 2020)
# Source: DICE 2023 model, central estimate
SCC_USD_2020 = 185

# Methane GWP (100-year, IPCC AR6)
METHANE_GWP_100 = 28

# IPCC Default Emission Factors for Landfills
# Methane generation (kg CH4 per ton waste)
# Source: IPCC 2006 Guidelines, Volume 5
IPCC_LANDFILL_METHANE = {
    'hazardous': {
        'methane_kg_per_ton': 50,  # Lower due to stabilization requirements
        'methane_recovery_rate': 0.10,  # Typically low recovery
        'description': 'Hazardous waste - specialized landfills'
    },
    'non_hazardous': {
        'methane_kg_per_ton': 100,  # Mixed municipal waste default
        'methane_recovery_rate': 0.20,  # Typical landfill gas recovery
        'description': 'Non-hazardous municipal solid waste'
    }
}

# UBA Incineration Emission Factors
# Emissions per ton of waste incinerated (kg pollutant per ton waste)
# Source: UBA, typical waste incineration plant with controls
INCINERATION_EMISSIONS = {
    'hazardous': {
        'CO2': 1200,      # kg CO2 per ton (includes fossil carbon)
        'PM2.5': 0.05,    # kg PM2.5 per ton
        'NOx': 1.5,       # kg NOx per ton
        'SOx': 0.5,       # kg SOx per ton
        'description': 'High-temperature hazardous waste incineration'
    },
    'non_hazardous': {
        'CO2': 900,       # kg CO2 per ton
        'PM2.5': 0.03,    # kg PM2.5 per ton
        'NOx': 1.2,       # kg NOx per ton
        'SOx': 0.3,       # kg SOx per ton
        'description': 'Municipal waste incineration with energy recovery'
    }
}

# Air pollution damage costs (USD per ton, from 001_generate_air_pollution)
# These should ideally be loaded from generated file
AIR_POLLUTION_COSTS_USD = {
    'PM2.5': 64752,   # Health impacts
    'NOx': 21432,     # Health + environment
    'SOx': 19152,     # Health + environment
    'CO2': SCC_USD_2020  # Climate damage
}

# Disamenity costs (USD per ton waste, proximity to landfill)
# Source: PwC research, hedonic pricing studies
DISAMENITY_COST_USD = {
    'hazardous': 50,      # Higher due to perceived risk
    'non_hazardous': 20   # Standard municipal landfill
}

# Leachate contamination risk (USD per ton, expected damage)
# Based on remediation cost × probability
LEACHATE_RISK_USD = {
    'hazardous': 100,     # Higher contamination risk
    'non_hazardous': 15   # Lower risk with proper lining
}

# Base country for value transfer
BASE_COUNTRY = 'DEU'
BASE_YEAR = 2020


# =============================================================================
# Calculation Functions
# =============================================================================

def calculate_landfill_ghg_cost(
    waste_category: str,
    scc: float = SCC_USD_2020
) -> float:
    """
    Calculate GHG damage cost for landfilled waste.

    Args:
        waste_category: 'hazardous' or 'non_hazardous'
        scc: Social Cost of Carbon (USD per ton CO2e)

    Returns:
        Damage cost in USD per ton of waste
    """
    params = IPCC_LANDFILL_METHANE[waste_category]

    # Net methane emissions after recovery
    gross_methane = params['methane_kg_per_ton']
    recovery_rate = params['methane_recovery_rate']
    net_methane = gross_methane * (1 - recovery_rate)

    # Convert to CO2e
    co2e_kg = net_methane * METHANE_GWP_100
    co2e_tons = co2e_kg / 1000

    # Apply SCC
    return co2e_tons * scc


def calculate_landfill_total_cost(
    waste_category: str,
    scc: float = SCC_USD_2020
) -> Dict[str, float]:
    """
    Calculate total damage cost for landfilled waste.

    Args:
        waste_category: 'hazardous' or 'non_hazardous'
        scc: Social Cost of Carbon

    Returns:
        Dictionary with cost components
    """
    ghg_cost = calculate_landfill_ghg_cost(waste_category, scc)
    disamenity = DISAMENITY_COST_USD[waste_category]
    leachate = LEACHATE_RISK_USD[waste_category]

    return {
        'ghg': ghg_cost,
        'disamenity': disamenity,
        'leachate': leachate,
        'total': ghg_cost + disamenity + leachate
    }


def calculate_incineration_cost(
    waste_category: str,
    air_costs: Dict[str, float] = AIR_POLLUTION_COSTS_USD
) -> Dict[str, float]:
    """
    Calculate damage cost for incinerated waste.

    Args:
        waste_category: 'hazardous' or 'non_hazardous'
        air_costs: Air pollution damage costs by pollutant

    Returns:
        Dictionary with cost components
    """
    emissions = INCINERATION_EMISSIONS[waste_category]

    # Calculate damage from each pollutant
    costs = {}
    total = 0

    for pollutant, emission_kg in emissions.items():
        if pollutant == 'description':
            continue

        emission_tons = emission_kg / 1000
        unit_cost = air_costs.get(pollutant, 0)
        cost = emission_tons * unit_cost

        costs[pollutant.lower()] = cost
        total += cost

    costs['total'] = total
    return costs


def calculate_recovery_cost(waste_category: str) -> Dict[str, float]:
    """
    Calculate damage cost for recovered/recycled waste.

    Recovery is assumed to have zero or negative damage (avoided impacts).
    Currently set to zero as a conservative assumption.

    Args:
        waste_category: 'hazardous' or 'non_hazardous'

    Returns:
        Dictionary with cost components (all zero)
    """
    return {
        'avoided_virgin': 0,  # Could be negative (benefit)
        'processing': 0,       # Small processing cost
        'total': 0
    }


# =============================================================================
# Main Generation Function
# =============================================================================

def generate_waste_damage_costs(
    output_dir: Optional[Path] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Generate waste management damage cost coefficients.

    Args:
        output_dir: Directory for output files

    Returns:
        Tuple of (DataFrame with coefficients, metadata dict)
    """
    print("=" * 70)
    print("Generating Waste Management Damage Costs")
    print("=" * 70)

    # Initialize
    dm = DataSourceManager()
    config = load_config()

    # Load country list
    print("\n1. Loading country list...")
    countries_df = load_tvp_country_list()

    if countries_df.empty:
        logger.warning("Using fallback country list")
        country_codes = ['DEU', 'USA', 'CHN', 'IND', 'GBR', 'FRA', 'JPN', 'BRA']
    else:
        country_codes = countries_df['ISO3'].tolist()

    print(f"   Countries: {len(country_codes)}")

    # Calculate base costs (Germany)
    print("\n2. Calculating base damage costs...")

    base_costs = {}
    for category in WASTE_CATEGORIES:
        base_costs[category] = {}

        # Landfill
        landfill = calculate_landfill_total_cost(category)
        base_costs[category]['landfill'] = landfill
        print(f"   {category} - Landfill: ${landfill['total']:.2f}/ton")

        # Incineration
        incineration = calculate_incineration_cost(category)
        base_costs[category]['incineration'] = incineration
        print(f"   {category} - Incineration: ${incineration['total']:.2f}/ton")

        # Recovery
        recovery = calculate_recovery_cost(category)
        base_costs[category]['recovery'] = recovery
        print(f"   {category} - Recovery: ${recovery['total']:.2f}/ton")

    # Fetch GDP data for value transfer
    print("\n3. Fetching GDP data for value transfer...")
    gdp_data = dm.fetch_gdp_per_capita_ppp(country_codes, year=BASE_YEAR)
    print(f"   Retrieved data for {len(gdp_data)} countries")

    base_gdp = gdp_data.get(BASE_COUNTRY, gdp_data.mean())

    # Generate country-specific costs
    print("\n4. Calculating country-specific costs...")

    results = []
    vt = ValueTransfer()

    for country in country_codes:
        country_gdp = gdp_data.get(country, gdp_data.mean())

        # Calculate adjustment factor
        if base_gdp > 0 and country_gdp > 0:
            adjustment = (country_gdp / base_gdp) ** 1.0  # Unit elasticity
        else:
            adjustment = 1.0

        for category in WASTE_CATEGORIES:
            for treatment in TREATMENT_METHODS:
                base_total = base_costs[category][treatment]['total']
                adjusted_cost = base_total * adjustment

                results.append({
                    'country': country,
                    'waste_category': category,
                    'treatment_method': treatment,
                    'damage_cost_usd_per_ton': round(adjusted_cost, 2),
                    'gdp_adjustment_factor': round(adjustment, 4)
                })

    # Create DataFrame
    df = pd.DataFrame(results)

    print(f"   Generated {len(df)} records")
    print(f"   ({len(country_codes)} countries × {len(WASTE_CATEGORIES)} categories × {len(TREATMENT_METHODS)} treatments)")

    # Create pivot table
    print("\n5. Creating output formats...")

    df_pivot = df.pivot_table(
        index=['country', 'waste_category'],
        columns='treatment_method',
        values='damage_cost_usd_per_ton',
        aggfunc='first'
    )
    df_pivot = df_pivot[TREATMENT_METHODS]

    # Prepare metadata
    metadata = {
        'indicator': 'Waste Management',
        'generated_date': datetime.now().isoformat(),
        'source_methodology': 'IPCC + UBA + PwC methodology',
        'scc_used': SCC_USD_2020,
        'methane_gwp': METHANE_GWP_100,
        'base_country': BASE_COUNTRY,
        'base_year': BASE_YEAR,
        'currency': 'USD',
        'unit': 'USD per metric ton of waste',
        'n_countries': df['country'].nunique(),
        'waste_categories': WASTE_CATEGORIES,
        'treatment_methods': TREATMENT_METHODS,
        'script_version': '1.0',
        'script_name': '002_generate_waste.py'
    }

    # Validate
    print("\n6. Validating output...")
    validation = validate_output(df, expected_countries=len(country_codes))

    # Save outputs
    print("\n7. Saving output files...")

    save_generated_data(
        df=df_pivot.reset_index(),
        output_name='waste_damage_costs',
        output_dir=output_dir,
        metadata=metadata
    )

    save_generated_data(
        df=df,
        output_name='waste_damage_costs_detailed',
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
    df, metadata = generate_waste_damage_costs()

    print("\nSample Results (first 10 rows):")
    print("-" * 70)
    print(df.head(10).to_string())

    print("\nBase cost breakdown:")
    print("-" * 70)
    for category in WASTE_CATEGORIES:
        print(f"\n{category.upper()}:")
        landfill = calculate_landfill_total_cost(category)
        print(f"  Landfill: GHG=${landfill['ghg']:.2f}, Disamenity=${landfill['disamenity']:.2f}, "
              f"Leachate=${landfill['leachate']:.2f}, Total=${landfill['total']:.2f}")
        incin = calculate_incineration_cost(category)
        print(f"  Incineration: Total=${incin['total']:.2f}")
