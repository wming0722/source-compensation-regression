# Source compensation and energy-transition discourse

Code for Supplementary Table S6, with two accompanying datasets:

- [Figure 3 media discourse data](data/figure3_media_discourse.xlsx)
- [Country source compensation rates (%)](data/country_source_compensation.csv)

```sh
python -m pip install -r requirements.txt
python run_regression.py --input country_input.csv
```

Reproducing Table S6 requires the separate regression input, including covariates and sample flags.
