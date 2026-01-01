"""Common utility functions for WifOR Value Factor generation scripts.

This module provides reusable functions for loading data, processing coefficients,
applying deflation, and saving results. All value factor scripts use these utilities
to ensure consistency and reduce code duplication.

Author: Dimitrij Euler (assisted by Claude)
Based on: WifOR Institute
License: Apache License 2.0

Typical usage example:
    from value_factor_utils import load_common_data, save_results

    common_data = load_common_data(ot_def_path, deflator_path)
    # ... process data ...
    save_results(coeff_final, units, hdf5_path, excel_path)
"""

import os
from typing import Any, Dict, List, Tuple

import pandas as pd
from license_check import require_license_acceptance


def check_license() -> None:
    """Check license acceptance before proceeding with script execution.

    This function enforces Apache 2.0 license acceptance as required by
    all value factor generation scripts.
    """
    require_license_acceptance()


def load_common_data(
    ot_definitions_path: str,
    deflator_file_path: str,
    deflator_key: str = "deflator_nov23",
) -> Dict[str, Any]:
    """Load common data used by all value factor scripts.

    Args:
        ot_definitions_path: Path to Model_definitions_owntable.h5 file.
        deflator_file_path: Path to World Bank deflator HDF5 file.
        deflator_key: HDF5 key for deflator data. Defaults to 'deflator_nov23'.

    Returns:
        Dictionary containing:
            - ot_countries: Index of country codes
            - ot_sectors: Index of NACE sector codes
            - deflator_frame: DataFrame with GDP deflator data

    Raises:
        FileNotFoundError: If either input file does not exist.
        KeyError: If specified HDF5 keys are not found in files.
    """
    return {
        "ot_countries": pd.read_hdf(ot_definitions_path, key="countries")
        .sort_index()
        .index,
        "ot_sectors": pd.read_hdf(ot_definitions_path, key="industries").index,
        "deflator_frame": pd.read_hdf(deflator_file_path, key=deflator_key),
    }


def create_coefficient_dataframe(
    years: List[str],
    indicators: List[str],
    ot_countries: pd.Index,
    ot_sectors: pd.Index,
    initial_value: float = -1.0,
) -> pd.DataFrame:
    """Create standardized coefficient DataFrame structure.

    Creates a MultiIndex DataFrame with Years × Indicators in the index
    and Countries × Sectors in the columns, initialized with a constant value.

    Args:
        years: List of year strings (e.g., ['2014', '2015', ..., '2100']).
        indicators: List of indicator names (e.g., 'COEFFICIENT AirEmission_NH3').
        ot_countries: Index of country codes (188 countries).
        ot_sectors: Index of NACE sector codes.
        initial_value: Initial coefficient value. Use -1.0 for environmental
            damage/costs (negative impact) or 1.0 for benefits (positive impact).

    Returns:
        DataFrame with shape (len(years) * len(indicators), len(countries) * len(sectors)),
        filled with initial_value.
    """
    return pd.DataFrame(
        initial_value,
        index=pd.MultiIndex.from_product(
            [years, indicators], names=["Year", "Variable"]
        ),
        columns=pd.MultiIndex.from_product(
            [ot_countries, ot_sectors], names=["GeoRegion", "NACE"]
        ),
        dtype=float,
    )


def create_units_dataframe(
    indicators: List[str], years: List[str], data_year: str, unit_base: str
) -> pd.DataFrame:
    """Create initial units DataFrame with base year units.

    Args:
        indicators: List of indicator names.
        years: List of year strings.
        data_year: Base year for the coefficient data (e.g., '2020').
        unit_base: Base unit string (e.g., 'USD/kg', 'USD/m3', 'USD/ha').

    Returns:
        DataFrame with indicators as index and years as columns, where each
        cell contains the unit string formatted as '{data_year}{unit_base}'.
    """
    units = pd.DataFrame(index=indicators, columns=years)
    units.columns.name = "Year"

    for year in years:
        for indicator in indicators:
            units.loc[indicator, year] = data_year + unit_base

    return units


