# User Guide

**Author**: Dimitrij Euler (assisted by Claude)
**Based on**: WifOR Institute
**Last Updated**: 2026-01-01

## Overview

This guide is designed for non-technical users who need to work with the WifOR Value Factors system. It provides step-by-step instructions for running calculations, interpreting results, and troubleshooting common issues without requiring programming knowledge.

---

## Getting Started

### What is WifOR Value Factors?

The WifOR Value Factors system calculates monetary values for environmental and social impacts. It takes raw data about pollution, resource use, and social conditions and converts them into dollar amounts that can be used in economic analyses.

**Key Concepts**:
- **Environmental Indicators**: Air pollution, water use, greenhouse gases, waste, land use
- **Social Indicators**: Worker training, occupational health and safety
- **Coefficients**: Dollar values per unit of impact (e.g., $0.50 per kg of CO2)
- **Inflation Adjustment**: Values are updated to reflect current dollars

### What Do These Dollar Values Represent?

**Important:** The dollar values you calculate represent **damage or value to society as a whole**, not costs to your company or legal liabilities.

#### Think of it This Way:

**When you see "$200 per ton of CO2":**
- ✅ This is the total harm to society from climate change (crop losses, flood damages, health impacts worldwide)
- ❌ This is NOT what your company pays in carbon taxes or fines
- ❌ This is NOT what you might owe in a lawsuit

**When you see "$5,000 per ton of PM2.5 (air pollution)":**
- ✅ This is society's total health burden (hospital visits, asthma cases, premature deaths in the affected region)
- ❌ This is NOT the fine your company pays for air quality violations
- ❌ This is NOT damages paid to specific neighbors who sue

**When you see "+$25 per hour of training" (positive value):**
- ✅ This is the value to society from a more skilled workforce (innovation, productivity, economic growth)
- ❌ This is NOT your training budget cost
- ❌ This is NOT your company's return on investment

#### Why Use Societal Values?

These values help you:
1. **Understand Your True Impact**: See the full picture of how your operations affect people and planet
2. **Make Better Decisions**: Prioritize improvements that reduce the most harm to society
3. **Report Transparently**: Communicate your impact materiality under CSRD/ESRS standards
4. **Invest Responsibly**: Guide investment decisions toward lower-impact activities

#### What These Values Are NOT Used For:

- ❌ Calculating legal liability reserves
- ❌ Estimating lawsuit damages
- ❌ Determining regulatory fines or penalties
- ❌ Financial accounting provisions

**Bottom Line:** You're calculating the cost/benefit to society, which helps with strategic planning and impact reporting—not financial risk management or legal compliance budgeting.

### What You'll Need

Before starting, ensure you have:
- ✅ Python installed on your computer
- ✅ Access to the WifOR Value Factors folder
- ✅ Input data files (Excel spreadsheets)
- ✅ Basic familiarity with file folders and command line

---

## Quick Start Guide

### Step 1: Set Up Your Environment

#### For Windows Users:
1. **Open Command Prompt**
   - Press `Windows Key + R`
   - Type `cmd` and press Enter

2. **Navigate to the Project Folder**
   ```cmd
   cd "C:\path\to\WifOR-Value-Factors"
   ```

3. **Verify Setup**
   ```cmd
   python --version
   dir
   ```
   You should see the project files listed.

#### For Mac Users:
1. **Open Terminal**
   - Press `Cmd + Space`, type "Terminal", press Enter

2. **Navigate to Project Folder**
   ```bash
   cd /path/to/WifOR-Value-Factors
   ```

3. **Verify Setup**
   ```bash
   python3 --version
   ls
   ```

### Step 2: Check Your Data

Before running calculations, verify your input data:

1. **Look in the `input_data` folder**
   - Check that all required Excel files are present
   - Verify file names match those in the configuration

2. **Common Input Files**:
   - `220509_Waste figures merged_update.xlsx`
   - `220707_Air pollution_update.xlsx`
   - `220511_Water consumption_update.xlsx`
   - And others (see complete list below)

### Step 3: Run Your First Calculation

Let's start with waste coefficients as an example:

