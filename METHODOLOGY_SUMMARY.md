# Methodology Summary

## Overview

This document provides a concise summary of the WifOR Impact Valuation methodology that underlies the Value Factors preparation system. It distills key concepts and approaches from the comprehensive methodology document into an accessible format for users working with the calculation scripts.

**Full Methodology Reference**: `docs/250205_WifOR_ImpactValuation_Methodology.md`

---

## Core Concept: Impact Valuation

### What is Impact Valuation?

Impact valuation translates environmental and social impacts into monetary terms to enable comparison and integration into economic decision-making.

**Basic Formula**:
```
Impact Quantity × Valuation Coefficient = Monetized Impact
```

**Example**:
```
1000 kg CO2 emissions × $0.05/kg CO2 = $50 environmental cost
```

### Value Perspective

The WifOR methodology adopts a **"value to society"** perspective, focusing on how business activities affect society and the environment, rather than how impacts affect business financial performance.

---

## Valuation Framework

### 1. Damage Cost Approach

WifOR primarily uses **damage costs** rather than abatement costs:

- **Damage costs**: Economic value of harm already caused (e.g., health costs from pollution)
- **Abatement costs**: Cost to prevent or reduce impacts (e.g., pollution control equipment)

**Rationale**: Damage costs better represent the true societal burden of negative impacts.

### 2. Geographic Specificity

Coefficients are calculated for **188 countries** to reflect local conditions:

- **Water scarcity**: More valuable in water-stressed regions
- **Health impacts**: Vary with healthcare costs and income levels
- **Ecosystem services**: Depend on local biodiversity and economic context

**Exceptions**: 
- **Greenhouse gases**: Global impact, universal coefficients
- **Marine plastic**: Global ocean pollution, universal coefficients

### 3. Temporal Scope

Coefficients cover multiple time periods:
- **Historical**: 2014-2020 (actual data)
- **Near-term**: 2021-2030 (projections with deflation)
- **Long-term**: 2050, 2100 (scenario-based extrapolations)

---

## Key Methodological Decisions

### Discounting Future Impacts

**Challenge**: How to value impacts that occur in the future?

**WifOR Approach**: Social discount rate of **1.5%**
- Based on the Ramsey equation: SDR = γ + η × g
- Assumes equal value for future generations (ethical choice)
- Conservative approach valuing long-term impacts

**Implications**:
- Impacts 50 years in future retain ~48% of present value
- Emphasizes importance of long-term sustainability

### Valuation of Human Life

**Challenge**: How to assign monetary value to life and health?

**WifOR Approach**: Value of Statistical Life (VSL) method
- Based on **willingness-to-pay** studies
- Adjusted for **income differences** between countries
- Derived Value of Statistical Life Year (VSLY) for non-fatal impacts

**Key Principles**:
- Reflects societal willingness to pay for risk reduction
- Accounts for income disparities across countries
- Transparent about ethical assumptions involved

### Standardization Across Indicators

**Challenge**: Ensuring consistency across different impact types

**WifOR Solutions**:
- Common currency (USD)
- Consistent base years for inflation adjustment
- Standardized geographic and temporal coverage
- Uniform data structure and quality standards

---

## Indicator Categories

### Environmental Indicators (Usually Negative Values)

#### Air Pollution
- **Unit**: USD/kg pollutant
- **Approach**: Health damage costs + environmental damage
- **Key factors**: Population density, baseline health, healthcare costs

#### Greenhouse Gases (GHG)
- **Unit**: USD/kg CO2-equivalent  
- **Approach**: Social Cost of Carbon (SCC)
- **Key factors**: Climate damage scenarios, discount rates, global impacts

#### Water Consumption
- **Unit**: USD/m³
- **Approach**: Economic value of water scarcity
- **Key factors**: Water stress indicators, economic development

#### Water Pollution
- **Unit**: USD/kg pollutant
- **Approach**: Toxicity-weighted damage assessment
- **Key factors**: Human health effects, ecosystem damage

