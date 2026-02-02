"""
Generator Utilities for WifOR Value Factors

Common utilities for data generation scripts that replace Excel input files.
Handles API connections, caching, value transfer calculations, and output formatting.

Organization: Transition Valuation Project under Greenings custodianship
Version: 1.0
Last Updated: 2026-02-02
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Union
import hashlib

import pandas as pd
import numpy as np
import requests
import yaml

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# =============================================================================
# Fallback Data (used when APIs are unavailable)
# =============================================================================

# GDP per capita (PPP, current international $, 2020)
# Source: World Bank, supplemented with IMF estimates
FALLBACK_GDP_PER_CAPITA = {
    'ABW': 36390, 'AFG': 2065, 'AGO': 6530, 'ALB': 14500, 'AND': 42030,
    'ARE': 67100, 'ARG': 22940, 'ARM': 13650, 'AUS': 52830, 'AUT': 57890,
    'AZE': 14460, 'BDI': 771, 'BEL': 54790, 'BEN': 3660, 'BFA': 2220,
    'BGD': 5730, 'BGR': 24590, 'BHR': 48360, 'BHS': 31460, 'BIH': 15790,
    'BLR': 19940, 'BLZ': 6610, 'BOL': 8750, 'BRA': 15020, 'BRB': 16600,
    'BRN': 64700, 'BTN': 12710, 'BWA': 17020, 'CAF': 962, 'CAN': 49030,
    'CHE': 72280, 'CHL': 25980, 'CHN': 17210, 'CIV': 5720, 'CMR': 3970,
    'COD': 1100, 'COG': 3990, 'COL': 15180, 'COM': 3190, 'CPV': 7330,
    'CRI': 21240, 'CUB': 9500, 'CYP': 42310, 'CZE': 41890, 'DEU': 54230,
    'DJI': 5690, 'DNK': 59610, 'DOM': 19140, 'DZA': 11490, 'ECU': 11220,
    'EGY': 12810, 'ERI': 1610, 'ESP': 40230, 'EST': 39110, 'ETH': 2620,
    'FIN': 50680, 'FJI': 12890, 'FRA': 47010, 'GAB': 16380, 'GBR': 46850,
    'GEO': 15560, 'GHA': 5740, 'GIN': 2610, 'GMB': 2320, 'GNB': 2060,
    'GNQ': 17380, 'GRC': 30890, 'GTM': 8910, 'GUY': 14040, 'HKG': 62190,
    'HND': 5700, 'HRV': 30950, 'HTI': 2920, 'HUN': 34480, 'IDN': 12070,
    'IND': 6460, 'IRL': 94390, 'IRN': 13540, 'IRQ': 10040, 'ISL': 55730,
    'ISR': 44850, 'ITA': 42860, 'JAM': 9440, 'JOR': 10670, 'JPN': 42200,
    'KAZ': 27050, 'KEN': 4950, 'KGZ': 5070, 'KHM': 4660, 'KIR': 2110,
    'KOR': 44230, 'KWT': 46920, 'LAO': 8110, 'LBN': 13930, 'LBR': 1600,
    'LBY': 18800, 'LCA': 14180, 'LKA': 13070, 'LSO': 2880, 'LTU': 39750,
    'LUX': 118290, 'LVA': 32040, 'MAR': 8070, 'MDA': 13260, 'MDG': 1640,
    'MDV': 19490, 'MEX': 19160, 'MKD': 16780, 'MLI': 2480, 'MLT': 45910,
    'MMR': 4820, 'MNE': 21110, 'MNG': 12720, 'MOZ': 1320, 'MRT': 5800,
    'MUS': 23900, 'MWI': 1550, 'MYS': 27900, 'NAM': 10480, 'NER': 1270,
    'NGA': 5360, 'NIC': 5650, 'NLD': 57540, 'NOR': 67170, 'NPL': 4050,
    'NZL': 45880, 'OMN': 30180, 'PAK': 5150, 'PAN': 27970, 'PER': 12690,
    'PHL': 8470, 'PNG': 4310, 'POL': 34430, 'PRT': 35680, 'PRY': 13410,
    'PSE': 5770, 'QAT': 94720, 'ROU': 31570, 'RUS': 28180, 'RWA': 2200,
    'SAU': 46760, 'SDN': 4140, 'SEN': 3650, 'SGP': 100710, 'SLB': 2430,
    'SLE': 1780, 'SLV': 9010, 'SOM': 880, 'SRB': 19760, 'SSD': 820,
    'STP': 4360, 'SUR': 15880, 'SVK': 32070, 'SVN': 40080, 'SWE': 55070,
    'SWZ': 10040, 'SYC': 28050, 'SYR': 3400, 'TCD': 1620, 'TGO': 2280,
    'THA': 18110, 'TJK': 3860, 'TKM': 16530, 'TLS': 4880, 'TON': 6260,
    'TTO': 26720, 'TUN': 11400, 'TUR': 31030, 'TZA': 2870, 'UGA': 2400,
    'UKR': 13050, 'URY': 23230, 'USA': 63020, 'UZB': 7480, 'VCT': 14490,
    'VEN': 7040, 'VNM': 10870, 'VUT': 3050, 'WSM': 5840, 'YEM': 1950,
    'ZAF': 13870, 'ZMB': 3670, 'ZWE': 2920
}

# Life expectancy at birth (years, 2020)
# Source: World Bank, supplemented with WHO estimates
FALLBACK_LIFE_EXPECTANCY = {
    'ABW': 76.1, 'AFG': 64.8, 'AGO': 61.6, 'ALB': 78.6, 'AND': 83.5,
    'ARE': 78.0, 'ARG': 76.7, 'ARM': 75.1, 'AUS': 83.2, 'AUT': 81.5,
    'AZE': 73.0, 'BDI': 61.7, 'BEL': 81.4, 'BEN': 62.8, 'BFA': 61.6,
    'BGD': 72.4, 'BGR': 74.9, 'BHR': 77.3, 'BHS': 74.0, 'BIH': 77.4,
    'BLR': 74.2, 'BLZ': 74.6, 'BOL': 71.5, 'BRA': 75.9, 'BRB': 79.2,
    'BRN': 75.9, 'BTN': 71.8, 'BWA': 69.6, 'CAF': 53.9, 'CAN': 82.4,
    'CHE': 83.8, 'CHL': 80.2, 'CHN': 77.1, 'CIV': 58.8, 'CMR': 59.3,
    'COD': 60.7, 'COG': 64.6, 'COL': 77.3, 'COM': 64.3, 'CPV': 73.0,
    'CRI': 80.3, 'CUB': 78.8, 'CYP': 80.9, 'CZE': 79.0, 'DEU': 81.3,
    'DJI': 67.1, 'DNK': 81.3, 'DOM': 74.1, 'DZA': 77.1, 'ECU': 77.0,
    'EGY': 72.0, 'ERI': 66.3, 'ESP': 83.2, 'EST': 78.6, 'ETH': 66.6,
    'FIN': 82.0, 'FJI': 67.4, 'FRA': 82.3, 'GAB': 66.5, 'GBR': 81.4,
    'GEO': 73.8, 'GHA': 64.1, 'GIN': 61.6, 'GMB': 62.6, 'GNB': 58.9,
    'GNQ': 59.1, 'GRC': 81.1, 'GTM': 74.3, 'GUY': 69.9, 'HKG': 85.3,
    'HND': 75.3, 'HRV': 78.4, 'HTI': 64.0, 'HUN': 76.4, 'IDN': 71.9,
    'IND': 70.2, 'IRL': 82.3, 'IRN': 76.7, 'IRQ': 70.6, 'ISL': 83.0,
    'ISR': 82.8, 'ITA': 83.0, 'JAM': 74.5, 'JOR': 74.5, 'JPN': 84.6,
    'KAZ': 73.2, 'KEN': 66.7, 'KGZ': 71.5, 'KHM': 69.8, 'KIR': 68.4,
    'KOR': 83.5, 'KWT': 75.5, 'LAO': 68.0, 'LBN': 79.0, 'LBR': 64.1,
    'LBY': 73.0, 'LCA': 76.2, 'LKA': 77.0, 'LSO': 54.3, 'LTU': 75.5,
    'LUX': 82.3, 'LVA': 75.1, 'MAR': 76.7, 'MDA': 71.9, 'MDG': 67.0,
    'MDV': 79.0, 'MEX': 75.1, 'MKD': 75.9, 'MLI': 59.3, 'MLT': 82.5,
    'MMR': 67.1, 'MNE': 76.9, 'MNG': 70.0, 'MOZ': 60.9, 'MRT': 64.9,
    'MUS': 75.0, 'MWI': 64.3, 'MYS': 76.2, 'NAM': 63.7, 'NER': 62.4,
    'NGA': 55.0, 'NIC': 74.5, 'NLD': 82.3, 'NOR': 83.2, 'NPL': 70.9,
    'NZL': 82.3, 'OMN': 78.2, 'PAK': 67.3, 'PAN': 78.5, 'PER': 76.9,
    'PHL': 71.2, 'PNG': 64.5, 'POL': 78.0, 'PRT': 81.9, 'PRY': 74.3,
    'PSE': 74.1, 'QAT': 80.2, 'ROU': 75.6, 'RUS': 71.3, 'RWA': 69.0,
    'SAU': 75.1, 'SDN': 65.3, 'SEN': 68.0, 'SGP': 83.6, 'SLB': 73.0,
    'SLE': 54.7, 'SLV': 73.3, 'SOM': 57.4, 'SRB': 76.0, 'SSD': 57.9,
    'STP': 70.4, 'SUR': 71.7, 'SVK': 77.4, 'SVN': 81.3, 'SWE': 82.8,
    'SWZ': 60.2, 'SYC': 73.4, 'SYR': 73.7, 'TCD': 54.2, 'TGO': 61.0,
    'THA': 77.7, 'TJK': 71.1, 'TKM': 68.2, 'TLS': 69.5, 'TON': 71.0,
    'TTO': 73.5, 'TUN': 76.7, 'TUR': 78.0, 'TZA': 65.5, 'UGA': 63.4,
    'UKR': 71.6, 'URY': 77.9, 'USA': 77.3, 'UZB': 71.7, 'VCT': 72.5,
    'VEN': 72.1, 'VNM': 75.4, 'VUT': 70.5, 'WSM': 73.2, 'YEM': 66.1,
    'ZAF': 64.1, 'ZMB': 63.9, 'ZWE': 61.5
}


# =============================================================================
# Configuration Management
# =============================================================================

def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to config file. If None, uses default location.

    Returns:
        Configuration dictionary
    """
    if config_path is None:
        config_path = Path(__file__).parent / "config.yaml"

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    return config


