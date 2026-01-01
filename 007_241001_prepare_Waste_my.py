"""Waste Management Value Factor Preparation Script.

This script generates monetized waste management damage coefficients for 6 waste
types (hazardous/non-hazardous: incinerated, landfill, recovered) across 188
countries and economic sectors.

Author: Dimitrij Euler (assisted by Claude)
Based on: WifOR Institute
License: Apache License 2.0

Indicator responsibility: XXX
Last coefficient update: 2022-05-09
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
INDICATOR_KEY = "waste"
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

# Load waste coefficient data
hazard_inc_data = pd.read_excel(
    config["input_file"],
    sheet_name="Waste_hazardous_incinerated",
    index_col=1,
    header=3,
)
hazard_lfill_data = pd.read_excel(
    config["input_file"], sheet_name="Waste_hazardous_landfill", index_col=1, header=3
)
nonhaz_inc_data = pd.read_excel(
    config["input_file"],
    sheet_name="Waste_nonhazardous_incinerated",
    index_col=1,
    header=3,
)
nonhaz_lfill_data = pd.read_excel(
    config["input_file"],
    sheet_name="Waste_nonhazardous_landfill",
    index_col=1,
    header=3,
)

# =============================================================================
# PROCESS COEFFICIENT DATA
# =============================================================================
# Prepare coefficient frames
hazard_inc_coeff = hazard_inc_data["costs"].to_frame()
hazard_inc_coeff = hazard_inc_coeff.rename(
    {"costs": "COEFFICIENT Waste_hazardous_incinerated, in USD (WifOR)"}, axis=1
)

hazard_lfill_coeff = hazard_lfill_data["costs"].to_frame()
hazard_lfill_coeff = hazard_lfill_coeff.rename(
    {"costs": "COEFFICIENT Waste_hazardous_landfill, in USD (WifOR)"}, axis=1
)

nonhaz_inc_coeff = nonhaz_inc_data["costs"].to_frame()
nonhaz_inc_coeff = nonhaz_inc_coeff.rename(
    {"costs": "COEFFICIENT Waste_nonhazardous_incinerated, in USD (WifOR)"}, axis=1
)

nonhaz_lfill_coeff = nonhaz_lfill_data["costs"].to_frame()
nonhaz_lfill_coeff = nonhaz_lfill_coeff.rename(
    {"costs": "COEFFICIENT Waste_nonhazardous_landfill, in USD (WifOR)"}, axis=1
)

waste_coeff = pd.concat(
    [hazard_inc_coeff, hazard_lfill_coeff, nonhaz_inc_coeff, nonhaz_lfill_coeff],
    axis=1,
)

# Add recovered waste types (coefficient is zero)
waste_coeff["COEFFICIENT Waste_hazardous_recovered, in USD (WifOR)"] = 0
waste_coeff["COEFFICIENT Waste_nonhazardous_recovered, in USD (WifOR)"] = 0

waste_coeff = waste_coeff.T
waste_coeff.columns.name = "GeoRegion"

# Adjust country codes for owntable
waste_coeff = waste_coeff.rename({"SSD": "SDS", "SDN": "SUD"}, axis=1)

indicators = [
    "COEFFICIENT Waste_hazardous_incinerated, in USD (WifOR)",
    "COEFFICIENT Waste_hazardous_landfill, in USD (WifOR)",
    "COEFFICIENT Waste_hazardous_recovered, in USD (WifOR)",
    "COEFFICIENT Waste_nonhazardous_incinerated, in USD (WifOR)",
    "COEFFICIENT Waste_nonhazardous_landfill, in USD (WifOR)",
    "COEFFICIENT Waste_nonhazardous_recovered, in USD (WifOR)",
]

# Create coefficient DataFrame
coeff = create_coefficient_dataframe(
    config["years"],
    indicators,
    common_data["ot_countries"],
    common_data["ot_sectors"],
    initial_value=config["coefficient_sign"],
)

# Populate coefficients
coeff = populate_coefficients(coeff, config["years"], indicators, waste_coeff)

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
