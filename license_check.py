"""
License acceptance check for WifOR Value Factors.

This module checks if the user has accepted the Apache 2.0 license terms.
On first execution, it prompts the user to accept the license.
The acceptance is stored in a .license_accepted file in the project root.
"""

import os
import sys
from pathlib import Path

# File to store license acceptance status
LICENSE_ACCEPTED_FILE = Path(__file__).parent / ".license_accepted"

LICENSE_SUMMARY = """
================================================================================
                    WifOR Value Factors - License Agreement
================================================================================

This software is licensed under the Apache License, Version 2.0.

Key Terms:
----------
- You may use, reproduce, modify, and distribute this software
- You must include the original copyright notice and license
- You must state any significant changes made to the software
- The software is provided "AS IS" without warranties
- Contributors are not liable for damages arising from use

Copyright 2025 WifOR Institute
Responsible Contributor: Dr Dimitrij Euler (dimitrij.euler@greenings.org)

Full license text is available in the LICENSE file.
For more information: http://www.apache.org/licenses/LICENSE-2.0

================================================================================
"""


def check_license_acceptance() -> bool:
    """
    Check if the license has been accepted.

    Returns:
        bool: True if license was previously accepted, False otherwise.
    """
    if LICENSE_ACCEPTED_FILE.exists():
        try:
            with open(LICENSE_ACCEPTED_FILE, 'r') as f:
                content = f.read().strip().upper()
                return content == 'Y'
        except Exception:
            return False
    return False


def save_license_acceptance(accepted: bool) -> None:
    """
    Save the license acceptance status to file.

    Args:
        accepted: True if user accepted the license, False otherwise.
    """
    with open(LICENSE_ACCEPTED_FILE, 'w') as f:
        f.write('Y' if accepted else 'N')


def prompt_license_acceptance() -> bool:
    """
    Display license summary and prompt user for acceptance.

    Returns:
        bool: True if user accepts, False otherwise.
    """
    print(LICENSE_SUMMARY)

    while True:
        try:
            response = input("Do you accept the Apache 2.0 License terms? (Y/N): ").strip().upper()
            if response in ('Y', 'YES'):
                save_license_acceptance(True)
                print("\nLicense accepted. You can now use the WifOR Value Factors scripts.")
                print("\nShould you encounter any issues regarding the value factors, please report")
                print("them via our GitHub Issues page:")
                print("https://github.com/wifor-impactanalysis/WifOR-Value-Factors/issues")
                print("or contact us directly via email at dimitrij.euler@greenings.org.\n")
                return True
            elif response in ('N', 'NO'):
                print("\nLicense not accepted. You cannot use this software without accepting the license.")
                print("Exiting...\n")
                return False
            else:
                print("Please enter 'Y' for Yes or 'N' for No.")
        except (KeyboardInterrupt, EOFError):
            print("\n\nLicense acceptance cancelled. Exiting...")
            return False


def require_license_acceptance() -> None:
    """
    Ensure the user has accepted the license before proceeding.

    This function should be called at the start of each value factor script.
    If the license has not been accepted, it will prompt the user.
    If the user declines, the script will exit.
    """
    if not check_license_acceptance():
        if not prompt_license_acceptance():
            sys.exit(1)


if __name__ == "__main__":
    # Allow running this script directly to accept the license
    if check_license_acceptance():
        print("License has already been accepted.")
    else:
        prompt_license_acceptance()
