# Environmental Risk and the Stochastic Limits of Asthma Forecastability

Suffolk County, Massachusetts, 2013–2019.

**Mock package:** for internal layout and content review only; not the final public deposit.

This repository contains the data, analysis, and figures for a controlled simulation study of asthma forecastability. Historical environmental observations and supplied annual asthma case counts are used to construct paired synthetic daily outcomes. The study compares time-series forecasting methods and estimates conditional stochastic limits. It is not a clinical forecasting validation.

## Contents

| Directory | Contents |
|---|---|
| `data/raw` | Suffolk County EPA monitoring records and annual case counts |
| `data/processed` | Daily environmental aggregates |
| `data/synthetic` | Original benchmark inputs for both scenarios |
| `code` | Data preparation, model analysis, figure generation, and validation |
| `results` | Archived numerical results used for the publication figures |
| `figures/publication` | Four main figures in PDF, PNG, and SVG |
| `figures/supplementary` | 87 supplementary figures, captions, and original-number crosswalk |
| `documentation` | Methods, data provenance, bibliography, and deposit notes |
| `validation` | Reproduction audit and checksums |

## Run

Python 3.12. Install the dependencies from the repository root:

```sh
python -m pip install -r requirements.txt
python code/prepare_data.py
python code/run_analysis.py
python code/plot_supplementary.py --results-dir reproduced/results
python code/plot_publication.py --results-dir reproduced/results
python code/validate_release.py --reproduced-data reproduced/data --reproduced-results reproduced/results
```

The default analysis uses the archived synthetic inputs. Data preparation independently regenerates these inputs from the county monitoring records and annual totals. To run analysis directly from regenerated data, add `--data-dir reproduced/data` to `run_analysis.py`. New outputs are written to `reproduced/`; original deposit files are not overwritten. Figure scripts also accept archived results directly. The archived inputs are the exact numerical reference: raw regeneration reproduces daily integer counts but can introduce small floating-point differences in the fitted Poisson results. See [validation](validation/REPORT.md).

## Interpretation

Daily outcomes are simulated; the annual aggregation is exact. The originally supplied annual table omits its full outcome heading. Confirm ED visits versus inpatient hospitalizations and source-specific conditions before public deposit. See [data sources](documentation/DATA_SOURCES.md) and [methods](documentation/METHODS.md).

## License and citation

Code: MIT. Original figures and documentation: CC BY 4.0. Third-party data retain their original terms; see [LICENSE.md](LICENSE.md). Cite the Zenodo record once published and the original data providers separately.
