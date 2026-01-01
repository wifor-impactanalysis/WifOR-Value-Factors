"""Configuration module for WifOR Value Factor generation scripts.

This module centralizes all configuration parameters used across the 8 value
factor generation scripts, ensuring consistency and maintainability.

Author: Dimitrij Euler (assisted by Claude)
Based on: WifOR Institute
License: Apache License 2.0

Typical usage example:
    from config import get_indicator_config

    config = get_indicator_config('air_pollution')
    print(config['description'])
"""

import numpy as np

# =============================================================================
# COMMON PATHS (Identical across all scripts)
# =============================================================================
COMMON_PATHS = {
    "ot_definitions": "input_data/Model_definitions_owntable.h5",
    "deflator_file": "input_data/241001_worldbank_deflator.h5",
    "output_dir": "output",
}

# =============================================================================
# COMMON PARAMETERS (Identical across all scripts)
# =============================================================================
COMMON_PARAMS = {
    "deflator_key": "deflator_nov23",
    "countries_key": "countries",
    "industries_key": "industries",
    "deflator_divisor": 100,
    "inflation_country": "USA",
    "hdf5_coeff_key": "coefficient",
    "hdf5_unit_key": "unit",
    "excel_engine": "openpyxl",
    "excel_mode": "w",
    "excel_sheet_coefficients": "Coefficients",
    "excel_sheet_units": "Units",
    "excel_freeze_coefficients": (1, 2),
    "excel_freeze_units": (1, 1),
}

# =============================================================================
# TIME PARAMETERS (Identical across all scripts)
# =============================================================================


def get_years():
    """Generate year range for all value factor scripts.

    Creates an array of years from 2014 to 2030 (inclusive) with 17 points,
    plus additional future years 2050 and 2100.

    Returns:
        numpy.ndarray: Array of year strings.
    """
    years = np.linspace(2014, 2030, 17).astype(int)
    years = np.append(years, [2050, 2100]).astype(str)
    return years


YEARS = get_years()

