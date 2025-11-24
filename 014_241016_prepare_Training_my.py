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
# this coefficient has not been updated (apart from bug fixes and MY structure) since 2022-05-29
# therefore, coefficients are still calculated in the data folder in an separated code
# in the medium run, the calculation should be transferred to this python code while the (raw) data used should be stored in the data folder




################################################################################
################################################################################

################################################################################
#%%
### 01. PATHS ##################################################################
################################################################################

dataFile = str(r'input_data/220529_training_value_per_hour_bysector.h5')

OTdefinitions = str(r'input_data/Model_definitions_owntable.h5')

deflator_file = str(r'input_data/241001_worldbank_deflator.h5')


# save paths
todayStr = '2024-10-16'
fileSave = todayStr + str(r'_formatted_MonTrain_my.h5')
ExcelSaveFile = str(r'output/' + todayStr + r'_coefficients_Training.xlsx')

################################################################################
################################################################################






################################################################################
#%%
### 02. LOAD DATA ##############################################################
################################################################################
# coeff data
coeffs_data = pd.read_hdf(dataFile, key='value_per_hour')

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
training_coeff = coeffs_data['value_per_hour_GVA_2020USD_PPP'].to_frame().T
training_coeff.rename({'value_per_hour_GVA_2020USD_PPP': 'COEFFICIENT TrainingHours, in USD (WifOR)'}, axis=0, inplace=True)
training_coeff.index.name = 'Variable'

# set years
years = np.linspace(2014,2030,17).astype(int)
years = np.append(years, [2050, 2100]).astype(str)
dataYear = '2020'

indicators = training_coeff.index.to_list()

# prepare final frame
coeff = pd.DataFrame(1.,
            index=pd.MultiIndex.from_product([years, indicators], names=['Year', 'Variable']),
            columns=pd.MultiIndex.from_product([OTcountries, OTsectors], names=['GeoRegion', 'NACE']),
            dtype=float)

for year in years:
    for indicator in indicators:
        coeff.loc[(year, indicator), :] = coeff.loc[(year, indicator), :].mul(training_coeff.loc[indicator])

# create unit information
units = pd.DataFrame(index=coeff.index.get_level_values(1).unique(),
                     columns=years)
units.columns.name = 'Year'

for year in years:
    for indicator in indicators:
        units.loc[indicator, year] = dataYear + 'USD/h'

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
coeff_final.loc[(slice(None), 'COEFFICIENT TrainingHours, in USD (WifOR)'), :]

## adjust unit information
for y in deflator_years:
    for z in forecast_years:
        units[y] = y + 'USD/h'
        units[z] = last_deflator_year + 'USD/h'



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