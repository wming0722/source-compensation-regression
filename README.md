# Source compensation and energy-transition discourse regression

This repository provides the country-level regression and sensitivity-analysis code associated with Supplementary Methods S6 and Table S6. It operates on prepared country-level indicators and scores, not raw AIS, voyage, port-call or news-text records.

## Data availability

Only analytical code, dependency information and an empty input schema are included. Reproducing the study's numerical estimates requires the actual prepared country-level input. No study observations or original licensed records are redistributed here. Access to study data is subject to applicable permissions and licensing conditions. The code does not reconstruct the upstream maritime indicators or media scores from their raw sources.

## Running the analysis

Use a Python environment with the packages listed in `requirements.txt` (the repository's pinned dependency specification).

```sh
python -m pip install -r requirements.txt
python run_regression.py --input country_input.csv --output table_s6.csv --diagnostics-dir diagnostics
```

Provide a prepared CSV following `country_input_template.csv`. The template contains column headers only; it is not an empirical or simulated dataset. The country identifier for Japan should be `Japan` to generate the targeted Japan-exclusion comparison.

| Input column | Meaning |
|---|---|
| `country` | Unique country identifier |
| `original24` | True for membership in the original 24-country input set; False otherwise |
| `stage1_score`, `stage2_score` | Stage-level energy-transition discourse scores |
| `stage1_articles`, `stage2_articles` | Stage-level article totals |
| `source_compensation_pct` | Source compensation in percentage-point units (e.g., 50 means 50%, not 0.5) |
| `renewables_share_total_energy_2024` | Original country mapping for renewable energy share, as a fraction, excluding separately listed hydropower |
| `renewables_share_recovered_mapping_2024` | Same energy indicator after recovering country mappings |
| `pre_blockade_gulf_import_share_pct` | Pre-event Gulf-region source exposure, in percentage-point units |
| `log_gdp_per_capita` | Natural logarithm of GDP per capita (2024 current USD before transformation) |

Leave missing numeric values blank. The script restricts the input to the original country set; actual estimation samples vary with complete-case availability and model specification. Recovery of country mappings does not add countries outside that set.

## Model specification

Absolute score change is the stage 2 score minus the stage 1 score. Relative change divides that difference by the stage 1 score and requires a nonzero baseline.

All regressions use OLS with an intercept. The nested specifications introduce source compensation, renewable energy share, Gulf-region source exposure and log GDP per capita in that order. Nested models use a common complete-case sample across the two outcomes and all four predictors, based on the original energy mapping and article thresholds of at least 5 and 60 in stages 1 and 2, respectively.

The four-predictor absolute-change sensitivity models vary the energy mapping and whether those article thresholds are applied. Every model reports conventional OLS and HC3 heteroskedasticity-robust t-test p-values for source compensation, along with the overall conventional OLS F-test p-value.

The five specifications in Supplementary Table S6 can be selected from the output as follows (the remaining rows document nested-model comparisons):

| Table S6 specification | Outcome | Predictors | Mapping | News threshold |
|---|---|---:|---|---|
| Two-predictor model | relative_score_change | 2 | original | True |
| Original mapping, thresholded | delta_score | 4 | original | True |
| Original mapping, unrestricted | delta_score | 4 | original | False |
| Recovered mapping, thresholded | delta_score | 4 | recovered | True |
| Recovered mapping, unrestricted | delta_score | 4 | recovered | False |

## Outputs and sensitivity analysis

- `table_s6.csv`: nested and sample-sensitivity regressions, including sample size, source-compensation coefficient, OLS and HC3 p-values, R-squared and overall OLS model p-value.
- `diagnostics/coefficients.csv`: all fitted coefficients, conventional and HC3 standard errors, p-values, 95% confidence intervals and variance inflation factors.
- `diagnostics/model_diagnostics.csv`: residual degrees of freedom, adjusted R-squared, Breusch–Pagan LM test and robust overall F-test, in addition to the main summary.
- `diagnostics/influence.csv`: country-level Cook's distance, leverage and externally studentized residuals.
- `diagnostics/leave_one_country_out.csv`: each model refitted after removing one country at a time, with the model specification and other sample rules held fixed.
- `diagnostics/japan_exclusion.csv`: before/after Japan exclusion for the original thresholded and recovered unrestricted four-predictor absolute-change specifications.

Diagnostic outputs are generated locally when `--diagnostics-dir` is supplied. They may contain study-derived information and are not committed to this repository.

## Interpretation

These small-sample regressions are exploratory. HC3 inference and influence diagnostics characterize statistical sensitivity; they do not establish causality or eliminate potential overfitting. No influential observation is automatically removed from a baseline model, and model selection is not based on statistical significance.

## Verification

The analysis code was checked against the prepared study input in a local environment (Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, statsmodels 0.14.6). All five Table S6 specifications and the four Japan-inclusion/exclusion rows matched the reported results at their displayed precision. This check used the study input locally; neither the input nor the generated diagnostic CSVs is published here. The pinned environment in `requirements.txt` is a separate dependency specification.
