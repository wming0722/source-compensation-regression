"""Country-level regression and sensitivity analysis for Supplementary Table S6."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor

PREDICTORS = [
    'source_compensation_pct', 'renewables_share_total_energy_2024',
    'pre_blockade_gulf_import_share_pct', 'log_gdp_per_capita',
]
OUTCOMES = ['relative_score_change', 'delta_score']
RECOVERED = 'renewables_share_recovered_mapping_2024'
NUMERIC = ['stage1_score', 'stage2_score', 'stage1_articles', 'stage2_articles',
           *PREDICTORS, RECOVERED]


def prepare(data):
    data = data.copy()
    missing = set(['country', 'original24', *NUMERIC]) - set(data.columns)
    if missing:
        raise ValueError(f'Missing input columns: {sorted(missing)}')
    membership = data['original24'].astype(str).str.strip().str.lower()
    if not membership.isin(['true', 'false']).all():
        raise ValueError('original24 must contain True or False for every row.')
    data = data.loc[membership.eq('true')].copy()
    data['country'] = data['country'].astype('string').str.strip()
    if (data.empty or data['country'].isna().any() or data['country'].eq('').any()
            or data['country'].duplicated().any()):
        raise ValueError('Expected one row per country in the original country set.')
    for col in NUMERIC:
        data[col] = pd.to_numeric(data[col], errors='raise')
    data.replace([np.inf, -np.inf], np.nan, inplace=True)
    data['delta_score'] = data['stage2_score'] - data['stage1_score']
    data['relative_score_change'] = data['delta_score'] / data['stage1_score'].replace(0, np.nan)
    data.replace([np.inf, -np.inf], np.nan, inplace=True)
    return data


def iter_models(data):
    data = prepare(data)
    threshold = data['stage1_articles'].ge(5) & data['stage2_articles'].ge(60)
    common = data.loc[threshold].dropna(subset=PREDICTORS + OUTCOMES)
    for outcome in OUTCOMES:
        for count in range(1, 5):
            meta = dict(block='nested', outcome=outcome, predictors=count,
                        mapping='original', news_threshold=True)
            yield meta, common, PREDICTORS[:count]
    for recovered, keep_threshold in [(False, False), (True, True), (True, False)]:
        sample = data.loc[threshold].copy() if keep_threshold else data.copy()
        if recovered:
            sample[PREDICTORS[1]] = sample[RECOVERED]
        sample = sample.dropna(subset=PREDICTORS + ['delta_score'])
        meta = dict(block='sample_sensitivity', outcome='delta_score', predictors=4,
                    mapping='recovered' if recovered else 'original', news_threshold=keep_threshold)
        yield meta, sample, PREDICTORS


def fit_model(sample, outcome, predictors):
    x = sm.add_constant(sample[predictors], has_constant='add')
    if len(sample) <= x.shape[1] or np.linalg.matrix_rank(x.to_numpy()) < x.shape[1]:
        raise ValueError('Insufficient residual degrees of freedom or rank-deficient design.')
    model = sm.OLS(sample[outcome], x).fit()
    robust = model.get_robustcov_results(cov_type='HC3', use_t=True)
    return model, robust


def summarize(model, robust):
    index = model.model.exog_names.index(PREDICTORS[0])
    return dict(n=int(model.nobs), coefficient=model.params.iloc[index],
                ols_p=model.pvalues.iloc[index], hc3_p=robust.pvalues[index],
                r_squared=model.rsquared, overall_ols_p=model.f_pvalue)


def fit(sample, outcome, predictors):
    return summarize(*fit_model(sample, outcome, predictors))


def table_s6(data):
    return pd.DataFrame([dict(meta, **fit(sample, meta['outcome'], predictors))
                         for meta, sample, predictors in iter_models(data)])


def write_diagnostics(data, output_dir):
    """Export model diagnostics and leave-one-country-out results; do not change model samples."""
    output_dir.mkdir(parents=True, exist_ok=True)
    coefficients, models, influence, loo, japan = [], [], [], [], []
    for meta, sample, predictors in iter_models(data):
        outcome = meta['outcome']
        model, robust = fit_model(sample, outcome, predictors)
        full = summarize(model, robust)
        ols_ci = model.conf_int().to_numpy()
        hc3_ci = robust.conf_int()
        for i, name in enumerate(model.model.exog_names):
            coefficients.append(dict(meta, term=name, estimate=model.params.iloc[i],
                ols_se=model.bse.iloc[i], ols_p=model.pvalues.iloc[i],
                ols_ci_low=ols_ci[i, 0], ols_ci_high=ols_ci[i, 1],
                hc3_se=robust.bse[i], hc3_p=robust.pvalues[i],
                hc3_ci_low=hc3_ci[i, 0], hc3_ci_high=hc3_ci[i, 1],
                vif=variance_inflation_factor(model.model.exog, i) if name != 'const' else np.nan))
        models.append(dict(meta, **full, df_resid=int(model.df_resid),
            adjusted_r_squared=model.rsquared_adj,
            breusch_pagan_lm_p=het_breuschpagan(model.resid, model.model.exog)[1],
            hc3_overall_f_p=float(robust.f_pvalue)))
        inf = model.get_influence()
        for idx, country in enumerate(sample['country']):
            influence.append(dict(meta, country=country, cooks_d=inf.cooks_distance[0][idx],
                leverage=inf.hat_matrix_diag[idx], studentized_residual=inf.resid_studentized_external[idx]))
            reduced = sample.loc[sample['country'].ne(country)]
            try:
                reduced_summary = fit(reduced, outcome, predictors)
            except ValueError as exc:
                loo.append(dict(meta, excluded_country=country, n=len(reduced), status=str(exc)))
                continue
            loo.append(dict(meta, excluded_country=country, **reduced_summary, status='ok'))
            is_target = (outcome == 'delta_score' and meta['predictors'] == 4 and
                ((meta['mapping'] == 'original' and meta['news_threshold']) or
                 (meta['mapping'] == 'recovered' and not meta['news_threshold'])))
            if country.casefold() == 'japan' and is_target:
                japan.append(dict(meta, sample='including Japan', **full))
                japan.append(dict(meta, sample='excluding Japan', **reduced_summary))
    for name, rows in [('coefficients', coefficients), ('model_diagnostics', models),
                       ('influence', influence), ('leave_one_country_out', loo),
                       ('japan_exclusion', japan)]:
        pd.DataFrame(rows).to_csv(output_dir / f'{name}.csv', index=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Prepared country-level CSV')
    parser.add_argument('--output', type=Path, default=Path('table_s6.csv'))
    parser.add_argument('--diagnostics-dir', type=Path, help='Optional directory for detailed diagnostic CSVs')
    args = parser.parse_args()
    data = pd.read_csv(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    table_s6(data).to_csv(args.output, index=False)
    if args.diagnostics_dir is not None:
        write_diagnostics(data, args.diagnostics_dir)


if __name__ == '__main__':
    main()
