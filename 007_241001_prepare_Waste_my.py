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

# Negative Impact of Waste results from:
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################

# this coefficient has not been updated (apart from bug fixes and MY structure) since 2022-05-09
# therefore, coefficients are still calculated in the data folder in Excel
# in the medium run, the calculation should be transferred to this python code while the (raw) data used should be stored in the data folder

################################################################################
################################################################################

################################################################################
#%%
### 01. PATHS ##################################################################
################################################################################

wasteData = 'input_data/220509_Waste figures merged_update.xlsx' # this data already includes the calculation of the coefficient

OTdefinitions = 'input_data/Model_definitions_owntable.h5'

# annualQuotas = str(r'../../../../05 Jahresquoten/240910_Jahresquoten.h5')
# gdp_factors_source = str(r'../../../../02 Satellite Accounts/summarized and formatted as own table my/24-09-26_formatted_GDPFACTORS.h5')
deflator_file = str(r'input_data/241001_worldbank_deflator.h5')

# save paths
todayStr = '2024-10-01'
fileSave = todayStr + str(r'_formatted_MonWaste_my.h5')
ExcelSaveFile = str(r'output/' + todayStr + r'_coefficients_Waste.xlsx')

################################################################################
################################################################################




################################################################################

#%%
### 02. LOAD DATA ##############################################################
################################################################################

# waste coefficient data
hazard_inc_data = pd.read_excel(wasteData, sheet_name='Waste_hazardous_incinerated', index_col=1, header=3)
hazard_lfill_data = pd.read_excel(wasteData, sheet_name='Waste_hazardous_landfill', index_col=1, header=3)
nonhaz_inc_data = pd.read_excel(wasteData, sheet_name='Waste_nonhazardous_incinerated', index_col=1, header=3)
nonhaz_lfill_data = pd.read_excel(wasteData, sheet_name='Waste_nonhazardous_landfill', index_col=1, header=3)

# MF data
OTcountries = pd.read_hdf(OTdefinitions, key='countries').sort_index().index
OTsectors = pd.read_hdf(OTdefinitions, key='industries').index

# deflators
deflator_frame = pd.read_hdf(deflator_file, key='deflator_nov23')
# gdp_factors = pd.read_hdf(gdp_factors_source, key='gdp_factors')


###############################################################################
###############################################################################






################################################################################
#%%
### 03. PROCESS DATA ###########################################################
################################################################################

# prepare coefficient frames
hazard_inc_coeff = hazard_inc_data['costs'].to_frame()
hazard_inc_coeff = hazard_inc_coeff.rename({'costs': 'COEFFICIENT Waste_hazardous_incinerated, in USD (WifOR)'}, axis=1)

hazard_lfill_coeff = hazard_lfill_data['costs'].to_frame()
hazard_lfill_coeff = hazard_lfill_coeff.rename({'costs': 'COEFFICIENT Waste_hazardous_landfill, in USD (WifOR)'}, axis=1)

nonhaz_inc_coeff = nonhaz_inc_data['costs'].to_frame()
nonhaz_inc_coeff = nonhaz_inc_coeff.rename({'costs': 'COEFFICIENT Waste_nonhazardous_incinerated, in USD (WifOR)'}, axis=1)

nonhaz_lfill_coeff = nonhaz_lfill_data['costs'].to_frame()
nonhaz_lfill_coeff = nonhaz_lfill_coeff.rename({'costs': 'COEFFICIENT Waste_nonhazardous_landfill, in USD (WifOR)'}, axis=1)

waste_coeff = pd.concat([hazard_inc_coeff, hazard_lfill_coeff, nonhaz_inc_coeff, nonhaz_lfill_coeff], axis=1)

# to recovered (coefficient is zero)
waste_coeff['COEFFICIENT Waste_hazardous_recovered, in USD (WifOR)'] = 0
waste_coeff['COEFFICIENT Waste_nonhazardous_recovered, in USD (WifOR)'] = 0

waste_coeff = waste_coeff.T
waste_coeff.columns.name = 'GeoRegion'

# adjust country codes for owntable
waste_coeff = waste_coeff.rename({'SSD': 'SDS', 'SDN': 'SUD'}, axis=1)

# set years
# years = np.linspace(2014,2028,15).astype(int).astype(str)
years = np.linspace(2014,2030,17).astype(int)
years = np.append(years, [2050, 2100]).astype(str)
dataYear = '2020'

indicators = ['COEFFICIENT Waste_hazardous_incinerated, in USD (WifOR)',
              'COEFFICIENT Waste_hazardous_landfill, in USD (WifOR)',
              'COEFFICIENT Waste_hazardous_recovered, in USD (WifOR)',
              'COEFFICIENT Waste_nonhazardous_incinerated, in USD (WifOR)',
              'COEFFICIENT Waste_nonhazardous_landfill, in USD (WifOR)',
              'COEFFICIENT Waste_nonhazardous_recovered, in USD (WifOR)']

# prepare final frame (negative coefficient!)
coeff = pd.DataFrame(-1.,
            index=pd.MultiIndex.from_product([years, indicators], names=['Year', 'Variable']),
            columns=pd.MultiIndex.from_product([OTcountries, OTsectors], names=['GeoRegion', 'NACE']),
            dtype=float)

for year in years:
    for indicator in indicators:
        coeff.loc[(year, indicator), :] = coeff.loc[(year, indicator), :].mul(waste_coeff.loc[indicator])

# create unit information
units = pd.DataFrame(index=coeff.index.get_level_values(1).unique(),
                     columns=years)
units.columns.name = 'Year'

for year in years:
    for indicator in indicators:
        units.loc[indicator, year] = '2020USD/kg'

coeff
units

###############################################################################
###############################################################################





################################################################################
#%%
### 04. MULTIYEAR/DEFLATION ####################################################
################################################################################
# Until here, we have created value factors for only one year, i.e. 2020. To cr-
# eate a multiyear structure with varying values over the years, the 2020 value 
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
coeff_final.loc[(slice(None), 'COEFFICIENT Waste_hazardous_incinerated, in USD (WifOR)'), :]

## adjust unit information
for y in deflator_years:
    units[y] = y + 'USD/kg'
for y in forecast_years:
    units[y] = last_deflator_year + 'USD/kg'

###############################################################################
###############################################################################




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