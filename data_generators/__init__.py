"""
Data Generators for WifOR Value Factors

This package contains scripts to generate value factor coefficients
from original data sources, replacing pre-calculated Excel files
for improved transparency and reproducibility.

Modules:
    generator_utils: Common utilities for data fetching and processing
    001_generate_air_pollution: Air pollution damage costs
    002_generate_waste: Waste management damage costs
    003_generate_water_consumption: Water consumption damage costs
    004_generate_land_use: Land use damage costs
    005_generate_water_pollution: Water pollution damage costs
    006_generate_ohs: Occupational Health & Safety damage costs

Usage:
    from data_generators import generator_utils
    from data_generators.generator_utils import DataSourceManager, ValueTransfer
"""

from . import generator_utils

__version__ = "0.1.0"
__author__ = "Transition Valuation Project"
