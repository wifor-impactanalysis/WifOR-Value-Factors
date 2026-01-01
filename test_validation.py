"""Validation test suite for refactored value factor scripts.

This module provides comprehensive validation to ensure refactored scripts produce
identical output to the original implementations.

Typical usage example:
    python test_validation.py --indicator air_pollution
    python test_validation.py --all
"""

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from config import INDICATORS


class ValidationResult:
    """Container for validation test results."""

    def __init__(self, indicator: str):
        """Initialize validation result.

        Args:
            indicator: Name of the indicator being tested.
        """
        self.indicator = indicator
        self.coefficients_match = False
        self.units_match = False
        self.max_coeff_diff = float("inf")
        self.errors = []

    def is_valid(self) -> bool:
        """Check if validation passed.

        Returns:
            True if both coefficients and units match, False otherwise.
        """
        return self.coefficients_match and self.units_match and not self.errors

    def __str__(self) -> str:
        """Return string representation of validation result."""
        status = "✓ PASS" if self.is_valid() else "✗ FAIL"
        lines = [
            f"\n{'=' * 80}",
            f"Validation Result: {self.indicator.upper()}",
            f"{'=' * 80}",
            f"Status: {status}",
            f"Coefficients match: {self.coefficients_match}",
            f"Units match: {self.units_match}",
        ]

        if not self.coefficients_match:
            lines.append(f"Max coefficient difference: {self.max_coeff_diff:.2e}")

        if self.errors:
            lines.append("\nErrors:")
            for error in self.errors:
                lines.append(f"  - {error}")

        lines.append("=" * 80)
        return "\n".join(lines)


