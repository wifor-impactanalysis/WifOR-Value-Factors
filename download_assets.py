#!/usr/bin/env python3
"""
Asset Download Script for WifOR Value Factors Project

This script downloads project assets from Google Cloud Storage and places them
in the input_data folder. It should be executed after git clone but before
running the main project scripts.

Usage:
    python download_assets.py

Requirements:
    - google-cloud-storage
    - gsutil (Google Cloud SDK)
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import List, Tuple


class AssetDownloader:
    """Downloads project assets from Google Cloud Storage."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.input_data_dir = self.project_root / "input_data"
        self.assets = [
            "gs://wifor-project-data/project-assets/20241022_scc_nordhaus.h5",
            "gs://wifor-project-data/project-assets/220509_Waste figures merged_update.xlsx",
            "gs://wifor-project-data/project-assets/220511_Water consumption_update.xlsx",
            "gs://wifor-project-data/project-assets/220529_training_value_per_hour_bysector.h5",
            "gs://wifor-project-data/project-assets/220616_monetization_value_per_incident_NEW.xlsx",
            "gs://wifor-project-data/project-assets/220707_Air pollution_update.xlsx",
            "gs://wifor-project-data/project-assets/230317_Landuse_update_ZK.xlsx",
            "gs://wifor-project-data/project-assets/230324_WaterPollution_Mon_Coef_Final_DC.xlsx",
            "gs://wifor-project-data/project-assets/241001_worldbank_deflator.h5",
            "gs://wifor-project-data/project-assets/Model_definitions_owntable.h5"
        ]
    
    def check_gsutil_installed(self) -> bool:
        """Check if gsutil is installed and available."""
        try:
            subprocess.run(['gsutil', 'version'], 
                         capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def create_input_data_directory(self) -> None:
        """Create the input_data directory if it doesn't exist."""
        self.input_data_dir.mkdir(exist_ok=True)
        print(f"✓ Created/verified input_data directory: {self.input_data_dir}")
    
    def download_asset(self, gs_path: str) -> Tuple[bool, str]:
        """
        Download a single asset from Google Cloud Storage.
        
        Args:
            gs_path: Google Cloud Storage path (gs://...)
            
        Returns:
            Tuple of (success, message)
        """
        filename = gs_path.split('/')[-1]
        local_path = self.input_data_dir / filename
        
        try:
            print(f"Downloading {filename}...")
            result = subprocess.run([
                'gsutil', 'cp', gs_path, str(local_path)
            ], capture_output=True, text=True, check=True)
            
            if local_path.exists():
                file_size = local_path.stat().st_size
                print(f"✓ Downloaded {filename} ({file_size:,} bytes)")
                return True, f"Successfully downloaded {filename}"
            else:
                return False, f"File not found after download: {filename}"
                
        except subprocess.CalledProcessError as e:
            error_msg = f"Failed to download {filename}: {e.stderr}"
            print(f"✗ {error_msg}")
            return False, error_msg
    
    def download_all_assets(self) -> None:
        """Download all project assets."""
        print(f"Starting download of {len(self.assets)} assets...")
        print("-" * 60)
        
        success_count = 0
        failed_downloads = []
        
        for asset_path in self.assets:
            success, message = self.download_asset(asset_path)
            if success:
                success_count += 1
            else:
                failed_downloads.append((asset_path, message))
        
        print("-" * 60)
        print(f"Download Summary:")
        print(f"✓ Successful: {success_count}/{len(self.assets)}")
        
        if failed_downloads:
            print(f"✗ Failed: {len(failed_downloads)}")
            for asset_path, error in failed_downloads:
                filename = asset_path.split('/')[-1]
                print(f"  - {filename}: {error}")
        else:
            print("🎉 All assets downloaded successfully!")
    
    def run(self) -> int:
        """Main execution method."""
        print("WifOR Value Factors - Asset Downloader")
        print("=" * 50)
        
        # Check prerequisites
        if not self.check_gsutil_installed():
            print("✗ Error: gsutil is not installed or not in PATH")
            print("Please install Google Cloud SDK:")
            print("https://cloud.google.com/sdk/docs/install")
            return 1
        
        print("✓ gsutil is available")
        
        # Create directory structure
        self.create_input_data_directory()
        
        # Download assets
        self.download_all_assets()
        
        return 0


def main():
    """Main entry point."""
    downloader = AssetDownloader()
    exit_code = downloader.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()