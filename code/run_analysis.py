from argparse import ArgumentParser
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.linear_model import PoissonRegressor, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    mean_poisson_deviance,
)
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
N_SEEDS = 50
FILES = {
    "PM25": "Suffolk_Asthma_Synthetic_PM25_Only_2013_2019_Lag3.csv",
    "All": "Suffolk_Asthma_Synthetic_PM25_Temperature_Humidity_2013_2019_Lag3.csv",
}
TOTALS = (
    pd.read_csv(ROOT / "data/raw/suffolk_annual_asthma_case_counts_2013_2023.csv")
    .query("included_in_benchmark == 1")
    .set_index("year")
    .case_count.to_dict()
)


def load(path):
    d = pd.read_csv(path, parse_dates=["date"])
    assert d.date.equals(
        pd.Series(pd.date_range("2013-01-01", "2019-12-31"), name="date")
    )
    d["year"] = d.date.dt.year
    assert d.groupby("year").synthetic_asthma_count.sum().to_dict() == TOTALS
    assert np.allclose(
        d.expected_asthma_count,
        d.annual_risk_probability * d.year.map(TOTALS),
        rtol=1e-07,
    )
    d["y"] = d.synthetic_asthma_count
    d["mu"] = d.expected_asthma_count
    for c, k in [
        ("pm25_ug_m3", "pm"),
        ("temperature_mean_f", "temp"),
        ("humidity_mean_pct", "hum"),
    ]:
        d[k] = d[c].ffill()
    d["p3"] = d.pm.shift(3)
    d["t1"] = d.temp.shift(1)
    d["h1"] = d.hum.shift(1)
    d["trend"] = (d.date - pd.Timestamp("2013-01-01")).dt.days / 365.25
    phase = (
        2
        * np.pi
        * (d.date.dt.dayofyear - 1)
        / (365 + d.date.dt.is_leap_year.astype(int))
    )
    for k in [1, 2, 3]:
        d[f"sin{k}"] = np.sin(k * phase)
        d[f"cos{k}"] = np.cos(k * phase)
    for v, knots in [("t1", [20, 40, 60, 80, 85]), ("h1", [25, 35, 45, 55, 70])]:
        for k in knots:
            d[f"{v}_{k}"] = np.maximum(d[v] - k, 0) / 10
    return d


CAL = ["sin1", "cos1", "sin2", "cos2", "sin3", "cos3"]
TREND = ["trend"] + CAL
PM = TREND + ["p3"]
ALL = (
    PM
    + ["t1", "h1"]
    + [f"t1_{k}" for k in [20, 40, 60, 80, 85]]
    + [f"h1_{k}" for k in [25, 35, 45, 55, 70]]
)
FEATURES = {
    "calendar": CAL,
    "trend_calendar": TREND,
    "trend_PM25": PM,
    "trend_all": ALL,
}


def metrics(y, p):
    p = np.maximum(p, 1e-06)
    return dict(
        MAE=mean_absolute_error(y, p),
        RMSE=mean_squared_error(y, p) ** 0.5,
        R2=r2_score(y, p),
        bias=np.mean(p - y),
        Poisson_deviance=mean_poisson_deviance(y, p),
    )


def fit_predict(tr, te, cols, model, target="y"):
    X = tr[cols]
    Z = te[cols]
    y = tr[target]
    if model == "Poisson":
        m = make_pipeline(StandardScaler(), PoissonRegressor(alpha=0.01, max_iter=1000))
    elif model == "Ridge":
        m = make_pipeline(StandardScaler(), Ridge(alpha=10))
    elif model == "RF":
        m = RandomForestRegressor(
            n_estimators=150,
            max_depth=4,
            min_samples_leaf=15,
            random_state=SEED,
            n_jobs=2,
        )
    elif model == "NB":
        scaler = StandardScaler().fit(X)
        a = sm.add_constant(scaler.transform(X), has_constant="add")
        b = sm.add_constant(scaler.transform(Z), has_constant="add")
        first = sm.GLM(y, a, family=sm.families.Poisson()).fit()
        mu = first.fittedvalues
        alpha = max(1e-06, float(np.sum((y - mu) ** 2 - y) / np.sum(mu**2)))
        m = sm.GLM(
            y, a, family=sm.families.NegativeBinomial(alpha=alpha)
        ).fit_regularized(alpha=0.001, L1_wt=0)
        return np.maximum(m.predict(b), 1e-06)
    else:
        raise ValueError(model)
    m.fit(X, y)
    return np.maximum(m.predict(Z), 1e-06)


