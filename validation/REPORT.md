# Reproduction audit

Checked 2026-12-25 using Python 3.12 and the pinned dependency versions in `requirements.txt`. Model tests used one BLAS/OpenMP thread for numerical consistency.

## Input checks

- 26,135 county monitoring records across 21 source files; all in Suffolk County, Massachusetts.
- 2,556 dates, Jan 1, 2013–Dec 31, 2019, unique and chronological.
- Observed missing dates: PM2.5 14, temperature 1, relative humidity 1. Observations and instrument/site aggregates were reproduced to CSV rounding precision.
- Annual counts transcribed from the supplied table; annual totals sum to 46,267 across the benchmark period.
- Both archived scenario CSVs contain 2,556 rows and 29 original fields; their bytes were retained.
- Regenerated daily integer counts match every archived count in both scenarios. Regenerated numeric fields agree at relative tolerance 1e-7 and absolute tolerance 1e-9; largest absolute difference in any field is 1.00e-8. Annual probability sums and expected count identities satisfy numerical tolerance.

## Numerical results

The default analysis run, from the archived synthetic inputs, reproduces all nine archived result tables. Row order, categories, and dimensions agree. The largest absolute numeric differences are below.

| Table | Rows | Maximum absolute difference (archived input) | Maximum absolute difference (regenerated input) |
|---|---:|---:|---:|
| aggregated_daily_forecasts | 64 | 3.55e-14 | 1.087e-2 |
| daily_predictions | 23,360 | 1.42e-14 | 1.533e-3 |
| latent_metrics | 48 | 1.78e-15 | 8.550e-4 |
| model_metrics | 108 | 8.88e-16 | 3.574e-4 |
| monte_carlo_runs | 600 | 0 | 2.549e-11 |
| monte_carlo_summary | 12 | 0 | 2.601e-12 |
| oracle | 4 | 0 | 3.829e-11 |
| paired_bootstrap | 24 | 4.44e-16 | 9.945e-5 |
| period_ahead_metrics | 12 | 0 | 4.856e-10 |

The independent raw-data run agrees on all realized case counts and the simulation design, but tiny floating-point differences in the CSV inputs affect numerical convergence of some fits, particularly the full-feature Poisson model in the PM-only scenario. The maximum deviation in a daily prediction is 0.00154 cases; in aggregated monthly metrics it is 0.0109. For exact reproduction of the publication result tables, use the archived synthetic inputs as the default. The validator's optional result comparison is intended for that run, not raw-regenerated inputs. These checks do not establish clinical accuracy or epidemiological validity.

The original figure kit's earlier audit against the rounded overview is retained as `original_overview_vs_figure_rerun.csv`; it is distinct from the current numerical verification.

## Figures

- All 87 original supplementary PNGs are byte-identical to the submitted originals. The filenames were standardized to S01–S87, and the manifest preserves each original path.
- All 12 publication files (four figures in PDF, PNG, SVG) are byte-identical to the supplied four-figure kit.
- The supplementary pipeline produced 82 data-generated panels plus 5 legacy plots from the model-analysis script, with the expected 87 filenames. The publication pipeline produced the four figures in all three formats.
- All 182 original and regenerated PNGs opened and passed image integrity checks; all 8 PDFs opened as single-page files, and all 8 SVGs parsed as XML. Regenerated figure file bytes may vary with plotting libraries or metadata.

## Outstanding provenance check

The source screenshot corroborates the annual counts, but its full clinical endpoint heading is absent. Verify the original release, selection and data-specific terms before publication. The archive does not reproduce the screenshot itself. EPA AQS reuse permission is documented separately in `documentation/DATA_SOURCES.md`.
