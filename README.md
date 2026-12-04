# Source compensation and media discourse regression

This repository contains the code for the country-level regressions in Supplementary Table S6. Run with Python 3.12:

```sh
python -m pip install -r requirements.txt
python run_regression.py --input country_input.csv --output table_s6.csv
```

The prepared country-level input is distributed separately, subject to applicable permissions. The repository contains code only. Reproducing the numerical results requires the study input. This script begins with prepared country indicators and scores.

| Input column | Meaning |
|---|---|
| `country` | Unique country identifier |
| `original24` | True for membership in the original 24-country input set |
| `stage1_score`, `stage2_score` | Stage-level media discourse scores |
| `stage1_articles`, `stage2_articles` | Stage-level article totals |
| `source_compensation_pct` | Source compensation in percentage-point units |
| `renewables_share_total_energy_2024` | Original country mapping for the renewable energy share, as a fraction, excluding separately listed hydropower |
| `renewables_share_recovered_mapping_2024` | Same indicator with recovered country mappings |
| `pre_blockade_gulf_import_share_pct` | Pre-event Gulf-region source exposure, in percentage-point units |
| `log_gdp_per_capita` | Natural logarithm of GDP per capita |

Leave missing values blank. Absolute change is stage 2 minus stage 1. Relative change divides this difference by the stage 1 score and requires a nonzero baseline. The nested regressions use the same complete cases across both outcomes and all four predictors, with the original energy mapping and thresholds of at least 5 and 60 articles in stages 1 and 2. Predictors enter in the order shown above. Model estimates use OLS with an intercept and report conventional and HC3 t-test p values for the compensation coefficient alongside the overall OLS F-test p value. The four-predictor absolute-change sensitivity comparisons vary energy mapping and article thresholds. The original-mapping thresholded case is already included in the nested rows.