def load_hdf5_data(file_path: Path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load coefficient and unit data from HDF5 file.

    Args:
        file_path: Path to HDF5 file.

    Returns:
        Tuple of (coefficients DataFrame, units DataFrame).

    Raises:
        FileNotFoundError: If file does not exist.
        KeyError: If required keys not found in HDF5 file.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    try:
        coeff = pd.read_hdf(file_path, key="coefficient")
        units = pd.read_hdf(file_path, key="unit")
        return coeff, units
    except KeyError as e:
        raise KeyError(f"Missing key in {file_path}: {e}")


def validate_dataframes(
    orig_df: pd.DataFrame,
    new_df: pd.DataFrame,
    tolerance: float = 1e-10,
    df_name: str = "DataFrame",
) -> Tuple[bool, float, List[str]]:
    """Validate two DataFrames are equal within tolerance.

    Args:
        orig_df: Original DataFrame.
        new_df: New DataFrame to compare.
        tolerance: Relative tolerance for numerical comparison.
        df_name: Name of DataFrame being compared (for error messages).

    Returns:
        Tuple of (is_equal: bool, max_diff: float, errors: List[str]).
    """
    errors = []

    # Check shapes
    if orig_df.shape != new_df.shape:
        errors.append(
            f"{df_name} shape mismatch: {orig_df.shape} vs {new_df.shape}"
        )
        return False, float("inf"), errors

    # Check index
    if not orig_df.index.equals(new_df.index):
        errors.append(f"{df_name} index mismatch")
        return False, float("inf"), errors

    # Check columns
    if not orig_df.columns.equals(new_df.columns):
        errors.append(f"{df_name} columns mismatch")
        return False, float("inf"), errors

    # Check values
    try:
        if isinstance(orig_df, pd.DataFrame) and orig_df.select_dtypes(
            include=[np.number]
        ).shape[1] == orig_df.shape[1]:
            # Numeric DataFrame
            is_close = np.allclose(
                orig_df.values, new_df.values, rtol=tolerance, equal_nan=True
            )
            max_diff = np.abs(orig_df.values - new_df.values).max()

            if not is_close:
                errors.append(
                    f"{df_name} values differ by more than tolerance {tolerance}"
                )
                return False, max_diff, errors

            return True, max_diff, errors
        else:
            # String DataFrame
            is_equal = orig_df.equals(new_df)
            if not is_equal:
                errors.append(f"{df_name} values mismatch")
                return False, 0.0, errors

            return True, 0.0, errors

    except Exception as e:
        errors.append(f"Error comparing {df_name}: {str(e)}")
        return False, float("inf"), errors


def validate_indicator(
    indicator_key: str, output_dir: Path = Path("output"), tolerance: float = 1e-10
) -> ValidationResult:
    """Validate refactored script output against original for one indicator.

    Args:
        indicator_key: Key identifying the indicator (e.g., 'air_pollution').
        output_dir: Directory containing output files.
        tolerance: Relative tolerance for numerical comparison.

    Returns:
        ValidationResult object with test results.
    """
    result = ValidationResult(indicator_key)

    try:
        config = INDICATORS[indicator_key]
        today_str = config["today_str"]
        output_suffix = config["output_suffix"]

        # Construct file paths
        original_file = Path(f"{today_str}_formatted_{output_suffix}_my.h5")
        refactored_file = Path(
            f"{today_str}_formatted_{output_suffix}_my_refactored.h5"
        )

        # Load data
        try:
            orig_coeff, orig_units = load_hdf5_data(original_file)
        except FileNotFoundError:
            result.errors.append(
                f"Original file not found: {original_file}. "
                "Run original script first."
            )
            return result

        try:
            new_coeff, new_units = load_hdf5_data(refactored_file)
        except FileNotFoundError:
            result.errors.append(
                f"Refactored file not found: {refactored_file}. "
                "Run refactored script first."
            )
            return result

        # Validate coefficients
        (
            result.coefficients_match,
            result.max_coeff_diff,
            coeff_errors,
        ) = validate_dataframes(
            orig_coeff, new_coeff, tolerance, "Coefficients"
        )
        result.errors.extend(coeff_errors)

        # Validate units
        result.units_match, _, units_errors = validate_dataframes(
            orig_units, new_units, tolerance, "Units"
        )
        result.errors.extend(units_errors)

    except Exception as e:
        result.errors.append(f"Unexpected error: {str(e)}")

    return result


def validate_all_indicators(
    tolerance: float = 1e-10,
) -> Dict[str, ValidationResult]:
    """Validate all indicators.

    Args:
        tolerance: Relative tolerance for numerical comparison.

    Returns:
        Dictionary mapping indicator keys to ValidationResult objects.
    """
    results = {}

    for indicator_key in INDICATORS.keys():
        print(f"\nValidating {indicator_key}...")
        results[indicator_key] = validate_indicator(indicator_key, tolerance=tolerance)

    return results


def print_summary(results: Dict[str, ValidationResult]) -> None:
    """Print summary of validation results.

    Args:
        results: Dictionary of validation results by indicator.
    """
    total = len(results)
    passed = sum(1 for r in results.values() if r.is_valid())
    failed = total - passed

    print("\n" + "=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    print(f"Total indicators: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("=" * 80)

    if failed > 0:
        print("\nFailed indicators:")
        for key, result in results.items():
            if not result.is_valid():
                print(f"  ✗ {key}")
                for error in result.errors:
                    print(f"      - {error}")
    else:
        print("\n✓ All indicators validated successfully!")

    print("=" * 80)


def main():
    """Main entry point for validation script."""
    parser = argparse.ArgumentParser(
        description="Validate refactored value factor scripts"
    )
    parser.add_argument(
        "--indicator",
        type=str,
        choices=list(INDICATORS.keys()),
        help="Validate specific indicator",
    )
    parser.add_argument(
        "--all", action="store_true", help="Validate all indicators"
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=1e-10,
        help="Relative tolerance for numerical comparison (default: 1e-10)",
    )

    args = parser.parse_args()

    if not args.indicator and not args.all:
        parser.print_help()
        sys.exit(1)

    if args.indicator:
        result = validate_indicator(args.indicator, tolerance=args.tolerance)
        print(result)
        sys.exit(0 if result.is_valid() else 1)

    if args.all:
        results = validate_all_indicators(tolerance=args.tolerance)
        for result in results.values():
            print(result)
        print_summary(results)
        all_valid = all(r.is_valid() for r in results.values())
        sys.exit(0 if all_valid else 1)


if __name__ == "__main__":
    main()