# =============================================================================
# Data Source Manager
# =============================================================================

class DataSourceManager:
    """
    Manages connections to external data sources with caching support.

    Supported sources:
        - World Bank Open Data API
        - Eurostat API
        - WHO GHO API
        - Local file cache
    """

    def __init__(self, config_path: Optional[str] = None):
        """Initialize with configuration."""
        self.config = load_config(config_path)
        self.cache_dir = Path(__file__).parent / self.config.get('cache', {}).get('directory', 'sources')
        self.cache_enabled = self.config.get('cache', {}).get('enabled', True)
        self.cache_max_age = self.config.get('cache', {}).get('max_age_days', 30)

        # Ensure cache directories exist
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_path(self, source: str, identifier: str) -> Path:
        """Generate cache file path."""
        safe_id = hashlib.md5(identifier.encode()).hexdigest()[:12]
        return self.cache_dir / source / f"{safe_id}.json"

    def _is_cache_valid(self, cache_path: Path) -> bool:
        """Check if cache file exists and is not expired."""
        if not cache_path.exists():
            return False

        file_time = datetime.fromtimestamp(cache_path.stat().st_mtime)
        age = datetime.now() - file_time
        return age < timedelta(days=self.cache_max_age)

    def _load_from_cache(self, cache_path: Path) -> Optional[Dict]:
        """Load data from cache file."""
        try:
            with open(cache_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None

    def _save_to_cache(self, cache_path: Path, data: Dict) -> None:
        """Save data to cache file."""
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(cache_path, 'w') as f:
            json.dump(data, f)

    # -------------------------------------------------------------------------
    # World Bank API
    # -------------------------------------------------------------------------

    def fetch_world_bank(
        self,
        indicator: str,
        countries: Optional[List[str]] = None,
        start_year: int = 2010,
        end_year: int = 2023
    ) -> pd.DataFrame:
        """
        Fetch data from World Bank API.

        Args:
            indicator: World Bank indicator code (e.g., 'NY.GDP.PCAP.PP.CD')
            countries: List of ISO3 country codes. If None, fetches all.
            start_year: Start year for data
            end_year: End year for data

        Returns:
            DataFrame with columns: country_code, country_name, year, value
        """
        wb_config = self.config.get('world_bank', {})
        base_url = wb_config.get('base_url', 'https://api.worldbank.org/v2')
        per_page = wb_config.get('per_page', 1000)

        # Build country string
        country_str = 'all' if countries is None else ';'.join(countries)

        # Cache key
        cache_id = f"wb_{indicator}_{country_str}_{start_year}_{end_year}"
        cache_path = self._get_cache_path('world_bank', cache_id)

        # Check cache
        if self.cache_enabled and self._is_cache_valid(cache_path):
            logger.info(f"Loading World Bank {indicator} from cache")
            cached = self._load_from_cache(cache_path)
            if cached:
                return pd.DataFrame(cached)

        # Fetch from API
        logger.info(f"Fetching World Bank indicator: {indicator}")

        url = f"{base_url}/country/{country_str}/indicator/{indicator}"
        params = {
            'format': 'json',
            'per_page': per_page,
            'date': f"{start_year}:{end_year}"
        }

        all_data = []
        page = 1

        while True:
            params['page'] = page
            response = requests.get(url, params=params)

            if response.status_code != 200:
                logger.error(f"World Bank API error: {response.status_code}")
                break

            result = response.json()

            if len(result) < 2 or result[1] is None:
                break

            for record in result[1]:
                if record['value'] is not None:
                    # Use ISO3 code (countryiso3code) instead of 2-letter code
                    iso3 = record.get('countryiso3code', record['country']['id'])
                    all_data.append({
                        'country_code': iso3,
                        'country_name': record['country']['value'],
                        'year': int(record['date']),
                        'value': float(record['value'])
                    })

            # Check if more pages
            total_pages = result[0].get('pages', 1)
            if page >= total_pages:
                break
            page += 1

        df = pd.DataFrame(all_data)

        # Cache results
        if self.cache_enabled and not df.empty:
            self._save_to_cache(cache_path, df.to_dict('records'))

        return df

    def fetch_gdp_per_capita_ppp(
        self,
        countries: Optional[List[str]] = None,
        year: int = 2020,
        use_fallback: bool = True
    ) -> pd.Series:
        """
        Fetch GDP per capita (PPP) for specified year.

        Args:
            countries: List of ISO3 country codes
            year: Year for data
            use_fallback: Whether to use fallback data if API fails

        Returns:
            Series indexed by country code with GDP per capita values
        """
        indicator = self.config['world_bank']['indicators']['gdp_per_capita_ppp']
        df = self.fetch_world_bank(indicator, countries, year, year)

        if df.empty:
            logger.warning(f"No GDP data found for year {year} from API")
            if use_fallback:
                logger.info("Using fallback GDP per capita data")
                if countries:
                    fallback_data = {c: FALLBACK_GDP_PER_CAPITA.get(c, np.nan) for c in countries}
                else:
                    fallback_data = FALLBACK_GDP_PER_CAPITA.copy()
                return pd.Series(fallback_data)
            return pd.Series(dtype=float)

        return df.set_index('country_code')['value']

    def fetch_life_expectancy(
        self,
        countries: Optional[List[str]] = None,
        use_fallback: bool = True
    ) -> pd.Series:
        """
        Fetch life expectancy at birth.

        Args:
            countries: List of ISO3 country codes
            use_fallback: Whether to use fallback data if API fails

        Returns:
            Series indexed by country code with life expectancy values
        """
        indicator = self.config['world_bank']['indicators'].get('life_expectancy', 'SP.DYN.LE00.IN')
        df = self.fetch_world_bank(indicator, countries, 2018, 2022)

        if df.empty:
            logger.warning("No life expectancy data found from API")
            if use_fallback:
                logger.info("Using fallback life expectancy data")
                if countries:
                    fallback_data = {c: FALLBACK_LIFE_EXPECTANCY.get(c, 75.0) for c in countries}
                else:
                    fallback_data = FALLBACK_LIFE_EXPECTANCY.copy()
                return pd.Series(fallback_data)
            return pd.Series(dtype=float)

        # Get most recent year for each country
        latest = df.sort_values('year', ascending=False).groupby('country_code').first()
        return latest['value']

    # -------------------------------------------------------------------------
    # Eurostat API
    # -------------------------------------------------------------------------

    def fetch_eurostat(
        self,
        dataset: str,
        filters: Optional[Dict[str, str]] = None
    ) -> pd.DataFrame:
        """
        Fetch data from Eurostat API.

        Args:
            dataset: Eurostat dataset code (e.g., 'hsw_n2_01')
            filters: Dictionary of dimension filters

        Returns:
            DataFrame with Eurostat data
        """
        base_url = self.config.get('eurostat', {}).get('base_url')

        # Cache key
        filter_str = json.dumps(filters, sort_keys=True) if filters else ''
        cache_id = f"eurostat_{dataset}_{filter_str}"
        cache_path = self._get_cache_path('eurostat', cache_id)

        # Check cache
        if self.cache_enabled and self._is_cache_valid(cache_path):
            logger.info(f"Loading Eurostat {dataset} from cache")
            cached = self._load_from_cache(cache_path)
            if cached:
                return pd.DataFrame(cached)

        # Fetch from API
        logger.info(f"Fetching Eurostat dataset: {dataset}")

        url = f"{base_url}/data/{dataset}"
        params = {'format': 'JSON'}
        if filters:
            params.update(filters)

        response = requests.get(url, params=params)

        if response.status_code != 200:
            logger.error(f"Eurostat API error: {response.status_code}")
            return pd.DataFrame()

        data = response.json()

        # Parse Eurostat JSON-stat format
        df = self._parse_eurostat_json(data)

        # Cache results
        if self.cache_enabled and not df.empty:
            self._save_to_cache(cache_path, df.to_dict('records'))

        return df

    def _parse_eurostat_json(self, data: Dict) -> pd.DataFrame:
        """Parse Eurostat JSON-stat format into DataFrame."""
        try:
            # Get dimensions
            dimensions = data.get('dimension', {})
            values = data.get('value', {})

            if not dimensions or not values:
                return pd.DataFrame()

            # Build index from dimensions
            dim_names = list(dimensions.keys())
            dim_sizes = [len(dimensions[d].get('category', {}).get('index', {})) for d in dim_names]

            # Create records
            records = []
            for idx_str, value in values.items():
                idx = int(idx_str)
                record = {'value': value}

                # Decode multi-dimensional index
                for i, dim in enumerate(dim_names):
                    categories = dimensions[dim].get('category', {})
                    labels = categories.get('label', {})
                    index_map = categories.get('index', {})

                    # Calculate dimension index
                    divisor = 1
                    for j in range(i + 1, len(dim_sizes)):
                        divisor *= dim_sizes[j]
                    dim_idx = (idx // divisor) % dim_sizes[i]

                    # Find category for this index
                    for cat_id, cat_idx in index_map.items():
                        if cat_idx == dim_idx:
                            record[dim] = labels.get(cat_id, cat_id)
                            break

                records.append(record)

            return pd.DataFrame(records)

        except Exception as e:
            logger.error(f"Error parsing Eurostat data: {e}")
            return pd.DataFrame()

    # -------------------------------------------------------------------------
    # WHO API
    # -------------------------------------------------------------------------

    def fetch_who(
        self,
        indicator: str,
        countries: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Fetch data from WHO Global Health Observatory API.

        Args:
            indicator: WHO indicator code
            countries: List of ISO3 country codes

        Returns:
            DataFrame with WHO data
        """
        base_url = self.config.get('who', {}).get('base_url', 'https://ghoapi.azureedge.net/api')

        # Cache key
        country_str = ','.join(countries) if countries else 'all'
        cache_id = f"who_{indicator}_{country_str}"
        cache_path = self._get_cache_path('who', cache_id)

        # Check cache
        if self.cache_enabled and self._is_cache_valid(cache_path):
            logger.info(f"Loading WHO {indicator} from cache")
            cached = self._load_from_cache(cache_path)
            if cached:
                return pd.DataFrame(cached)

        # Fetch from API
        logger.info(f"Fetching WHO indicator: {indicator}")

        url = f"{base_url}/{indicator}"
        response = requests.get(url)

        if response.status_code != 200:
            logger.error(f"WHO API error: {response.status_code}")
            return pd.DataFrame()

        data = response.json()
        records = data.get('value', [])

        df = pd.DataFrame(records)

        # Filter countries if specified
        if countries and 'SpatialDim' in df.columns:
            df = df[df['SpatialDim'].isin(countries)]

        # Cache results
        if self.cache_enabled and not df.empty:
            self._save_to_cache(cache_path, df.to_dict('records'))

        return df


# =============================================================================
# Value Transfer Methods
# =============================================================================

class ValueTransfer:
    """
    Implements value transfer methodologies for adjusting damage costs
    across countries based on economic differences.

    Methods:
        - Income elasticity adjustment (VSL, WTP)
        - PPP adjustment
        - Benefit transfer
    """

    def __init__(self, config_path: Optional[str] = None):
        """Initialize with configuration."""
        self.config = load_config(config_path)
        self.vt_config = self.config.get('value_transfer', {})

    @staticmethod
    def income_elasticity_adjustment(
        base_value: float,
        base_gdp_per_capita: float,
        target_gdp_per_capita: float,
        elasticity: float = 1.0
    ) -> float:
        """
        Adjust values using income elasticity of willingness to pay.

        Formula: V_target = V_base × (GDP_target / GDP_base)^elasticity

        Args:
            base_value: Value in base country
            base_gdp_per_capita: GDP per capita in base country
            target_gdp_per_capita: GDP per capita in target country
            elasticity: Income elasticity (default 1.0 = unit elastic)

        Returns:
            Adjusted value for target country
        """
        if base_gdp_per_capita <= 0 or target_gdp_per_capita <= 0:
            return base_value

        ratio = target_gdp_per_capita / base_gdp_per_capita
        return base_value * (ratio ** elasticity)

    @staticmethod
    def ppp_adjustment(
        value_local_currency: float,
        ppp_factor: float
    ) -> float:
        """
        Convert local currency to international dollars using PPP.

        Args:
            value_local_currency: Value in local currency
            ppp_factor: PPP conversion factor (local currency per int'l $)

        Returns:
            Value in international dollars
        """
        if ppp_factor <= 0:
            return value_local_currency

        return value_local_currency / ppp_factor

    def transfer_to_countries(
        self,
        base_value: float,
        base_country: str,
        gdp_data: pd.Series,
        elasticity: float = 1.0
    ) -> pd.Series:
        """
        Transfer a base value to all countries using income elasticity.

        Args:
            base_value: Value in base country
            base_country: ISO3 code of base country
            gdp_data: Series of GDP per capita indexed by country code
            elasticity: Income elasticity

        Returns:
            Series of adjusted values indexed by country code
        """
        base_gdp = gdp_data.get(base_country)

        if base_gdp is None or pd.isna(base_gdp):
            logger.warning(f"No GDP data for base country {base_country}, using mean")
            base_gdp = gdp_data.mean()

        adjusted = gdp_data.apply(
            lambda gdp: self.income_elasticity_adjustment(
                base_value, base_gdp, gdp, elasticity
            )
        )

        return adjusted


# =============================================================================
# Output Utilities
# =============================================================================

def save_generated_data(
    df: pd.DataFrame,
    output_name: str,
    output_dir: Optional[Path] = None,
    metadata: Optional[Dict[str, Any]] = None,
    formats: Optional[List[str]] = None
) -> Dict[str, Path]:
    """
    Save generated data in HDF5 and Excel formats with metadata.
    Follows TVP output conventions.

    Args:
        df: DataFrame to save
        output_name: Base name for output files (without extension)
        output_dir: Output directory (default: 'generated')
        metadata: Dictionary of metadata to attach
        formats: List of formats to save ('h5', 'xlsx')

    Returns:
        Dictionary mapping format to output path
    """
    if output_dir is None:
        output_dir = Path(__file__).parent / "generated"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if formats is None:
        formats = ['h5', 'xlsx']

    # Add timestamp to output name
    timestamp = datetime.now().strftime("%Y%m%d")
    full_name = f"{timestamp}_{output_name}"

    # Default metadata
    if metadata is None:
        metadata = {}

    metadata['generated_date'] = datetime.now().isoformat()
    metadata['generator_version'] = '1.0'

    output_paths = {}

    # Save HDF5
    if 'h5' in formats:
        h5_path = output_dir / f"{full_name}.h5"
        with pd.HDFStore(h5_path, mode='w') as store:
            store['coefficients'] = df
            store.get_storer('coefficients').attrs.metadata = metadata
        output_paths['h5'] = h5_path
        logger.info(f"Saved HDF5: {h5_path}")

    # Save Excel
    if 'xlsx' in formats:
        xlsx_path = output_dir / f"{full_name}.xlsx"

        with pd.ExcelWriter(xlsx_path, engine='openpyxl') as writer:
            # Main data
            df.to_excel(writer, sheet_name='Coefficients', index=True)

            # Metadata sheet
            meta_df = pd.DataFrame([
                {'Parameter': k, 'Value': str(v)}
                for k, v in metadata.items()
            ])
            meta_df.to_excel(writer, sheet_name='Metadata', index=False)

        output_paths['xlsx'] = xlsx_path
        logger.info(f"Saved Excel: {xlsx_path}")

    return output_paths


def load_generated_data(
    output_name: str,
    output_dir: Optional[Path] = None,
    format: str = 'h5'
) -> pd.DataFrame:
    """
    Load previously generated data.

    Args:
        output_name: Base name of output file (with or without date prefix)
        output_dir: Output directory
        format: Format to load ('h5' or 'xlsx')

    Returns:
        DataFrame with generated data
    """
    if output_dir is None:
        output_dir = Path(__file__).parent / "generated"

    output_dir = Path(output_dir)

    # Find matching file (most recent if multiple)
    pattern = f"*{output_name}.{format}"
    matches = sorted(output_dir.glob(pattern), reverse=True)

    if not matches:
        raise FileNotFoundError(f"No generated data found matching: {pattern}")

    file_path = matches[0]
    logger.info(f"Loading generated data from: {file_path}")

    if format == 'h5':
        return pd.read_hdf(file_path, 'coefficients')
    else:
        return pd.read_excel(file_path, sheet_name='Coefficients', index_col=0)


# =============================================================================
# TVP Integration Utilities
# =============================================================================

def load_tvp_country_list() -> pd.DataFrame:
    """
    Load the standard TVP 188-country list from model definitions.

    Returns:
        DataFrame with country information (columns: ISO3)
    """
    # Try to import from existing TVP infrastructure
    try:
        import sys
        parent_dir = Path(__file__).parent.parent
        sys.path.insert(0, str(parent_dir))

        from value_factor_utils import load_common_data

        # Get paths from TVP config
        ot_definitions_path = parent_dir / "input_data" / "Model_definitions_owntable.h5"
        deflator_path = parent_dir / "input_data" / "241001_worldbank_deflator.h5"

        if not ot_definitions_path.exists():
            logger.warning(f"Model definitions file not found: {ot_definitions_path}")
            return pd.DataFrame(columns=['ISO3'])

        if not deflator_path.exists():
            logger.warning(f"Deflator file not found: {deflator_path}")
            return pd.DataFrame(columns=['ISO3'])

        # Load common data
        common_data = load_common_data(
            ot_definitions_path=str(ot_definitions_path),
            deflator_file_path=str(deflator_path),
            deflator_key="deflator_nov23"
        )

        # Extract countries - this is an Index, not a DataFrame
        ot_countries = common_data.get('ot_countries')

        if ot_countries is not None:
            # Convert Index to DataFrame
            countries_df = pd.DataFrame({'ISO3': list(ot_countries)})
            logger.info(f"Loaded {len(countries_df)} countries from TVP")
            return countries_df

        return pd.DataFrame(columns=['ISO3'])

    except Exception as e:
        logger.warning(f"Could not load TVP country list: {e}")
        # Return empty DataFrame - scripts should handle this
        return pd.DataFrame(columns=['ISO3'])


def load_tvp_deflators() -> pd.DataFrame:
    """
    Load World Bank GDP deflators from TVP input data.

    Returns:
        DataFrame with deflator values by country and year
    """
    try:
        import sys
        parent_dir = Path(__file__).parent.parent
        sys.path.insert(0, str(parent_dir))

        from value_factor_utils import load_common_data

        ot_definitions_path = parent_dir / "input_data" / "Model_definitions_owntable.h5"
        deflator_path = parent_dir / "input_data" / "241001_worldbank_deflator.h5"

        if not ot_definitions_path.exists() or not deflator_path.exists():
            logger.warning("TVP input files not found")
            return pd.DataFrame()

        common_data = load_common_data(
            ot_definitions_path=str(ot_definitions_path),
            deflator_file_path=str(deflator_path),
            deflator_key="deflator_nov23"
        )

        return common_data.get('deflators', pd.DataFrame())

    except Exception as e:
        logger.warning(f"Could not load TVP deflators: {e}")
        return pd.DataFrame()


# =============================================================================
# Validation Utilities
# =============================================================================

def validate_output(
    df: pd.DataFrame,
    expected_countries: int = 188,
    value_column: str = 'value',
    allow_negative: bool = True
) -> Dict[str, Any]:
    """
    Validate generated output data.

    Args:
        df: DataFrame to validate
        expected_countries: Expected number of countries
        value_column: Name of value column to check
        allow_negative: Whether negative values are allowed

    Returns:
        Dictionary with validation results
    """
    results = {
        'valid': True,
        'errors': [],
        'warnings': [],
        'stats': {}
    }

    # Check for missing values
    if df.isnull().any().any():
        n_missing = df.isnull().sum().sum()
        results['warnings'].append(f"Found {n_missing} missing values")

    # Check country count
    if 'country' in df.columns:
        n_countries = df['country'].nunique()
        results['stats']['n_countries'] = n_countries
        if n_countries != expected_countries:
            results['warnings'].append(
                f"Expected {expected_countries} countries, found {n_countries}"
            )

    # Check value ranges
    if value_column in df.columns:
        values = df[value_column]
        results['stats']['min'] = values.min()
        results['stats']['max'] = values.max()
        results['stats']['mean'] = values.mean()

        if not allow_negative and (values < 0).any():
            n_negative = (values < 0).sum()
            results['errors'].append(f"Found {n_negative} negative values")
            results['valid'] = False

    return results


# =============================================================================
# Main execution (for testing)
# =============================================================================

if __name__ == "__main__":
    # Test configuration loading
    print("Testing generator_utils.py")
    print("=" * 60)

    config = load_config()
    print(f"Loaded config with {len(config)} sections")

    # Test DataSourceManager
    dm = DataSourceManager()
    print(f"DataSourceManager initialized, cache dir: {dm.cache_dir}")

    # Test World Bank API (small request)
    print("\nTesting World Bank API...")
    try:
        gdp = dm.fetch_gdp_per_capita_ppp(countries=['DEU', 'USA', 'CHN'], year=2020)
        print(f"GDP per capita (PPP) 2020:")
        print(gdp)
    except Exception as e:
        print(f"World Bank API test failed: {e}")

    # Test value transfer
    print("\nTesting value transfer...")
    vt = ValueTransfer()
    base_value = 100
    adjusted = vt.income_elasticity_adjustment(
        base_value=base_value,
        base_gdp_per_capita=50000,
        target_gdp_per_capita=25000,
        elasticity=1.0
    )
    print(f"Base value: {base_value}, Adjusted (half GDP): {adjusted:.2f}")

    print("\n" + "=" * 60)
    print("Tests complete!")