#### Waste Management
- **Unit**: USD/kg waste
- **Approach**: Treatment and disposal costs
- **Key factors**: Waste type (hazardous/non-hazardous), treatment method

#### Land Use
- **Unit**: USD/hectare
- **Approach**: Ecosystem service valuation
- **Key factors**: Biodiversity value, ecosystem functions

### Social Indicators (Mixed Positive/Negative Values)

#### Occupational Health & Safety
- **Unit**: USD/incident
- **Approach**: VSL/VSLY for injuries and illnesses
- **Values**: Negative (representing costs of incidents)

#### Training
- **Unit**: USD/hour
- **Approach**: Productivity gains from human capital development
- **Values**: Positive (representing benefits of skill development)

---

## Data Sources and Quality

### Primary Data Sources

**Environmental Indicators**:
- Academic literature (peer-reviewed studies)
- Government databases (EPA, European Environment Agency)
- International organizations (WHO, UNEP, World Bank)

**Social Indicators**:
- Labor statistics (ILO, national statistical offices)
- Health data (WHO, national health agencies)
- Economic data (OECD, World Bank)

### Quality Assurance

**Data Validation**:
- Multiple source triangulation
- Peer review of methodology
- Sensitivity analysis on key parameters
- Regular updates as new data becomes available

**Uncertainty Handling**:
- Document confidence levels
- Provide uncertainty ranges where possible
- Conservative assumptions when data is limited
- Transparent about limitations

---

## Implementation in Calculation Scripts

### Script Architecture Reflects Methodology

**Consistent Structure**:
1. **Data Loading**: Import source data with validation
2. **Coefficient Calculation**: Apply valuation methodology
3. **Geographic Adjustment**: Apply country-specific factors
4. **Temporal Adjustment**: Inflation adjustment using GDP deflators
5. **Output Formatting**: Standardized structure across indicators

### Methodological Parameters in Code

**Discount Rates**: Implemented in GHG calculations
```python
# Social discount rates reflecting methodology
DISCOUNT_RATES = [0.014, 0.015, 0.025, 0.030]
```

**Geographic Coverage**: All scripts use same country definitions
```python
# Load standard country definitions
countries = pd.read_hdf('Model_definitions_owntable.h5', 'countries')
```

**Temporal Scope**: Consistent year ranges across indicators
```python
# Standard year coverage
HISTORICAL_YEARS = range(2014, 2021)
PROJECTION_YEARS = range(2021, 2031)
SCENARIO_YEARS = [2050, 2100]
```

### Quality Controls in Implementation

**Validation Checks**:
- Input data completeness verification
- Range validation for coefficients
- Sign validation (positive/negative as expected)
- Cross-indicator consistency checks

**Documentation**: Each script includes:
- Methodology reference
- Data source documentation
- Key assumption listing
- Quality assessment notes

---

## Interpretation Guidelines

### Understanding Coefficient Signs

**Negative Coefficients** (Environmental costs):
- Represent damages or costs to society
- Higher absolute values = greater environmental harm
- Use for cost-benefit analysis as negative impacts

**Positive Coefficients** (Social benefits):
- Represent value creation for society
- Higher values = greater social benefit
- Use for cost-benefit analysis as positive impacts

### Appropriate Applications

**Recommended Uses**:
- ✅ Corporate impact assessment
- ✅ Supply chain impact evaluation
- ✅ Product lifecycle assessment
- ✅ Investment decision support
- ✅ Policy impact analysis

**Use with Caution**:
- ⚠️ Legal damage calculations
- ⚠️ Insurance pricing
- ⚠️ Individual compensation
- ⚠️ Cross-country detailed comparisons

### Limitations and Uncertainties

**Inherent Limitations**:
- Ethical judgments embedded in methodology
- Data gaps for some regions/indicators
- Methodological uncertainties in damage assessment
- Evolving science underlying impact pathways

