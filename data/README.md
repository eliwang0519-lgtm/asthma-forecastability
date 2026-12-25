# Data dictionary

All CSV files use a header row, UTF-8, ISO 8601 dates, and blank cells for missing observations. Data are county-level or monitoring-site-level environmental records, not individual patient records.

## Raw

`raw/suffolk_aqs_daily_monitor_records_2013_2019.csv`: 26,135 supplied Suffolk County AQS daily monitoring summaries, 2013–2019.

| Field | Meaning |
|---|---|
| state_code, county_code, site_num | EPA monitoring station geographic identifiers; state/county FIPS, site number |
| parameter_code | 88101 PM2.5; 62101 outdoor temperature; 62201 relative humidity |
| poc | Parameter occurrence code identifying collocated monitoring instruments |
| latitude, longitude, datum | Public monitoring-site coordinates and spatial datum |
| parameter_name, sample_duration, pollutant_standard | EPA descriptive fields |
| date_local | Date of measurement in local time |
| units_of_measure | Micrograms/cubic meter (LC), degrees Fahrenheit, or percent relative humidity |
| event_type | EPA exceptional-event classification |
| observation_count, observation_percent | Count and completeness of underlying measurements |
| arithmetic_mean, first_max_value, first_max_hour | Daily summary concentration/value and first occurrence of maximum |
| aqi | Source daily air quality index, where applicable |
| method_code, method_name | EPA sampling method identifier and description |
| local_site_name, address, state_name, county_name, city_name, cbsa_name | Public metadata for monitoring location, not patient information |
| date_of_last_change | Source EPA record modification date |
| source_member, source_row | Original supplied archive member and one-based row within that headerless local CSV |

`raw/suffolk_annual_asthma_case_counts_2013_2023.csv`: 11 rows; year, supplied case count, and binary included_in_benchmark (1 for 2013–2019). Original endpoint needs confirmation. Years 2020–2023 are excluded from model analysis and are provided only to document period selection.

## Processed

`processed/suffolk_daily_environment_2013_2019.csv`: 2,556 consecutive daily dates; source values remain blank when unavailable.

| Field | Meaning |
|---|---|
| date | Calendar date |
| pm25_ug_m3 | Equal-site mean of valid daily PM2.5 measurements, µg/m³ |
| pm25_ug_m3_site_count | Number of contributing distinct sites |
| temperature_mean_f | Equal-site mean daily air temperature, °F |
| temperature_mean_f_site_count | Number of contributing distinct sites |
| humidity_mean_pct | Equal-site mean daily relative humidity, percent |
| humidity_mean_pct_site_count | Number of contributing distinct sites |

## Synthetic

Two files retain the original benchmark inputs, each with 2,556 rows and 29 columns; PM2.5-only and multifactor scenarios. The files contain the above seven processed fields and the following:

| Field | Meaning |
|---|---|
| pm25_simulation_ug_m3, temperature_simulation_f, humidity_simulation_pct | Forward-filled environmental inputs used by the generator |
| pm25_imputed_for_simulation, temperature_imputed_for_simulation, humidity_imputed_for_simulation | 1 if the corresponding original daily input was missing, otherwise 0 |
| synthetic_asthma_count | Sampled nonnegative integer daily encounter count; **not observed daily visits** |
| pm25_lagged_8day_mean | Mean of preceding eight PM2.5 days, with available-history boundary initialization |
| pm25_lag3, pm25_weighted_lag1_4 | Lag-3 PM2.5 and weighted preceding 1–4 day PM2.5 |
| pollution_risk_multiplier, pollution_risk_multiplier_weighted4, pollution_risk_multiplier_mean8 | Risk weights for three hypothetical exposure kernels |
| temperature_lag1_f, humidity_lag1_pct | Previous-day weather exposures |
| temperature_risk_multiplier, humidity_risk_multiplier | Assumed weather risk weights; one for PM-only |
| seasonal_risk_multiplier | Common periodic seasonal risk weight |
| daily_risk_score | Product of scenario-specific risk weights |
| expected_asthma_count | Conditional latent mean given annual count and generating probability; **not a clinical observation** |
| annual_risk_probability | Year-normalized probability assigned to the date |
| simulation_seed | NumPy random seed (42) |

Missing observed values are retained, but simulation values have no gaps. Model fitting recomputes lagged features and excludes the first eight initialization dates; risk scores and expected counts are not ordinary forecast predictors.