```cmd
python 007_241001_prepare_Waste_my.py
```

**What happens next**:
1. The script loads data from Excel files
2. Calculations are performed automatically  
3. Results are saved to the `output` folder
4. You'll see progress messages in the terminal

**Expected Output**:
```
Loading input data...
Processing waste coefficients...
Applying inflation adjustments...
Saving results...
Processing complete!
```

### Step 4: Check Your Results

After running, you'll find new files in the `output` folder:
- **Excel file**: `2024-XX-XX_coefficients_Waste.xlsx` (human-readable)
- **HDF5 file**: `2024-XX-XX_formatted_MonWaste_my.h5` (for computer processing)

**Open the Excel file** to see your results in a familiar format.

---

## Understanding Your Results

### Reading the Output Excel File

When you open the results Excel file, you'll see multiple sheets:

#### 1. "Coefficients" Sheet
This is the main data with your calculated values.

**Structure**:
```
         | Germany | Germany | United States | United States
         | Agriculture | Manufacturing | Agriculture | Manufacturing
---------|-------------|---------------|---------------|---------------
2020     | -0.45      | -0.52        | -0.41        | -0.48
2021     | -0.47      | -0.54        | -0.43        | -0.50
2022     | -0.48      | -0.56        | -0.44        | -0.52
```

**How to Read This**:
- **Rows**: Years (2014-2030, plus 2050, 2100)
- **Columns**: Country and economic sector combinations
- **Values**: Dollar cost per unit of impact

**Negative Values**: Environmental impacts show negative values because they represent costs or damages.

#### 2. "Units" Sheet
Explains what the numbers mean:
- **Variable Name**: Full description of the impact
- **Unit**: Physical measurement (kg, m³, hours, etc.)
- **Currency**: Always USD (US Dollars)
- **Base Year**: Year for price level

### Interpreting Different Indicators

#### Environmental Indicators (Usually Negative)

**Waste Management**:
- Values: Negative (costs)
- Units: USD per kilogram
- Meaning: Cost of properly managing each kg of waste

**Air Pollution**:
- Values: Negative (damages)  
- Units: USD per kilogram of pollutant
- Meaning: Health and environmental damage per kg of emissions

**Greenhouse Gases**:
- Values: Negative (climate damages)
- Units: USD per kilogram of CO2-equivalent
- Meaning: Social cost of each kg of greenhouse gas

#### Social Indicators (Can Be Positive)

**Training**:
- Values: Positive (benefits)
- Units: USD per hour
- Meaning: Economic value created by each hour of training

**Occupational Health & Safety**:
- Values: Negative (costs of incidents)
- Units: USD per incident
- Meaning: Economic cost of workplace injuries or illnesses

---

## Running All Indicators

### Complete Calculation Workflow

To calculate all indicators in the correct order:

#### Method 1: Run Individual Scripts
```cmd
python 007_241001_prepare_Waste_my.py
python 008_241001_prepare_AirPollution_my.py  
python 009_241001_prepare_WaterConsumption_my.py
python 010_241001_prepare_LandUse_my.py
python 013_241014_prepare_WaterPol_my.py
python 014_241016_prepare_Training_my.py
python 015_241016_prepare_OHS_my.py
python 020_241024_prepare_GHG_my.py
```

#### Method 2: Batch Processing (Advanced)
Create a simple batch file to run everything:

**For Windows (create `run_all.bat`)**:
```batch
@echo off
echo Starting WifOR Value Factors calculation...

python 007_241001_prepare_Waste_my.py
if errorlevel 1 goto error

python 008_241001_prepare_AirPollution_my.py  
if errorlevel 1 goto error

python 009_241001_prepare_WaterConsumption_my.py
if errorlevel 1 goto error

python 010_241001_prepare_LandUse_my.py
if errorlevel 1 goto error

python 013_241014_prepare_WaterPol_my.py
if errorlevel 1 goto error

python 014_241016_prepare_Training_my.py
if errorlevel 1 goto error

python 015_241016_prepare_OHS_my.py
if errorlevel 1 goto error

python 020_241024_prepare_GHG_my.py
if errorlevel 1 goto error

echo All calculations completed successfully!
goto end

:error
echo Error occurred during calculation. Please check the output above.

:end
pause
```