**Uncertainty Sources**:
- Dose-response relationships
- Economic valuation parameters
- Future scenario projections
- Cross-cultural value differences

---

## Methodology Updates and Evolution

### Continuous Improvement

**Regular Updates**:
- Annual review of key parameters
- Integration of new scientific evidence
- Expansion to additional indicators
- Improvement of geographic coverage

**Version Control**:
- Clear documentation of methodology changes
- Backward compatibility considerations
- Impact assessment of modifications
- Stakeholder consultation for major changes

### Future Developments

**Planned Enhancements**:
- Enhanced uncertainty quantification
- Dynamic impact relationships
- Improved regional specificity
- Integration with emerging standards

**Research Areas**:
- Biodiversity impact pathways
- Social impact measurement
- Ecosystem service valuation
- Cross-indicator interaction effects

---

## Links to Code Implementation

### Configuration Mapping

The methodology parameters are implemented through the configuration system:

```yaml
# Methodology parameters in config.yaml
parameters:
  default_data_year: "2020"          # Base year for valuations
  year_range:
    start: 2014                       # Historical coverage
    end: 2030                        # Projection limit  
    future_years: [2050, 2100]      # Scenario years
    
scripts:
  ghg:
    unit_conversion: 1000            # $/t to $/kg conversion
    discount_rates: [0.014, 0.025, 0.030]  # Social discount rates
```

### Script-Methodology Correspondence

| Script | Methodology Section | Key Implementation |
|--------|-------------------|------------------|
| `020_*_prepare_GHG_my.py` | 4.1.3 Greenhouse Gases | Social Cost of Carbon with discount rates |
| `014_*_prepare_Training_my.py` | 4.2.2 Training | Human capital productivity approach |
| `015_*_prepare_OHS_my.py` | 4.2.4 Occupational Health | VSL/VSLY methodology |
| `008_*_prepare_AirPollution_my.py` | 4.1.1 Air Pollution | Health damage assessment |
| `009_*_prepare_WaterConsumption_my.py` | 4.1.8 Water Consumption | Scarcity-based valuation |

### Validation Against Methodology

Each script includes validation checks that ensure implementation matches methodology:
- Coefficient sign validation
- Unit consistency checks
- Geographic coverage verification
- Temporal scope compliance

---

## Ethical Considerations

### Transparent Value Judgments

The methodology explicitly acknowledges ethical dimensions:

**Intergenerational Equity**: Equal weighting of future generations through low discount rates

**Global Equity**: Country-specific adjustments while maintaining methodological consistency  

**Human Life Valuation**: Transparent use of VSL approach with income adjustments

### Stakeholder Engagement

**Consultation Process**:
- Academic peer review
- Industry stakeholder feedback
- Policy maker input
- Civil society perspectives

**Continuous Dialog**:
- Regular methodology workshops
- Publication of methodology changes
- Response to stakeholder concerns
- Integration of external research

---

## Conclusion

The WifOR Impact Valuation methodology provides a systematic, transparent approach to monetizing environmental and social impacts. While acknowledging inherent uncertainties and ethical considerations, it offers a practical framework for incorporating sustainability considerations into economic decision-making.

**Key Strengths**:
- Scientific rigor in damage cost assessment
- Comprehensive geographic and temporal coverage
- Transparent documentation of assumptions
- Regular updates reflecting latest research

**Key Limitations**:
- Inherent uncertainties in complex impact pathways
- Ethical judgments embedded in parameters
- Data quality variations across regions
- Evolving scientific understanding

**Best Practice for Users**:
- Understand methodology assumptions
- Consider uncertainty ranges
- Use for relative comparisons rather than absolute values
- Supplement with qualitative impact assessment
- Stay informed about methodology updates

For detailed methodology information, consult the full documentation: `docs/250205_WifOR_ImpactValuation_Methodology.md`