def calculate_inflation_factors(
    deflator_frame: pd.DataFrame,
    ot_countries: pd.Index,
    years: List[str],
    data_year: str,
    deflator_divisor: int = 100,
) -> Tuple[pd.DataFrame, pd.Index, str, List[str]]:
    """Calculate inflation factors for multi-year deflation.

    This function creates inflation adjustment factors by:
    1. Extracting deflator data for available years
    2. Using the last available deflator for future forecast years
    3. Normalizing all factors relative to the data_year

    Args:
        deflator_frame: DataFrame containing GDP deflator data by country and year.
        ot_countries: Index of country codes.
        years: List of all years in the time series (including forecast years).
        data_year: Base year for normalization (typically '2020' or '2019').
        deflator_divisor: Divisor to apply to deflator values (typically 100
            to convert from percentage). Defaults to 100.

    Returns:
        Tuple containing:
            - inflation_factors: DataFrame of normalized inflation factors
            - deflator_years: Index of years with actual deflator data
            - last_deflator_year: String of the last year with deflator data
            - forecast_years: List of years that use forecasted values
    """
    # Create deflator frame (divide by 100 to convert from percentage)
    deflator = (
        deflator_frame.loc[ot_countries, deflator_frame.columns.isin(years)]
        / deflator_divisor
    )

    deflator_years = deflator.columns
    last_deflator_year = deflator_years[-1]
    forecast_years = list(set(years).difference(deflator_years))

    # Create inflation factor frame with forecast = last data year
    inflation_factors = pd.DataFrame(index=ot_countries, columns=years)

    # Populate with actual deflator data
    for c in ot_countries:
        for y in deflator_years:
            inflation_factors.loc[c, y] = deflator.loc[c, y]

    # Use last deflator year for forecast years
    for y in forecast_years:
        inflation_factors[y] = inflation_factors[last_deflator_year]

    # Normalize factors relative to dataYear
    inflation_factors = inflation_factors.div(inflation_factors[data_year], axis=0)

    inflation_factors.index.name = "GeoRegion"
    inflation_factors.columns.name = "Year"

    return inflation_factors, deflator_years, last_deflator_year, forecast_years


def apply_deflation(
    coeff: pd.DataFrame,
    years: List[str],
    indicators: List[str],
    inflation_factors: pd.DataFrame,
    deflation_country: str = "USA",
) -> pd.DataFrame:
    """Apply deflation to coefficients using specified country's inflation rate.

    All coefficients are deflated using a single country's inflation rate
    (typically USA) to maintain consistency in monetary values across countries.

    Args:
        coeff: Coefficient DataFrame to deflate (not modified in place).
        years: List of year strings.
        indicators: List of indicator names.
        inflation_factors: DataFrame of inflation adjustment factors.
        deflation_country: Country code whose inflation rate to use.
            Defaults to 'USA'.

    Returns:
        New DataFrame with deflated coefficients. Original coeff is not modified.
    """
    coeff_final = coeff.copy()

    for year in years:
        for indicator in indicators:
            coeff_final.loc[(year, indicator), :] = coeff.loc[
                (year, indicator), :
            ].mul(inflation_factors.loc[deflation_country, year])

    return coeff_final


def update_units_with_years(
    units: pd.DataFrame,
    deflator_years: pd.Index,
    forecast_years: List[str],
    last_deflator_year: str,
    unit_base: str,
) -> None:
    """Update units DataFrame with year-specific prefixes.

    Modifies the units DataFrame in place to replace base year units with
    year-specific units (e.g., '2020USD/kg' becomes '2014USD/kg' for year 2014).

    For forecast years beyond available deflator data, uses the last deflator
    year in the unit string.

    Args:
        units: Units DataFrame to update (modified in place).
        deflator_years: Index of years with actual deflator data.
        forecast_years: List of years that are forecasted.
        last_deflator_year: String of the last year with deflator data.
        unit_base: Base unit suffix (e.g., 'USD/kg', 'USD/m3').
    """
    # Update units for years with actual deflator data
    for y in deflator_years:
        units[y] = y + unit_base

    # Update units for forecast years (use last deflator year)
    for y in forecast_years:
        units[y] = last_deflator_year + unit_base