**For Mac/Linux (create `run_all.sh`)**:
```bash
#!/bin/bash
echo "Starting WifOR Value Factors calculation..."

python3 007_241001_prepare_Waste_my.py && \
python3 008_241001_prepare_AirPollution_my.py && \
python3 009_241001_prepare_WaterConsumption_my.py && \
python3 010_241001_prepare_LandUse_my.py && \
python3 013_241014_prepare_WaterPol_my.py && \
python3 014_241016_prepare_Training_my.py && \
python3 015_241016_prepare_OHS_my.py && \
python3 020_241024_prepare_GHG_my.py

echo "All calculations completed successfully!"
```

### Estimated Processing Time
- **Individual script**: 1-5 minutes each
- **All scripts**: 15-30 minutes total
- **Factors affecting speed**: Computer performance, data size, complexity of calculations

---

## Common Tasks

### Updating Input Data

When you receive new data files:

1. **Backup Current Data**
   ```cmd
   mkdir backup_data
   copy input_data\*.* backup_data\
   ```

2. **Replace Data Files**
   - Copy new Excel files to the `input_data` folder
   - Ensure file names match exactly (case-sensitive on Mac/Linux)

3. **Verify File Contents**
   - Open new files in Excel
   - Check that column names and structure are consistent
   - Look for any obvious data quality issues

4. **Test Run**
   ```cmd
   python 007_241001_prepare_Waste_my.py
   ```
   If successful, proceed with other indicators.

### Changing Calculation Years

To calculate coefficients for different years:

1. **Open `config.yaml` in a text editor**
   ```yaml
   parameters:
     year_range:
       start: 2015    # Change this
       end: 2035      # Change this  
       future_years: [2050, 2100]  # Modify as needed
   ```

2. **Save the file**

3. **Re-run calculations**
   ```cmd
   python 007_241001_prepare_Waste_my.py
   ```

### Checking Calculation Status

To see what's been calculated recently:

1. **Look at output folder timestamps**
   ```cmd
   dir output /od
   ```

2. **Check log files** (if available)

3. **Compare file dates** with your data update dates

---

## Troubleshooting Guide

### Common Error Messages

#### "File not found" Errors
```
FileNotFoundError: No such file or directory: 'input_data/waste_data.xlsx'
```

**Solutions**:
1. **Check file location**
   ```cmd
   dir input_data
   ```

2. **Verify file name** (exact spelling and case)

3. **Check current directory**
   ```cmd
   cd
   ```
   Make sure you're in the WifOR-Value-Factors folder.

4. **Update configuration** if files are in different locations

#### "Permission denied" Errors
```
PermissionError: Permission denied: 'output/results.xlsx'
```

**Solutions**:
1. **Close Excel files** that might be open
2. **Check folder permissions** (especially on shared drives)
3. **Run as administrator** (Windows) or use `sudo` (Mac/Linux) if needed

#### "Module not found" Errors
```
ModuleNotFoundError: No module named 'pandas'
```

**Solutions**:
1. **Install missing packages**
   ```cmd
   pip install pandas numpy openpyxl
   ```

2. **Use requirements file**
   ```cmd
   pip install -r requirements.txt
   ```

### Data Quality Issues

#### Unexpected Results
**If coefficients seem too high/low or wrong sign**:

1. **Check input data**
   - Open source Excel files
   - Look for obvious errors (missing decimals, wrong units)
   - Compare with previous versions

2. **Verify inflation data**
   - Check that deflator file is up-to-date
   - Ensure base years are consistent

3. **Review calculation methodology**
   - Consult methodology documentation
   - Compare with previous results

#### Missing Countries or Sectors
**If some countries/sectors are missing from results**:

1. **Check model definitions**
   - Verify `Model_definitions_owntable.h5` is current
   - Ensure all required countries/sectors are included

2. **Review input data coverage**
   - Some indicators may not have data for all regions
   - Check source data completeness

### Performance Issues

#### Slow Processing
**If scripts take very long to run**:

1. **Check available memory**
   - Close other applications
   - Monitor system resources

