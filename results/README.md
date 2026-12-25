# Results

The following CSVs are the archived numerical inputs used to generate the refined publication figure kit. The original source overview and older figures may differ slightly in some displayed statistics due to numerical environment/version differences; the archived results are not silently replaced by a later run.

| Table | Unit of observation | Rows |
|---|---|---:|
| model_metrics.csv | Scenario, split, training/test years, feature group, model | 108 |
| daily_predictions.csv | Scenario, holdout date, feature group, model | 23,360 |
| latent_metrics.csv | Scenario, feature group, model, training target | 48 |
| aggregated_daily_forecasts.csv | Scenario, feature group, model, weekly/monthly frequency | 64 |
| period_ahead_metrics.csv | Scenario, weekly/monthly frequency, feature group | 12 |
| paired_bootstrap.csv | Scenario, model, incremental feature comparison | 24 |
| monte_carlo_runs.csv | Generating pollution lag kernel, weather strength, random seed | 600 |
| monte_carlo_summary.csv | Lag kernel, weather strength | 12 |
| oracle.csv | Scenario, full period or holdout | 4 |

## Column meanings

- Scenario `PM25`: PM2.5-only generating scenario. `All`: multifactor generating scenario.
- Feature groups: `calendar`, `trend_calendar`, `trend_PM25`, `trend_all`, and `baseline`.
- `actual`: sampled synthetic count; `expected`: true conditional mean in the simulator; `pred`: fitted prediction.
- `MAE`, `RMSE`: absolute/squared error metrics in counts per evaluation period; `R2`: coefficient of determination relative to the evaluation-period mean; `bias`: mean prediction minus target; `Poisson_deviance`: mean Poisson deviance.
- `frequency`: W-SUN (full weeks ending Sunday), MS (calendar month). Frequencies in different tables distinguish daily-sum aggregation from separately fitted period-ahead prediction.
- `MAE_gain`: simpler minus expanded feature model's MAE; `CI_low`/`CI_high`: conditional paired circular block-bootstrap limits.
- `lag`: lag3, weighted4, mean8 generating kernels. `weather_strength`: multiplier on log weather risk. `seed`: Monte Carlo allocation seed. Feature-column values in Monte Carlo rows are holdout MAE. `pollution_gain` and `weather_gain`: previous minus expanded feature-set MAE. Summary: n, mean and standard deviation of gain, proportion positive, and MC interval limits.
- `signal_variance`: variance across conditional daily means; `mean_conditional_variance`: average marginal multinomial variance; `population_oracle_R2`: ratio of signal variance to total population variance; realized oracle metrics compare the sample to true conditional means.
- `training_target`: sampled counts or latent means (simulation-only diagnostic).

All outcomes in these results are synthetic. `n` denotes evaluated days or complete periods as appropriate.
