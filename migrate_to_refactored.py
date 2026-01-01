"""Migration automation script for value factor refactoring.

This script automates the migration from original to refactored value factor
scripts, including backup, validation, and rollback capabilities.

Typical usage example:
    python migrate_to_refactored.py --indicator air_pollution --dry-run
    python migrate_to_refactored.py --all --validate
"""

import argparse
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from config import INDICATORS


class MigrationManager:
    """Manages migration from original to refactored scripts."""

    def __init__(self, dry_run: bool = False, verbose: bool = False):
        """Initialize migration manager.

        Args:
            dry_run: If True, only simulate migration without making changes.
            verbose: If True, print detailed progress information.
        """
        self.dry_run = dry_run
        self.verbose = verbose
        self.backup_dir = Path("backups") / datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

    def log(self, message: str, level: str = "INFO") -> None:
        """Print log message.

        Args:
            message: Message to print.
            level: Log level (INFO, WARNING, ERROR, SUCCESS).
        """
        prefix = {
            "INFO": "ℹ",
            "WARNING": "⚠",
            "ERROR": "✗",
            "SUCCESS": "✓",
        }.get(level, "•")

        if level == "INFO" and not self.verbose:
            return

        print(f"{prefix} {message}")

    def create_backup(self, file_path: Path) -> Optional[Path]:
        """Create backup of a file.

        Args:
            file_path: Path to file to backup.

        Returns:
            Path to backup file, or None if file doesn't exist.
        """
        if not file_path.exists():
            self.log(f"File not found, skipping backup: {file_path}", "WARNING")
            return None

        if self.dry_run:
            self.log(f"[DRY RUN] Would backup: {file_path}", "INFO")
            return None

        # Create backup directory
        self.backup_dir.mkdir(parents=True, exist_ok=True)

        # Copy file to backup
        backup_path = self.backup_dir / file_path.name
        shutil.copy2(file_path, backup_path)
        self.log(f"Backed up: {file_path} -> {backup_path}", "INFO")

        return backup_path

    def replace_script(self, indicator_key: str) -> bool:
        """Replace original script with refactored version.

        Args:
            indicator_key: Key identifying the indicator.

        Returns:
            True if replacement successful, False otherwise.
        """
        config = INDICATORS[indicator_key]
        script_id = config["script_id"]
        today_str = config["today_str"]

        # Determine indicator-specific suffix
        suffix_map = {
            "waste": "Waste",
            "air_pollution": "AirPollution",
            "water_consumption": "WaterConsumption",
            "land_use": "LandUse",
            "water_pollution": "WaterPol",
            "training": "Training",
            "ohs": "OHS",
            "ghg": "GHG",
        }
        suffix = suffix_map[indicator_key]

        original_script = Path(f"{script_id}_{today_str}_prepare_{suffix}_my.py")
        refactored_script = Path(
            f"{script_id}_{today_str}_prepare_{suffix}_my_refactored.py"
        )

        if not refactored_script.exists():
            self.log(
                f"Refactored script not found: {refactored_script}", "ERROR"
            )
            return False

        # Backup original
        backup_path = self.create_backup(original_script)

        if self.dry_run:
            self.log(
                f"[DRY RUN] Would replace: {original_script} "
                f"with {refactored_script}",
                "INFO",
            )
            return True

        # Replace original with refactored
        try:
            shutil.copy2(refactored_script, original_script)
            self.log(f"Replaced: {original_script}", "SUCCESS")
            return True
        except Exception as e:
            self.log(f"Failed to replace {original_script}: {e}", "ERROR")
            return False

    def run_script(self, script_path: Path) -> bool:
        """Run a Python script.

        Args:
            script_path: Path to script to run.

        Returns:
            True if script executed successfully, False otherwise.
        """
        if not script_path.exists():
            self.log(f"Script not found: {script_path}", "ERROR")
            return False

        if self.dry_run:
            self.log(f"[DRY RUN] Would run: {script_path}", "INFO")
            return True

        self.log(f"Running: {script_path}", "INFO")

        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
            )

            if result.returncode == 0:
                self.log(f"Successfully ran: {script_path}", "SUCCESS")
                if self.verbose:
                    print(result.stdout)
                return True
            else:
                self.log(f"Script failed: {script_path}", "ERROR")
                print(result.stderr)
                return False

        except subprocess.TimeoutExpired:
            self.log(f"Script timed out: {script_path}", "ERROR")
            return False
        except Exception as e:
            self.log(f"Error running {script_path}: {e}", "ERROR")
            return False

    def validate_outputs(self, indicator_key: str) -> bool:
        """Validate refactored script outputs match original.

        Args:
            indicator_key: Key identifying the indicator.

        Returns:
            True if validation passed, False otherwise.
        """
        if self.dry_run:
            self.log(
                f"[DRY RUN] Would validate outputs for: {indicator_key}", "INFO"
            )
            return True

        self.log(f"Validating outputs for: {indicator_key}", "INFO")

        try:
            result = subprocess.run(
                [
                    sys.executable,
                    "test_validation.py",
                    "--indicator",
                    indicator_key,
                ],
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                self.log(f"Validation passed: {indicator_key}", "SUCCESS")
                return True
            else:
                self.log(f"Validation failed: {indicator_key}", "ERROR")
                if self.verbose:
                    print(result.stdout)
                return False

        except Exception as e:
            self.log(f"Error validating {indicator_key}: {e}", "ERROR")
            return False

    def migrate_indicator(
        self, indicator_key: str, validate: bool = True
    ) -> bool:
        """Migrate a single indicator.

        Args:
            indicator_key: Key identifying the indicator.
            validate: If True, validate outputs after migration.

        Returns:
            True if migration successful, False otherwise.
        """
        self.log(f"\n{'=' * 80}", "INFO")
        self.log(f"Migrating: {indicator_key}", "INFO")
        self.log(f"{'=' * 80}", "INFO")

        # Step 1: Run refactored script to generate outputs
        config = INDICATORS[indicator_key]
        suffix_map = {
            "waste": "Waste",
            "air_pollution": "AirPollution",
            "water_consumption": "WaterConsumption",
            "land_use": "LandUse",
            "water_pollution": "WaterPol",
            "training": "Training",
            "ohs": "OHS",
            "ghg": "GHG",
        }
        suffix = suffix_map[indicator_key]
        refactored_script = Path(
            f"{config['script_id']}_{config['today_str']}_"
            f"prepare_{suffix}_my_refactored.py"
        )

        if not self.run_script(refactored_script):
            self.log(f"Failed to run refactored script: {indicator_key}", "ERROR")
            return False

        # Step 2: Validate outputs if requested
        if validate and not self.validate_outputs(indicator_key):
            self.log(f"Validation failed for: {indicator_key}", "ERROR")
            return False

        # Step 3: Replace original script
        if not self.replace_script(indicator_key):
            self.log(f"Failed to replace script: {indicator_key}", "ERROR")
            return False

        self.log(f"Successfully migrated: {indicator_key}", "SUCCESS")
        return True

    def migrate_all(self, validate: bool = True) -> Dict[str, bool]:
        """Migrate all indicators.

        Args:
            validate: If True, validate outputs after each migration.

        Returns:
            Dictionary mapping indicator keys to success status.
        """
        results = {}

        for indicator_key in INDICATORS.keys():
            results[indicator_key] = self.migrate_indicator(
                indicator_key, validate=validate
            )

        return results

    def print_summary(self, results: Dict[str, bool]) -> None:
        """Print migration summary.

        Args:
            results: Dictionary of migration results by indicator.
        """
        total = len(results)
        successful = sum(1 for success in results.values() if success)
        failed = total - successful

        print("\n" + "=" * 80)
        print("MIGRATION SUMMARY")
        print("=" * 80)
        print(f"Total indicators: {total}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")

        if not self.dry_run and successful > 0:
            print(f"\nBackups saved to: {self.backup_dir}")

        print("=" * 80)

        if failed > 0:
            print("\nFailed migrations:")
            for key, success in results.items():
                if not success:
                    print(f"  ✗ {key}")
        else:
            print("\n✓ All migrations completed successfully!")

        print("=" * 80)


def main():
    """Main entry point for migration script."""
    parser = argparse.ArgumentParser(
        description="Migrate to refactored value factor scripts"
    )
    parser.add_argument(
        "--indicator",
        type=str,
        choices=list(INDICATORS.keys()),
        help="Migrate specific indicator",
    )
    parser.add_argument("--all", action="store_true", help="Migrate all indicators")
    parser.add_argument(
        "--validate",
        action="store_true",
        default=True,
        help="Validate outputs after migration (default: True)",
    )
    parser.add_argument(
        "--no-validate",
        dest="validate",
        action="store_false",
        help="Skip validation",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate migration without making changes",
    )
    parser.add_argument(
        "--verbose", action="store_true", help="Print detailed progress"
    )

    args = parser.parse_args()

    if not args.indicator and not args.all:
        parser.print_help()
        sys.exit(1)

    manager = MigrationManager(dry_run=args.dry_run, verbose=args.verbose)

    if args.dry_run:
        print("\n" + "=" * 80)
        print("DRY RUN MODE - No files will be modified")
        print("=" * 80 + "\n")

    if args.indicator:
        success = manager.migrate_indicator(args.indicator, validate=args.validate)
        sys.exit(0 if success else 1)

    if args.all:
        results = manager.migrate_all(validate=args.validate)
        manager.print_summary(results)
        all_successful = all(results.values())
        sys.exit(0 if all_successful else 1)


if __name__ == "__main__":
    main()
