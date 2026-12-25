# Methods

## Study period and data

The benchmark covers 2013-01-01 through 2019-12-31 (2,556 dates) in Suffolk County, Massachusetts. The supplied annual counts total 46,267 across the seven years. The county monitoring records are daily summary observations, not personal exposure measurements. The annual case-count endpoint is not independently established by the cropped source table; the study refers to asthma ED visits as its intended outcome.

For each parameter, retain rows with at least 75% observation completeness; exclude negative PM2.5 means. Deduplicate daily measurements by site and instrument (POC). Prefer direct 24-hour PM2.5 summaries, then 24-hour block averages, then hourly summaries; within that order select the highest completeness. Resolve residual ties in original file order. For temperature and relative humidity, select the most complete measurement within site/instrument/day. Average instruments within site and then sites equally. Reindex to the complete calendar, retaining missing observed values. The three observed fields contain 14, 1 and 1 missing dates, respectively. Forward-fill only for the synthetic generator and model features.

## Paired synthetic outcomes

For day t, compute pollution P, seasonal S, temperature T, and relative humidity H multipliers. The lag-3 PM2.5 coefficient is log(1.023)/10 per microgram/m3 centered at 7.35 micrograms/m3. Alternative generating kernels in sensitivity analysis are a weighted average of lags 1–4 (weights 0.15, 0.20, 0.40, 0.25) with the same coefficient, and a preceding eight-day mean with log(1.016)/6.3 per microgram/m3. These approximate risk assumptions do not reproduce either source study's full epidemiological model.

Weather multipliers are log-linearly interpolated and capped at endpoint knots:

| Input | Knots | Multipliers |
|---|---|---|
| Temperature (F, lag 1) | 20, 40, 60, 80, 85, 95 | 1.20, 1.10, 1.00, 1.00, 1.10, 1.20 |
| Relative humidity (%, lag 1) | 25, 35, 45, 55, 70, 85 | 1.10, 1.05, 1.00, 1.00, 1.05, 1.10 |
| Annual phase | 0, .125, .375, .625, .875, 1 | sqrt(1.10), 1.00, 1.05, .90, 1.10, sqrt(1.10) |

The PM-only scenario sets T and H to one. Multifactor activates both. Year-normalized probabilities are p[t] = W[t]/sum(W[j] for j in year), with W[t] = P[t] T[t] H[t] S[t]. Expected count mu[t] = annual total N * p[t]. The daily integer counts are realized via inverse-CDF multinomial allocation using NumPy default_rng(42), resetting to the same seed for each scenario. This pairs random draws while preserving each annual total. Boundary lags use the first available observation; forecasting excludes the first eight dates.

## Forecast benchmark

Chronological train/test folds: train through 2015 and test 2016; train through 2016 and test 2017; final train through 2017 and test 2018–2019. Final train n=1,818, test n=730. No future annual totals, latent expected counts or generator multipliers are model features. The fixed held-out period was previously examined and is not a new independent test.

Four nested sets: 6 seasonal Fourier terms (three harmonics), + linear time trend, + lag-3 PM2.5, + lag-1 temperature and relative humidity and ten hinge terms max(x - knot, 0)/10: temperature knots 20, 40, 60, 80, 85 F and humidity knots 25, 35, 45, 55, 70%. The four model classes are regularized Poisson (alpha=.01), Ridge (alpha=10), random forest (150 trees, depth 4, minimum leaf 15, seed 42), and regularized negative binomial GLM (dispersion from Poisson residuals, minimum 1e-6, alpha=.001, L1_wt=0). Two historical baselines are overall mean and month-of-year mean. Standardization is fitted within each training split where used. Predictions are clipped positive for deviance.

Metrics: mean absolute error, root mean squared error, R-squared, mean prediction-minus-target bias, and mean Poisson deviance. Weekly/monthly results distinguish aggregation of rolling daily predictions from true period-ahead Poisson forecasts based on previous complete-period exposures. The latter use two seasonal harmonics and trend with linear exposure terms. Full weeks crossing the holdout boundary are excluded.

## Uncertainty and sensitivity

Paired absolute-error differences (simpler minus expanded feature set) are bootstrapped by circular 14-day blocks, 2,000 draws, seed 123. They describe conditional uncertainty for fixed fitted models, not clinical inference or refitting uncertainty.

Monte Carlo: 3 pollution generating kernels x 4 weather log-risk strengths (0, .5, 1, 1.5) x 50 seeds (100–149), 600 runs. Vary generating weights; predictors always use lag-3 PM2.5. Use the fixed chronological Ridge fit with the full annual generator and same seeds within conditions. Positive gain means lower MAE after adding a feature. Report seed-level distributions, mean gains, fraction positive and normal-approximation 95% Monte Carlo intervals.

## Conditional oracle

For a random date in the specified period, the variance of daily counts under the generator is Var(mu[t]) + E[N p[t] (1-p[t])]. The conditional population oracle R-squared is the ratio of signal variance to this sum. It is a population benchmark conditional on the simulator, not a strict finite-sample bound or a clinical prediction limit. Compare realized oracle performance and fitted models against both sampled counts and latent expected counts (the latter is a simulation-only diagnostic).

## Main results and limitations

For the multifactor holdout the trend+calendar Ridge MAE is 3.5085 visits per day (R-squared .0646), about 18% below the month-of-year seasonal baseline MAE of 4.2808. The population oracle benchmark is .0512 (PM-only) and .1358 (multifactor); under this simulator, stochastic allocation explains 86.4% of multifactor holdout variance. At the nominal weather risk strength, adding weather provides no average MAE improvement across the sensitivity conditions; at strength 1.5, 70–74% of trials improve, with small mean effects.

The outcome distribution is generated using assumed exposure relationships and known annual totals, so the analysis is not evidence of clinical association, causation, or real-world daily predictive validity. County averages omit individual exposures and confounders. Annual constraints redistribute cases within years rather than estimating total annual burden. Period-ahead monthly estimates use only 24 months and are exploratory. Source export/endpoint and applicable data terms must be confirmed before publication.

The earlier 2013–2023 gamma-multiplier methodology supplied separately is not the final V4 generator and is not used in this package.
