# Source compensation and energy-transition discourse regression

Regression and sensitivity-analysis code for Supplementary Methods S6 and Table S6.

## Usage

```sh
python -m pip install -r requirements.txt
python run_regression.py --input country_input.csv --output table_s6.csv --diagnostics-dir diagnostics
```

The script requires a prepared country-level CSV. Required columns are defined in `run_regression.py` (see `NUMERIC`, `country`, and `original24`). Use one row per country, True/False for `original24`, percentage-point units for compensation and Gulf exposure, fractions for renewable-energy shares (excluding separately listed hydropower), and the natural logarithm of GDP per capita. The country identifier for Japan is `Japan`. Leave missing numeric values blank.

## Analysis

OLS models with an intercept examine absolute and relative score changes. Nested models use a common complete-case sample, the original country mapping, and minimum article counts of 5 and 60 in the two stages. Sensitivity models vary country mapping and article-count screening.

The five Table S6 specifications are the two-predictor relative-change model and the four-predictor absolute-change models under the two mappings and two screening conditions. Outputs include OLS and HC3 p-values, model diagnostics, country influence statistics, leave-one-country-out estimates, and Japan-exclusion comparisons. The regressions are exploratory and do not establish causality.

## Data availability

This repository provides analysis code only. Reproducing the reported numerical estimates requires the prepared study input, which is not publicly distributed here. Raw commercial data and study-derived outputs are not included.