def evaluate_daily(data, output):
    rows = []
    pred = []
    latent = []
    oracle = []
    for scenario, raw in data.items():
        d = raw.iloc[8:].copy()
        for cutoff, end, split in [
            (2015, 2016, "rolling"),
            (2016, 2017, "rolling"),
            (2017, 2019, "holdout"),
        ]:
            tr = d[d.year <= cutoff]
            te = d[(d.year > cutoff) & (d.year <= end)]
            for group, cols in FEATURES.items():
                for model in ["Poisson", "Ridge", "RF", "NB"]:
                    p = fit_predict(tr, te, cols, model)
                    rows.append(
                        dict(
                            scenario=scenario,
                            split=split,
                            train_end=cutoff,
                            test_end=end,
                            features=group,
                            model=model,
                            **metrics(te.y, p),
                        )
                    )
                    if split == "holdout":
                        pred.append(
                            pd.DataFrame(
                                dict(
                                    scenario=scenario,
                                    date=te.date,
                                    features=group,
                                    model=model,
                                    actual=te.y,
                                    expected=te.mu,
                                    pred=p,
                                )
                            )
                        )
                        latent.append(
                            dict(
                                scenario=scenario,
                                features=group,
                                model=model,
                                training_target="counts",
                                **metrics(te.mu, p),
                            )
                        )
                        if model in ["Poisson", "Ridge"]:
                            q = fit_predict(tr, te, cols, model, "mu")
                            latent.append(
                                dict(
                                    scenario=scenario,
                                    features=group,
                                    model=model,
                                    training_target="latent (simulation only)",
                                    **metrics(te.mu, q),
                                )
                            )
            for model, p in [
                ("Mean", np.repeat(tr.y.mean(), len(te))),
                (
                    "Monthly",
                    te.date.dt.month.map(
                        tr.groupby(tr.date.dt.month).y.mean()
                    ).to_numpy(),
                ),
            ]:
                rows.append(
                    dict(
                        scenario=scenario,
                        split=split,
                        train_end=cutoff,
                        test_end=end,
                        features="baseline",
                        model=model,
                        **metrics(te.y, p),
                    )
                )
            if split == "holdout":
                for label, dd in [("full", raw), ("holdout", te)]:
                    m = dd.mu.to_numpy()
                    p = dd.annual_risk_probability.to_numpy()
                    v = np.mean(m * (1 - p))
                    signal = np.var(m)
                    oracle.append(
                        dict(
                            scenario=scenario,
                            period=label,
                            signal_variance=signal,
                            mean_conditional_variance=v,
                            population_oracle_R2=signal / (signal + v),
                            realized_oracle_R2=r2_score(dd.y, m),
                            realized_oracle_MAE=mean_absolute_error(dd.y, m),
                            realized_oracle_RMSE=mean_squared_error(dd.y, m) ** 0.5,
                        )
                    )
    R = pd.DataFrame(rows)
    R.to_csv(output / "model_metrics.csv", index=False)
    P = pd.concat(pred)
    P.to_csv(output / "daily_predictions.csv", index=False)
    pd.DataFrame(latent).to_csv(output / "latent_metrics.csv", index=False)
    pd.DataFrame(oracle).to_csv(output / "oracle.csv", index=False)
    return (R, P)


def aggregate_daily(P, output):
    agg = []
    for (s, g, m), d in P.groupby(["scenario", "features", "model"]):
        for freq in ["W-SUN", "MS"]:
            a = (
                d.set_index("date")
                .resample(freq)
                .agg(
                    {
                        "actual": "sum",
                        "pred": "sum",
                        "expected": "sum",
                        "scenario": "size",
                    }
                )
            )
            a = a[a.scenario.eq(7)] if freq == "W-SUN" else a
            agg.append(
                dict(
                    scenario=s,
                    features=g,
                    model=m,
                    frequency=freq,
                    n=len(a),
                    **metrics(a.actual, a.pred),
                )
            )
    pd.DataFrame(agg).to_csv(output / "aggregated_daily_forecasts.csv", index=False)


