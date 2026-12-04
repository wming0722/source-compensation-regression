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

Table S6 reports eight nested models and three additional sample-sensitivity comparisons. Outputs include OLS and HC3 p-values, model diagnostics, country influence statistics, leave-one-country-out estimates, and Japan-exclusion comparisons. The regressions are exploratory and do not establish causality.

## Data availability

- `data/figure3_media_discourse.xlsx` contains stage-level article counts and media discourse scores for the 24 countries and regions plotted in Figure 3. The country coverage differs from the regression input.
- `data/country_source_compensation.csv` reports country-level source compensation rates in percent from the audited historical-baseline analysis. It contains 33 entries, of which 32 have a defined rate. A blank rate is undefined or unavailable.

The Table S6 script requires a prepared country-level input with additional covariates and sample flags. The two datasets here do not constitute that complete input. Raw commercial maritime records and full article texts are not included.