2. **Use smaller year ranges** for testing
   ```yaml
   parameters:
     year_range:
       start: 2020
       end: 2022  # Smaller range for testing
   ```

3. **Process indicators individually** instead of all at once

#### Computer Freezing
**If your computer becomes unresponsive**:

1. **Reduce data size** by processing fewer years or regions
2. **Add more RAM** if frequently running large calculations
3. **Use a more powerful computer** for regular production runs

---

## Understanding the Configuration

### Basic Configuration Changes

The `config.yaml` file controls how calculations work. Here are the most common changes you might need:

#### Changing File Paths
If your data files are in different locations:

```yaml
data_paths:
  waste_data: "C:/MyData/WasteData.xlsx"          # Windows absolute path
  air_pollution_data: "/Users/name/Data/Air.xlsx" # Mac absolute path
```

#### Changing Years
To calculate for different time periods:

```yaml
parameters:
  year_range:
    start: 2018         # First year
    end: 2025          # Last year
    future_years: [2040, 2060]  # Additional projections
```

#### Changing Output Settings
To control output format:

```yaml
parameters:
  output:
    date_prefix: true       # Include date in filenames  
    excel_freeze_panes: true # Make Excel files easier to read
```

### Configuration Safety Tips

1. **Always backup** `config.yaml` before making changes
2. **Make small changes** one at a time
3. **Test with one script** before running all calculations
4. **Use a text editor**, not Word or other word processors
5. **Watch indentation** - YAML is sensitive to spacing

---

## Quality Assurance

### Checking Your Results

After running calculations, perform these quality checks:

#### 1. File Output Check
- ✅ Both Excel and HDF5 files created
- ✅ File sizes reasonable (not 0 bytes or extremely large)
- ✅ Timestamps show recent creation

#### 2. Data Range Check
```
Open Excel output and verify:
✅ All expected years present (2014-2030, 2050, 2100)
✅ All expected countries included  
✅ All economic sectors covered
✅ No obviously wrong values (like $1,000,000 per kg)
```

#### 3. Sign Check
```
Environmental indicators should be negative:
✅ Waste coefficients: negative
✅ Air pollution: negative  
✅ GHG emissions: negative
✅ Water consumption: negative

Social indicators vary:
✅ Training: positive (beneficial)
✅ Occupational health incidents: negative (costly)
```

#### 4. Trend Check
Values should change gradually over time:
- ✅ Inflation adjustments cause gradual increases
- ✅ No sudden jumps between consecutive years
- ✅ Future years (2050, 2100) reasonably extrapolated

### Data Validation Checklist

Before using results for analysis:

```markdown
□ Input data files are the most current version
□ All required input files were successfully loaded
□ No error messages during calculation
□ Output files contain expected data structure
□ Coefficient values are within reasonable ranges
□ Units are correctly specified in output
□ Inflation adjustments applied consistently
□ Results comparable to previous calculations (if applicable)
```

---

## Working with Results

### Exporting Data for Analysis

#### For Use in Excel Analysis
1. Open the Excel output file (e.g., `2024-01-15_coefficients_Waste.xlsx`)
2. Copy the data you need
3. Paste into your analysis spreadsheet
4. Remember to include units and metadata

#### For Use in Other Software
```
HDF5 files can be read by:
- Python (pandas, numpy)
- R (rhdf5 package)
- MATLAB (h5read function)
- Stata (import excel command for Excel outputs)
```

#### Creating Summary Reports
1. **Copy key coefficients** to a summary spreadsheet
2. **Include metadata**: units, base year, source
3. **Add explanatory notes** about methodology
4. **Document any assumptions** or limitations

### Common Analysis Uses

#### Environmental Impact Assessment
Use coefficients to value environmental impacts:
```
Example: Factory emits 1000 kg CO2 per year
GHG coefficient: -$0.05 per kg CO2
Environmental cost: 1000 × (-$0.05) = -$50 per year
```

#### Social Impact Valuation
Use coefficients for social benefit analysis:
```
Example: Training program provides 100 hours training
Training coefficient: +$25 per hour
Social benefit: 100 × $25 = +$2,500
```