def period_ahead(data, output):
    period = []
    for s, d in data.items():
        for freq in ["W-SUN", "MS"]:
            a = (
                d.set_index("date")
                .resample(freq)
                .agg(
                    y=("y", "sum"),
                    pm=("pm", "mean"),
                    temp=("temp", "mean"),
                    hum=("hum", "mean"),
                    days=("y", "size"),
                )
            )
            a = a[a.days.eq(7)] if freq == "W-SUN" else a
            a["rate"] = a.y / a.days
            a["trend"] = (a.index - pd.Timestamp("2013-01-01")).days / 365.25
            phase = 2 * np.pi * (a.index.dayofyear - 1) / 365.25
            a["sin1"] = np.sin(phase)
            a["cos1"] = np.cos(phase)
            a["sin2"] = np.sin(2 * phase)
            a["cos2"] = np.cos(2 * phase)
            for c in ["pm", "temp", "hum"]:
                a[c] = a[c].shift(1)
            a = a.dropna()
            tr = a[a.index.year <= 2017]
            te = a[a.index.year >= 2018]
            tr = tr.copy()
            te = te.copy()
            tr["y"] = tr.rate
            if freq == "W-SUN":
                te = te[(te.index - pd.Timedelta(days=6)).year >= 2018]
            for g, cols in [
                ("trend_calendar", ["trend", "sin1", "cos1", "sin2", "cos2"]),
                ("trend_PM25", ["trend", "sin1", "cos1", "sin2", "cos2", "pm"]),
                (
                    "trend_all",
                    ["trend", "sin1", "cos1", "sin2", "cos2", "pm", "temp", "hum"],
                ),
            ]:
                p = fit_predict(tr, te, cols, "Poisson") * te.days
                period.append(
                    dict(
                        scenario=s,
                        frequency=freq,
                        features=g,
                        n=len(te),
                        **metrics(te.y, p),
                    )
                )
    pd.DataFrame(period).to_csv(output / "period_ahead_metrics.csv", index=False)


def paired_bootstrap(P, output):
    boot = []
    rng = np.random.default_rng(123)
    for (s, m), d in P.groupby(["scenario", "model"]):
        q = d.pivot(index="date", columns="features", values="pred")
        y = (
            d.drop_duplicates("date")
            .set_index("date")
            .loc[q.index, "actual"]
            .to_numpy()
        )
        n = len(q)
        for a, b in [
            ("calendar", "trend_calendar"),
            ("trend_calendar", "trend_PM25"),
            ("trend_PM25", "trend_all"),
        ]:
            diff = np.abs(y - q[a].to_numpy()) - np.abs(y - q[b].to_numpy())
            idx = (
                rng.integers(0, n, (2000, int(np.ceil(n / 14)), 1)) + np.arange(14)
            ) % n
            means = diff[idx.reshape(2000, -1)[:, :n]].mean(1)
            boot.append(
                dict(
                    scenario=s,
                    model=m,
                    comparison=a + " -> " + b,
                    MAE_gain=diff.mean(),
                    CI_low=np.quantile(means, 0.025),
                    CI_high=np.quantile(means, 0.975),
                )
            )
    pd.DataFrame(boot).to_csv(output / "paired_bootstrap.csv", index=False)


