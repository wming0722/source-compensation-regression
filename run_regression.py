"""Reproduce Table S6 from the prepared country-level regression input."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm


PREDICTORS = [
    'source_compensation_pct', 'renewables_share_total_energy_2024',
    'pre_blockade_gulf_import_share_pct', 'log_gdp_per_capita',
]
OUTCOMES = ['relative_score_change', 'delta_score']


def fit(sample, outcome, predictors):
    model = sm.OLS(sample[outcome], sm.add_constant(sample[predictors], has_constant='add')).fit()
    robust = model.get_robustcov_results(cov_type='HC3', use_t=True)
    index = model.model.exog_names.index(PREDICTORS[0])
    return dict(n=int(model.nobs), coefficient=model.params.iloc[index],
                ols_p=model.pvalues.iloc[index], hc3_p=robust.pvalues[index],
                r_squared=model.rsquared, overall_ols_p=model.f_pvalue)


def table_s6(data):
    data = data.copy()
    data = data.loc[data['original24'].astype(str).str.lower().eq('true')].copy()
    if data.empty or data['country'].isna().any() or data['country'].duplicated().any():
        raise ValueError('Expected one row per country in the original country set.')
    data['delta_score'] = data['stage2_score'] - data['stage1_score']
    data['relative_score_change'] = data['delta_score'] / data['stage1_score'].replace(0, np.nan)
    data.replace([np.inf, -np.inf], np.nan, inplace=True)
    threshold = data['stage1_articles'].ge(5) & data['stage2_articles'].ge(60)
    common = data.loc[threshold].dropna(subset=PREDICTORS + OUTCOMES)
    rows = []
    for outcome in OUTCOMES:
        for count in range(1, 5):
            rows.append(dict(block='nested', outcome=outcome, predictors=count,
                             mapping='original', news_threshold=True,
                             **fit(common, outcome, PREDICTORS[:count])))
    for recovered, keep_threshold in [(False, False), (True, True), (True, False)]:
        sample = data.loc[threshold].copy() if keep_threshold else data.copy()
        if recovered:
            sample[PREDICTORS[1]] = sample['renewables_share_recovered_mapping_2024']
        sample = sample.dropna(subset=PREDICTORS + ['delta_score'])
        rows.append(dict(block='sample_sensitivity', outcome='delta_score', predictors=4,
                         mapping='recovered' if recovered else 'original', news_threshold=keep_threshold,
                         **fit(sample, 'delta_score', PREDICTORS)))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Prepared country-level CSV')
    parser.add_argument('--output', type=Path, default=Path('table_s6.csv'))
    args = parser.parse_args()
    table_s6(pd.read_csv(args.input)).to_csv(args.output, index=False)


if __name__ == '__main__':
    main()
