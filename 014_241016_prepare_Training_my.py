"""Training Value Factor Preparation Script.

This script generates monetized human capital training benefit coefficients for
training hours value (positive coefficient) across 188 countries and economic sectors.

Note: This is the only indicator with POSITIVE coefficients (benefits, not damages).

Author: Dimitrij Euler (assisted by Claude)
Based on: WifOR Institute
License: Apache License 2.0

Indicator responsibility: XXX
Last coefficient update: 2022-05-29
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
INDICATOR_KEY = "training"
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

# Load training coefficient data
coeffs_data = pd.read_hdf(config["input_file"], key="value_per_hour")

# =============================================================================
# PROCESS COEFFICIENT DATA
# =============================================================================
# Prepare coefficient frames
training_coeff = coeffs_data["value_per_hour_GVA_2020USD_PPP"].to_frame().T
training_coeff.rename(
    {"value_per_hour_GVA_2020USD_PPP": "COEFFICIENT TrainingHours, in USD (WifOR)"},
    axis=0,
    inplace=True,
)
training_coeff.index.name = "Variable"

indicators = training_coeff.index.to_list()

# Create coefficient DataFrame (note: positive coefficient for benefits!)
coeff = create_coefficient_dataframe(
    config["years"],
    indicators,
    common_data["ot_countries"],
    common_data["ot_sectors"],
    initial_value=config["coefficient_sign"],
)

# Populate coefficients
coeff = populate_coefficients(coeff, config["years"], indicators, training_coeff)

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
