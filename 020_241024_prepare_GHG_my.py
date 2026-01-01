"""GHG (Greenhouse Gas) Value Factor Preparation Script.

This script generates monetized climate change damage coefficients for CO2e
with multiple Nordhaus DICE scenarios across 188 countries and economic sectors.

Note: Uses data year 2019 (different from other indicators) and includes
conversion from $/ton CO2e to $/kg.

Author: Dimitrij Euler (assisted by Claude)
Based on: WifOR Institute
License: Apache License 2.0

Indicator responsibility: XXX
Last coefficient update: 2024-10-22
"""

import pandas as pd

from config import get_indicator_config
from value_factor_utils import (
    apply_deflation,
    calculate_inflation_factors,
    check_license,
    create_coefficient_dataframe,
    create_units_dataframe,
    load_common_data,
    populate_coefficients,
    print_header,
    print_summary,
    save_results,
    update_units_with_years,
)

# Check license acceptance
check_license()

# =============================================================================
# CONFIGURATION
# =============================================================================
INDICATOR_KEY = "ghg"
config = get_indicator_config(INDICATOR_KEY)

# =============================================================================
# LOAD DATA
# =============================================================================
print_header(config["description"])

# Load common data
common_data = load_common_data(
    config["common_paths"]["ot_definitions"],
    config["common_paths"]["deflator_file"],
    config["common_params"]["deflator_key"],
)

# Load GHG coefficient data
coeffs_data = pd.read_hdf(config["input_file"], key="df")

# =============================================================================
# PROCESS COEFFICIENT DATA
# =============================================================================
# Prepare coefficient frames
ghg_coeff = coeffs_data.set_index(["year", "scenario"])
ghg_coeff = ghg_coeff.unstack("year")
ghg_coeff = ghg_coeff.droplevel(0, axis=1)

ghg_coeff.index.name = "Variable"
ghg_coeff.columns.name = "Year"
ghg_coeff.index = ["COEFFICIENT GHG_" + s + ", in USD (WifOR)" for s in ghg_coeff.index]
ghg_coeff.columns = ghg_coeff.columns.map(str)

# Convert from $/t CO2e to $/kg
if config["unit_conversion_factor"] is not None:
    ghg_coeff = ghg_coeff / config["unit_conversion_factor"]

indicators = ghg_coeff.index.to_list()

# Create coefficient DataFrame
coeff = create_coefficient_dataframe(
    config["years"],
    indicators,
    common_data["ot_countries"],
    common_data["ot_sectors"],
    initial_value=config["coefficient_sign"],
)

# Populate coefficients (GHG has year-specific values, not country-specific)
# For each year and indicator, multiply by the year-specific GHG coefficient
for year in config["years"]:
    for indicator in indicators:
        coeff.loc[(year, indicator), :] = coeff.loc[(year, indicator), :].mul(
            ghg_coeff.loc[indicator, year]
        )

# Create unit information
units = create_units_dataframe(
    indicators, config["years"], config["data_year"], config["unit_base"]
)

# =============================================================================
# APPLY MULTI-YEAR DEFLATION
# =============================================================================
print(f"Applying deflation (base year: {config['data_year']})...")

inflation_factors, deflator_years, last_deflator_year, forecast_years = (
    calculate_inflation_factors(
        common_data["deflator_frame"],
        common_data["ot_countries"],
        config["years"],
        config["data_year"],
        config["common_params"]["deflator_divisor"],
    )
)

# Apply deflation with USA rate
coeff_final = apply_deflation(
    coeff,
    config["years"],
    indicators,
    inflation_factors,
    config["common_params"]["inflation_country"],
)

# Update units with year-specific prefixes
update_units_with_years(
    units, deflator_years, forecast_years, last_deflator_year, config["unit_base"]
)

# =============================================================================
# SAVE RESULTS
# =============================================================================
print("Saving results...")
save_results(
    coeff_final,
    units,
    config["file_paths"]["hdf5"],
    config["file_paths"]["excel"],
    config["common_params"]["hdf5_coeff_key"],
    config["common_params"]["hdf5_unit_key"],
    config["common_params"]["excel_engine"],
    config["common_params"]["excel_freeze_coefficients"],
    config["common_params"]["excel_freeze_units"],
)

print_summary(
    config["description"],
    len(indicators),
    len(common_data["ot_countries"]),
    len(common_data["ot_sectors"]),
    len(config["years"]),
)
