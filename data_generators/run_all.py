"""
Run All Data Generators

This script executes all data generators in sequence to produce
the complete set of value factor coefficients.

Organization: Transition Valuation Project under Greenings custodianship
Version: 1.0
Last Updated: 2026-02-02
"""

import sys
import time
from pathlib import Path
from datetime import datetime

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent))

from generator_utils import logger


def run_generator(module_name: str, function_name: str) -> bool:
    """
    Run a single generator module.

    Args:
        module_name: Name of the module to import
        function_name: Name of the main function to call

    Returns:
        True if successful, False otherwise
    """
    print(f"\n{'='*70}")
    print(f"Running: {module_name}")
    print(f"{'='*70}")

    start_time = time.time()

    try:
        module = __import__(module_name)
        func = getattr(module, function_name)
        df, metadata = func()

        elapsed = time.time() - start_time
        n_countries = metadata.get('n_countries', 'N/A')
        print(f"\n[SUCCESS] {module_name} completed in {elapsed:.1f}s")
        print(f"          Generated data for {n_countries} countries")
        return True

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"Error in {module_name}: {e}")
        print(f"\n[FAILED] {module_name} failed after {elapsed:.1f}s")
        print(f"         Error: {e}")
        return False


def main():
    """Run all generators in sequence."""

    print("=" * 70)
    print("TVP DATA GENERATOR - RUN ALL")
    print(f"Started: {datetime.now().isoformat()}")
    print("=" * 70)

    # Define generators to run
    generators = [
        ('001_generate_air_pollution', 'generate_air_pollution_costs'),
        ('002_generate_waste', 'generate_waste_costs'),
        ('003_generate_water_consumption', 'generate_water_consumption_costs'),
        ('004_generate_land_use', 'generate_land_use_costs'),
        ('005_generate_water_pollution', 'generate_water_pollution_costs'),
        ('006_generate_ohs', 'generate_ohs_damage_costs'),
    ]

    results = {}
    total_start = time.time()

    for module_name, function_name in generators:
        success = run_generator(module_name, function_name)
        results[module_name] = 'SUCCESS' if success else 'FAILED'

        # Small delay between API calls
        time.sleep(1)

    total_elapsed = time.time() - total_start

    # Summary
    print("\n" + "=" * 70)
    print("EXECUTION SUMMARY")
    print("=" * 70)
    print(f"\nCompleted: {datetime.now().isoformat()}")
    print(f"Total time: {total_elapsed:.1f}s ({total_elapsed/60:.1f} minutes)")
    print("\nResults:")
    print("-" * 40)

    for module, status in results.items():
        status_icon = "✓" if status == 'SUCCESS' else "✗"
        print(f"  {status_icon} {module}: {status}")

    success_count = sum(1 for s in results.values() if s == 'SUCCESS')
    fail_count = len(results) - success_count

    print("-" * 40)
    print(f"  Total: {success_count} succeeded, {fail_count} failed")

    if fail_count > 0:
        print("\nNote: Some generators failed. Check logs for details.")
        print("      Failed generators may require API access or dependencies.")

    print("\n" + "=" * 70)
    print("Output files saved to: data_generators/generated/")
    print("=" * 70)

    return fail_count == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