#### Cost-Benefit Analysis
Compare environmental costs with social benefits:
```
Environmental costs: -$50,000 (negative = cost)
Social benefits: +$30,000 (positive = benefit)
Net impact: -$50,000 + $30,000 = -$20,000 (net cost)
```

---

## Getting Help

### Self-Help Resources

1. **Check this User Guide** for common issues
2. **Review error messages** carefully - they often explain the problem
3. **Look at example files** to understand expected formats
4. **Compare with previous successful runs**

### Documentation Resources

- **README.md**: Overview and quick reference
- **API_DOCUMENTATION.md**: Technical details (for advanced users)
- **DATA_DICTIONARY.md**: Input/output file specifications
- **CONFIGURATION.md**: Configuration file details

### When to Ask for Help

Contact technical support when:
- ❌ Error messages are unclear or persistent
- ❌ Results seem completely wrong or unreasonable
- ❌ You need to add new indicators or countries
- ❌ You need custom modifications to calculations
- ❌ Performance issues persist after trying optimization

### How to Ask for Help Effectively

Include this information in your help request:

1. **What you were trying to do**
   - "I was running the waste coefficient calculation"

2. **What happened**
   - "The script stopped with an error message"

3. **Error messages** (copy and paste exactly)
   ```
   FileNotFoundError: No such file or directory: 'input_data/waste.xlsx'
   ```

4. **Your environment**
   - Operating system (Windows, Mac, Linux)
   - Python version
   - Whether this worked before

5. **What you tried**
   - "I checked that the file exists and tried running as administrator"

This helps technical staff resolve issues quickly and effectively.

---

## Appendices

### A. Complete File List

#### Required Input Data Files
```
input_data/
├── 220509_Waste figures merged_update.xlsx
├── 220707_Air pollution_update.xlsx  
├── 220511_Water consumption_update.xlsx
├── 230317_Landuse_update_ZK.xlsx
├── 230324_WaterPollution_Mon_Coef_Final_DC.xlsx
├── 220529_training_value_per_hour_bysector.h5
├── 220616_monetization_value_per_incident_NEW.xlsx
├── 20241022_scc_nordhaus.h5
├── 241001_worldbank_deflator.h5
└── Model_definitions_owntable.h5
```

#### Generated Output Files
```
output/
├── YYYY-MM-DD_coefficients_Waste.xlsx
├── YYYY-MM-DD_coefficients_AirPollution.xlsx
├── YYYY-MM-DD_coefficients_WaterConsumption.xlsx
├── YYYY-MM-DD_coefficients_LandUse.xlsx
├── YYYY-MM-DD_coefficients_WaterPol.xlsx
├── YYYY-MM-DD_coefficients_Training.xlsx
├── YYYY-MM-DD_coefficients_OHS.xlsx
└── YYYY-MM-DD_coefficients_GHG.xlsx
```

### B. Quick Reference Commands

#### Windows Command Prompt
```cmd
# Navigate to project
cd "C:\path\to\WifOR-Value-Factors"

# List files  
dir

# Run calculation
python script_name.py

# Check Python version
python --version
```

#### Mac Terminal
```bash
# Navigate to project
cd /path/to/WifOR-Value-Factors

# List files
ls

# Run calculation  
python3 script_name.py

# Check Python version
python3 --version
```

### C. File Size Guidelines

#### Expected Input File Sizes
- Excel files: 1-50 MB typically
- HDF5 files: 10-100 MB typically  
- Configuration: < 1 MB

#### Expected Output File Sizes
- Excel outputs: 5-20 MB typically
- HDF5 outputs: 1-10 MB typically

**Note**: Sizes vary based on number of countries, sectors, and years calculated.

### D. Backup Procedures

#### Before Making Changes
```cmd
# Create backup folder
mkdir backup_YYYY-MM-DD

# Copy important files
copy config.yaml backup_YYYY-MM-DD\
copy input_data\*.* backup_YYYY-MM-DD\input_data\
```

#### Regular Backup Schedule
- **Weekly**: Backup input data and configuration
- **Before major updates**: Full project backup
- **After successful runs**: Backup output files