def save_results(
    coeff_final: pd.DataFrame,
    units: pd.DataFrame,
    hdf5_path: str,
    excel_path: str,
    hdf5_coeff_key: str = "coefficient",
    hdf5_unit_key: str = "unit",
    excel_engine: str = "openpyxl",
    freeze_coeff: Tuple[int, int] = (1, 2),
    freeze_units: Tuple[int, int] = (1, 1),
) -> None:
    """Save results to HDF5 and Excel formats.

    Creates the output directory if it doesn't exist, then saves the
    coefficients and units to both HDF5 (for efficient data storage)
    and Excel (for human readability) formats.

    Args:
        coeff_final: Final coefficient DataFrame to save.
        units: Units information DataFrame to save.
        hdf5_path: Path for HDF5 output file.
        excel_path: Path for Excel output file.
        hdf5_coeff_key: HDF5 key for storing coefficients. Defaults to 'coefficient'.
        hdf5_unit_key: HDF5 key for storing units. Defaults to 'unit'.
        excel_engine: Excel engine to use. Defaults to 'openpyxl'.
        freeze_coeff: Freeze panes position for coefficients sheet (row, col).
            Defaults to (1, 2).
        freeze_units: Freeze panes position for units sheet (row, col).
            Defaults to (1, 1).

    Raises:
        OSError: If unable to create output directory or write files.
    """
    # Ensure output directory exists
    output_dir = os.path.dirname(excel_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    # Save to HDF5
    coeff_final.to_hdf(hdf5_path, key=hdf5_coeff_key)
    units.to_hdf(hdf5_path, key=hdf5_unit_key)

    # Save to Excel
    with pd.ExcelWriter(excel_path, engine=excel_engine, mode="w") as writer:
        coeff_final.to_excel(
            writer,
            sheet_name="Coefficients",
            merge_cells=False,
            freeze_panes=freeze_coeff,
        )
        units.to_excel(
            writer, sheet_name="Units", merge_cells=False, freeze_panes=freeze_units
        )

    print(f"✓ Results saved to:")
    print(f"  HDF5: {hdf5_path}")
    print(f"  Excel: {excel_path}")


def populate_coefficients(
    coeff: pd.DataFrame,
    years: List[str],
    indicators: List[str],
    source_coeffs: pd.DataFrame,
) -> pd.DataFrame:
    """Populate coefficient DataFrame by multiplying with source coefficients.

    Takes a DataFrame initialized with constant values and multiplies each
    year-indicator combination with the corresponding country-specific
    coefficient from source_coeffs.

    Args:
        coeff: Coefficient DataFrame to populate (modified in place).
        years: List of year strings.
        indicators: List of indicator names.
        source_coeffs: Source coefficient data with indicators as index
            and countries as columns.

    Returns:
        The modified coefficient DataFrame (same object as input).
    """
    for year in years:
        for indicator in indicators:
            coeff.loc[(year, indicator), :] = coeff.loc[(year, indicator), :].mul(
                source_coeffs.loc[indicator]
            )

    return coeff


def print_header(description: str, width: int = 80) -> None:
    """Print a formatted header for script output.

    Args:
        description: Description text to display in header.
        width: Total width of the header line. Defaults to 80.
    """
    print("=" * width)
    print(f"Processing: {description}")
    print("=" * width)


def print_summary(
    description: str,
    indicator_count: int,
    country_count: int,
    sector_count: int,
    year_count: int,
    width: int = 80,
) -> None:
    """Print a formatted summary of processing results.

    Args:
        description: Description of what was processed.
        indicator_count: Number of indicators processed.
        country_count: Number of countries processed.
        sector_count: Number of sectors processed.
        year_count: Number of years processed.
        width: Total width of separator line. Defaults to 80.
    """
    print("=" * width)
    print(f"✓ {description} processing complete!")
    print(f"  Indicators: {indicator_count}")
    print(f"  Countries: {country_count}")
    print(f"  Sectors: {sector_count}")
    print(f"  Years: {year_count}")