def monte_carlo(data, output):
    d = data["All"]
    fit = d.iloc[8:]
    train = fit.year <= 2017
    test = ~train
    matrices = {}
    for g, cols in FEATURES.items():
        sc = StandardScaler().fit(fit.loc[train, cols])
        x = np.c_[np.ones(train.sum()), sc.transform(fit.loc[train, cols])]
        z = np.c_[np.ones(test.sum()), sc.transform(fit.loc[test, cols])]
        pen = np.eye(x.shape[1]) * 10
        pen[0, 0] = 0
        matrices[g] = z @ np.linalg.solve(x.T @ x + pen, x.T)
    mc = []
    for lag, pcol in [
        ("lag3", "pollution_risk_multiplier"),
        ("weighted4", "pollution_risk_multiplier_weighted4"),
        ("mean8", "pollution_risk_multiplier_mean8"),
    ]:
        for strength in [0, 0.5, 1, 1.5]:
            for seed in range(100, 100 + N_SEEDS):
                rng = np.random.default_rng(seed)
                w = (
                    d[pcol].to_numpy()
                    * d.seasonal_risk_multiplier.to_numpy()
                    * (
                        d.temperature_risk_multiplier * d.humidity_risk_multiplier
                    ).to_numpy()
                    ** strength
                )
                y = np.zeros(len(d))
                for year, total in TOTALS.items():
                    ix = d.year.eq(year).to_numpy()
                    p = w[ix] / w[ix].sum()
                    cdf = np.cumsum(p)
                    cdf[-1] = 1
                    y[ix] = np.bincount(
                        np.searchsorted(cdf, rng.random(total), side="right"),
                        minlength=ix.sum(),
                    )
                y = y[8:]
                target = y[test.to_numpy()]
                errs = {
                    g: mean_absolute_error(
                        target, np.maximum(A @ y[train.to_numpy()], 1e-06)
                    )
                    for g, A in matrices.items()
                }
                mc.append(
                    dict(
                        lag=lag,
                        weather_strength=strength,
                        seed=seed,
                        **errs,
                        weather_gain=errs["trend_PM25"] - errs["trend_all"],
                        pollution_gain=errs["trend_calendar"] - errs["trend_PM25"],
                    )
                )
    M = pd.DataFrame(mc)
    M.to_csv(output / "monte_carlo_runs.csv", index=False)
    summary = (
        M.groupby(["lag", "weather_strength"])
        .agg(
            n=("weather_gain", "size"),
            mean_weather_gain=("weather_gain", "mean"),
            sd_weather_gain=("weather_gain", "std"),
            positive_fraction=("weather_gain", lambda x: (x > 0).mean()),
            mean_pollution_gain=("pollution_gain", "mean"),
        )
        .reset_index()
    )
    summary["MC_CI_low"] = (
        summary.mean_weather_gain - 1.96 * summary.sd_weather_gain / np.sqrt(summary.n)
    )
    summary["MC_CI_high"] = (
        summary.mean_weather_gain + 1.96 * summary.sd_weather_gain / np.sqrt(summary.n)
    )
    summary.to_csv(output / "monte_carlo_summary.csv", index=False)
    return summary


def legacy_figures(data, R, P, summary, output):
    for s in data:
        q = R.query('scenario==@s and split=="holdout" and model=="Poisson"')
        plt.figure(figsize=(8, 4))
        plt.bar(q.features, q.MAE)
        plt.ylabel("Holdout MAE")
        plt.title(s + " | Poisson models")
        plt.xticks(rotation=15)
        plt.tight_layout()
        plt.savefig(output / f"{s}_MAE.png", dpi=160)
        plt.close()
        q = P.query(
            'scenario==@s and model=="Poisson" and features=="trend_all"'
        ).set_index("date")
        plt.figure(figsize=(10, 4))
        q[["actual", "pred", "expected"]].resample("MS").mean().plot(ax=plt.gca())
        plt.ylabel("Mean daily count")
        plt.title(s + " | held-out monthly averages of daily forecasts")
        plt.tight_layout()
        plt.savefig(output / f"{s}_monthly.png", dpi=160)
        plt.close()
    plt.figure(figsize=(8, 4))
    for lag, q in summary.groupby("lag"):
        plt.errorbar(
            q.weather_strength,
            q.mean_weather_gain,
            yerr=1.96 * q.sd_weather_gain / np.sqrt(q.n),
            marker="o",
            label=lag,
        )
    plt.axhline(0, color="black", linewidth=0.8)
    plt.xlabel("Weather log-risk multiplier")
    plt.ylabel("Paired MAE gain")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output / "monte_carlo.png", dpi=160)
    plt.close()


def main():
    parser = ArgumentParser(
        description="Run the V4 chronological asthma simulation benchmark."
    )
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/synthetic")
    parser.add_argument("--output", type=Path, default=ROOT / "reproduced/results")
    parser.add_argument("--no-legacy-plots", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    data = {key: load(args.data_dir / filename) for key, filename in FILES.items()}
    daily, predictions = evaluate_daily(data, args.output)
    aggregate_daily(predictions, args.output)
    period_ahead(data, args.output)
    paired_bootstrap(predictions, args.output)
    summary = monte_carlo(data, args.output)
    if not args.no_legacy_plots:
        legacy_figures(data, daily, predictions, summary, args.output)


if __name__ == "__main__":
    main()
