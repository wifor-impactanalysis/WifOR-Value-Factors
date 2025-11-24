################################################################################
#%%
### 00. IMPORTS ################################################################
################################################################################
import os
import pandas as pd
import numpy as np
from license_check import require_license_acceptance

# Check license acceptance before proceeding
require_license_acceptance()


# Description ##################################################################
################################################################################
# Indicator responsibility: XXX

# Indicator and data info ######################################################
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
# this coefficient has been updated on 2024-10-22 by Rita
# however, coefficients are still calculated in the data folder
# in the medium run, the calculation should be transferred to this python code while the (raw) data used should be stored in the data folder




################################################################################
################################################################################

################################################################################
#%%
### 01. PATHS ##################################################################
################################################################################

# dataFile = str(r'../../02 Data and Literature/02 Environmental/GHG/20241022_ssc_nordhaus.h5')
# probably this one:
dataFile = str(r'input_data/20241022_scc_nordhaus.h5')

OTdefinitions = str(r'input_data/Model_definitions_owntable.h5')

deflator_file = str(r'input_data/241001_worldbank_deflator.h5')


# save paths
# todayStr = '2024-10-24'
todayStr = '2024-11-18'
fileSave = todayStr + str(r'_formatted_MonGHG_my.h5')
ExcelSaveFile = str(r'output/' + todayStr + r'_coefficients_GHG.xlsx')

################################################################################
################################################################################






################################################################################
#%%
### 02. LOAD DATA ##############################################################
################################################################################
# coeff data
coeffs_data = pd.read_hdf(dataFile, key='df')

# MF data
OTcountries = pd.read_hdf(OTdefinitions, key='countries').sort_index().index
OTsectors = pd.read_hdf(OTdefinitions, key='industries').index

# deflators
deflator_frame = pd.read_hdf(deflator_file, key='deflator_nov23')

################################################################################
################################################################################




################################################################################
#%%
### 03. PROCESS DATA ###########################################################
################################################################################
# prepare coefficient frames
ghg_coeff = coeffs_data.set_index(['year', 'scenario'])
ghg_coeff = ghg_coeff.unstack('year')
ghg_coeff.index.get_level_values(0).unique() # 11 scenarios?
ghg_coeff = ghg_coeff.droplevel(0, axis=1)

ghg_coeff.index.name = 'Variable'
ghg_coeff.columns.name = 'Year'
ghg_coeff.index = ['COEFFICIENT GHG_' + s + ', in USD (WifOR)' for s in ghg_coeff.index]
ghg_coeff.columns = ghg_coeff.columns.map(str)

# convert from $/t CO2e to $/kg
ghg_coeff = ghg_coeff / 1000

# set years
years = np.linspace(2014,2030,17).astype(int)
years = np.append(years, [2050, 2100]).astype(str)
dataYear = '2019'

indicators = ghg_coeff.index.to_list() # ['COEFFICIENT <NAME YOUR INDICATOR(S)>, in USD (WifOR)']

# prepare final frame (negative coefficients!)
coeff = pd.DataFrame(-1.,
            index=pd.MultiIndex.from_product([years, indicators], names=['Year', 'Variable']),
            columns=pd.MultiIndex.from_product([OTcountries, OTsectors], names=['GeoRegion', 'NACE']),
            dtype=float)

for year in years:
    for indicator in indicators:
        coeff.loc[(year, indicator), :] = coeff.loc[(year, indicator), :].mul(ghg_coeff.loc[indicator, year])

# create unit information
units = pd.DataFrame(index=coeff.index.get_level_values(1).unique(),
                     columns=years)
units.columns.name = 'Year'

for year in years:
    for indicator in indicators:
        units.loc[indicator, year] = dataYear + 'USD/kg'

coeff
units

###############################################################################
###############################################################################







################################################################################
#%%
### 04. MULTIYEAR/DEFLATION ####################################################
################################################################################
# Until here, we have created value factors for only one year, i.e. 2019. To cr-
# eate a multiyear structure with varying values over the years, the 2019 value
# is deflated for other years in this part of the code. For now, we don't inclu-
# de an inflation forecast for future years but set the value constant from 2022
# on. In a future version, this might be changed to an indicator specific multi-
# year structure and an additional forecast.

coeff
deflator_frame
dataYear
years

## create deflator frame
deflator = deflator_frame.loc[OTcountries, deflator_frame.columns.isin(years)] / 100

deflator_years = deflator.columns
last_deflator_year = deflator_years[-1]
forecast_years = list(set(years).difference(deflator_years))

# create factors from gdp factors
# gdp_factors_forecastyears = gdp_factors.loc[:, forecast_years].div(
#     gdp_factors.loc[:, last_inflate_year], axis=0).mul(
#     deflator.loc[:, last_inflate_year], axis=0)
# gdp_factors_forecastyears.index.name = 'GeoRegion'
# gdp_factors_forecastyears.columns.name = 'Year'

# combine to get values for whole time series
# inflation_factors = pd.concat([deflator, gdp_factors_forecastyears], axis=1)[years]

# create inflation factor frame with forecast = last data year
inflation_factors = pd.DataFrame(index=OTcountries, columns=years)
for c in OTcountries:
    for y in deflator_years:
        inflation_factors.loc[c, y] = deflator.loc[c, y]

for y in forecast_years:
    inflation_factors[y] = inflation_factors[last_deflator_year]

# create factors relative to dataYear
inflation_factors = inflation_factors.div(inflation_factors[dataYear], axis=0)

inflation_factors.index.name = 'GeoRegion'
inflation_factors.columns.name = 'Year'

## deflate with USD rate
coeff_final = coeff.copy()
for year in years:
    for indicator in indicators:
        coeff_final.loc[(year, indicator), :] = coeff.loc[(year, indicator), :].mul(inflation_factors.loc['USA', year])

# test
coeff_final.loc[(slice(None), 'COEFFICIENT GHG_R=1%, in USD (WifOR)'), :]

## adjust unit information
for y in deflator_years:
    units[y] = y + 'USD/kg'
for y in forecast_years:
    units[y] = last_deflator_year + 'USD/kg'



################################################################################
################################################################################




################################################################################
#%%
### 05. SAVE ###################################################################
################################################################################
coeff_final
units

# Create output directory if it doesn't exist
os.makedirs('output', exist_ok=True)

coeff_final.to_hdf(fileSave, key='coefficient')
units.to_hdf(fileSave, key='unit')

with pd.ExcelWriter(ExcelSaveFile, engine='openpyxl', mode='w') as writer:
    coeff_final.to_excel(writer, sheet_name='Coefficients', merge_cells=False, freeze_panes=(1,2))
    units.to_excel(writer, sheet_name='Units', merge_cells=False, freeze_panes=(1,1))

################################################################################
################################################################################
#%%