# =============================================================================
# INDICATOR-SPECIFIC CONFIGURATIONS
# =============================================================================
INDICATORS = {
    "waste": {
        "script_id": "007",
        "today_str": "2024-10-01",
        "data_year": "2020",
        "coefficient_sign": -1.0,
        "input_file": "input_data/220509_Waste figures merged_update.xlsx",
        "output_suffix": "MonWaste",
        "excel_name": "Waste",
        "unit_base": "USD/kg",
        "unit_conversion_factor": None,
        "description": "Waste Management damage costs",
        "last_update": "2022-05-09",
        "responsibility": "XXX",
    },
    "air_pollution": {
        "script_id": "008",
        "today_str": "2024-10-01",
        "data_year": "2020",
        "coefficient_sign": -1.0,
        "input_file": "input_data/220707_Air pollution_update.xlsx",
        "output_suffix": "MonAirPol",
        "excel_name": "AirPollution",
        "unit_base": "USD/kg",
        "unit_conversion_factor": None,
        "description": "Air Pollution health damage costs",
        "last_update": "2022-07-07",
        "responsibility": "XXX",
    },
    "water_consumption": {
        "script_id": "009",
        "today_str": "2024-10-01",
        "data_year": "2020",
        "coefficient_sign": -1.0,
        "input_file": "input_data/220511_Water consumption_update.xlsx",
        "output_suffix": "MonWaterCon",
        "excel_name": "WaterConsumption",
        "unit_base": "USD/m3",
        "unit_conversion_factor": None,
        "description": "Water depletion damage costs",
        "last_update": "2022-05-11",
        "responsibility": "XXX",
    },
    "land_use": {
        "script_id": "010",
        "today_str": "2024-10-01",
        "data_year": "2020",
        "coefficient_sign": -1.0,
        "input_file": "input_data/230317_Landuse_update_ZK.xlsx",
        "output_suffix": "MonLandUse",
        "excel_name": "LandUse",
        "unit_base": "USD/ha",
        "unit_conversion_factor": None,
        "description": "Land use ecosystem damage costs",
        "last_update": "2023-03-17",
        "responsibility": "XXX",
    },
    "water_pollution": {
        "script_id": "013",
        "today_str": "2024-10-14",
        "data_year": "2020",
        "coefficient_sign": -1.0,
        "input_file": "input_data/230324_WaterPollution_Mon_Coef_Final_DC.xlsx",
        "output_suffix": "MonWaterPol",
        "excel_name": "WaterPollution",
        "unit_base": "USD/kg",
        "unit_conversion_factor": None,
        "description": "Water pollution damage costs",
        "last_update": "2023-03-24",
        "responsibility": "XXX",
    },
    "training": {
        "script_id": "014",
        "today_str": "2024-10-16",
        "data_year": "2020",
        "coefficient_sign": 1.0,
        "input_file": "input_data/220529_training_value_per_hour_bysector.h5",
        "output_suffix": "MonTrain",
        "excel_name": "Training",
        "unit_base": "USD/h",
        "unit_conversion_factor": None,
        "description": "Human capital training benefits",
        "last_update": "2022-05-29",
        "responsibility": "XXX",
    },
    "ohs": {
        "script_id": "015",
        "today_str": "2024-10-16",
        "data_year": "2020",
        "coefficient_sign": -1.0,
        "input_file": "input_data/220616_monetization_value_per_incident_NEW.xlsx",
        "output_suffix": "MonOHS",
        "excel_name": "OHS",
        "unit_base": "USD/case",
        "unit_conversion_factor": None,
        "description": "Occupational health & safety costs",
        "last_update": "2022-06-16",
        "responsibility": "XXX",
    },
    "ghg": {
        "script_id": "020",
        "today_str": "2024-11-18",
        "data_year": "2019",
        "coefficient_sign": -1.0,
        "input_file": "input_data/20241022_scc_nordhaus.h5",
        "output_suffix": "MonGHG",
        "excel_name": "GHG",
        "unit_base": "USD/kg",
        "unit_conversion_factor": 1000,
        "description": "Climate change damage costs (Nordhaus DICE)",
        "last_update": "2024-10-22",
        "responsibility": "XXX",
    },
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================


def get_file_paths(indicator_key):
    """Generate file paths for a given indicator.

    Args:
        indicator_key: String key identifying the indicator (e.g., 'air_pollution').

    Returns:
        Dictionary containing 'hdf5' and 'excel' file paths.

    Raises:
        KeyError: If indicator_key is not found in INDICATORS.
    """
    config = INDICATORS[indicator_key]
    today_str = config["today_str"]

    return {
        "hdf5": f"{today_str}_formatted_{config['output_suffix']}_my.h5",
        "excel": (
            f"{COMMON_PATHS['output_dir']}/"
            f"{today_str}_coefficients_{config['excel_name']}.xlsx"
        ),
    }


def get_indicator_config(indicator_key):
    """Get complete configuration for an indicator.

    Combines indicator-specific settings with common paths, parameters,
    years, and file paths into a single configuration dictionary.

    Args:
        indicator_key: String key identifying the indicator.

    Returns:
        Dictionary containing complete configuration for the indicator.

    Raises:
        ValueError: If indicator_key is not found in INDICATORS.
    """
    if indicator_key not in INDICATORS:
        available = list(INDICATORS.keys())
        raise ValueError(
            f"Unknown indicator: {indicator_key}. Available: {available}"
        )

    config = INDICATORS[indicator_key].copy()
    config["common_paths"] = COMMON_PATHS
    config["common_params"] = COMMON_PARAMS
    config["years"] = YEARS
    config["file_paths"] = get_file_paths(indicator_key)

    return config


def list_indicators():
    """List all available indicators with descriptions.

    Returns:
        List of tuples containing (key, description, script_id) for each indicator.
    """
    return [
        (key, info["description"], info["script_id"])
        for key, info in INDICATORS.items()
    ]
