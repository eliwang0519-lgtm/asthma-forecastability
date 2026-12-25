from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from argparse import ArgumentParser
import shutil

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = ArgumentParser(description="Generate the supplementary figure suite.")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/synthetic")
    parser.add_argument("--results-dir", type=Path, default=ROOT / "results")
    parser.add_argument(
        "--output", type=Path, default=ROOT / "reproduced/figures/supplementary"
    )
    args = parser.parse_args()
    BASE = args.data_dir
    RESULTS = args.results_dir
    OUTPUT = args.output
    OUTPUT.mkdir(exist_ok=True, parents=True)
    inputs = {
        "PM25": "Suffolk_Asthma_Synthetic_PM25_Only_2013_2019_Lag3.csv",
        "All": "Suffolk_Asthma_Synthetic_PM25_Temperature_Humidity_2013_2019_Lag3.csv",
    }
    D = {s: pd.read_csv(BASE / f, parse_dates=["date"]) for s, f in inputs.items()}

    def read(name):
        return pd.read_csv(RESULTS / (name + ".csv"))

    M = read("model_metrics")
    P = read("daily_predictions")
    P["date"] = pd.to_datetime(P.date)
    L = read("latent_metrics")
    O = read("oracle")
    B = read("paired_bootstrap")
    MC = read("monte_carlo_runs")
    S = read("monte_carlo_summary")
    A = read("aggregated_daily_forecasts")
    H = read("period_ahead_metrics")
    F = M[M.split.eq("holdout")]
    groups = ["calendar", "trend_calendar", "trend_PM25", "trend_all"]
    labels = ["Calendar", "Trend + calendar", "Trend + PM2.5", "Trend + all"]
    names = {"PM25": "PM2.5-only simulation", "All": "Multifactor simulation"}
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.dpi": 110,
        }
    )
    reference = pd.read_csv(ROOT / "figures/supplementary/manifest.csv")
    manifest = []

    def save(folder, title, caption, xlabel="", ylabel=""):
        ax = plt.gca()
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(axis="y", alpha=0.2)
        idx = len(manifest)
        entry = reference.iloc[idx].to_dict()
        if entry["title"] != title:
            raise ValueError(f"Figure title mismatch at {entry['figure']}: {title}")
        plt.tight_layout()
        plt.savefig(OUTPUT / entry["file"], dpi=300, bbox_inches="tight")
        plt.close()
        entry["provenance"] = "Regenerated from the specified inputs and result tables"
        manifest.append(entry)

    def fig():
        plt.figure(figsize=(8.5, 4.8))

    def bar(q, metric):
        q.plot(kind="bar", ax=plt.gca(), rot=20)
        plt.legend(loc="best", fontsize=8)

    def zero():
        plt.axhline(0, linewidth=0.8, color="black")

    def line(q):
        q.plot(ax=plt.gca())
        plt.legend(fontsize=8)

    def scatter(x, y):
        plt.scatter(x, y, s=9, alpha=0.24)

    d = D["All"].copy()
    d["year"] = d.date.dt.year
    d["month"] = d.date.dt.month
    cols = {
        "pm25_ug_m3": "PM2.5 (µg/m³)",
        "temperature_mean_f": "Temperature (°F)",
        "humidity_mean_pct": "Relative humidity (%)",
    }
    fig()
    d.groupby("year").synthetic_asthma_count.sum().plot(marker="o")
    save(
        "00_Input",
        "Annual asthma ED visit totals",
        "Synthetic counts sum to the supplied annual totals; annual decline motivates trend adjustment.",
        "Year",
        "Annual visits",
    )
    for c, label in cols.items():
        fig()
        plt.plot(d.date, d[c], linewidth=0.6)
        save(
            "00_Input",
            f"Daily {label} measurements",
            "Original environmental observations, with missing values left as gaps.",
            "Date",
            label,
        )
        fig()
        plt.hist(d[c].dropna(), bins=40)
        save(
            "00_Input",
            f"Distribution of {label}",
            "Distribution of observed environmental measurements. ",
            label,
            "Days",
        )
    for s, q in D.items():
        fig()
        plt.hist(
            q.synthetic_asthma_count,
            bins=np.arange(q.synthetic_asthma_count.max() + 2) - 0.5,
        )
        save(
            "00_Input",
            names[s] + " daily count distribution",
            "Distribution of simulated, not observed, daily asthma counts.",
            "Synthetic daily visits",
            "Days",
        )
        fig()
        q.groupby(q.date.dt.month).synthetic_asthma_count.mean().plot(marker="o")
        save(
            "00_Input",
            names[s] + " seasonal count pattern",
            "Mean synthetic daily count by calendar month.",
            "Month",
            "Mean daily visits",
        )
        cc = {**cols, "synthetic_asthma_count": "Synthetic visits"}
        corr = q[list(cc)].rename(columns=cc).corr()
        fig()
        plt.imshow(corr, vmin=-1, vmax=1, cmap="coolwarm")
        plt.colorbar(label="Pearson r")
        plt.xticks(range(len(cc)), cc.values(), rotation=25, ha="right")
        plt.yticks(range(len(cc)), cc.values())
        for i in range(len(cc)):
            for j in range(len(cc)):
                plt.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center")
        save(
            "00_Input",
            names[s] + " correlation matrix",
            "Descriptive correlations with simulated outcomes; not independent clinical evidence.",
        )
        for c, label in cols.items():
            fig()
            scatter(q[c], q.synthetic_asthma_count)
            r = q[[c, "synthetic_asthma_count"]].corr().iloc[0, 1]
            save(
                "00_Input",
                names[s] + ": " + label + " versus asthma counts",
                f"Same-day descriptive Pearson r = {r:.3f}; synthetic outcome, not a causal estimate.",
                label,
                "Synthetic daily visits",
            )
    for x, y, label in [
        ("pm25_lag3", "pollution_risk_multiplier", "Lag-3 PM2.5 (µg/m³)"),
        (
            "temperature_lag1_f",
            "temperature_risk_multiplier",
            "Previous-day temperature (°F)",
        ),
        ("humidity_lag1_pct", "humidity_risk_multiplier", "Previous-day humidity (%)"),
    ]:
        q = d[[x, y]].drop_duplicates().sort_values(x)
        fig()
        plt.plot(q[x], q[y])
        save(
            "00_Input",
            "Simulation risk function: " + label,
            "Implemented risk multipliers from input CSV; weather effects are assumed, not clinically validated.",
            label,
            "Risk multiplier",
        )
    fig()
    q = d.groupby(d.date.dt.dayofyear).seasonal_risk_multiplier.mean()
    plt.plot(q.index, q)
    save(
        "00_Input",
        "Seasonal risk multiplier",
        "Mean implemented seasonal multiplier by day of year.",
        "Day of year",
        "Risk multiplier",
    )
    for s in D:
        for metric in ["MAE", "RMSE", "R2", "Poisson_deviance"]:
            q = (
                F[F.scenario.eq(s) & F.features.isin(groups)]
                .pivot(index="model", columns="features", values=metric)
                .reindex(columns=groups)
            )
            q.columns = labels
            fig()
            bar(q, metric)
            zero() if metric == "R2" else None
            save(
                "01_Models",
                names[s] + " model comparison " + metric,
                "2018–2019 held-out synthetic counts; grouped by identical feature sets. Lower error is better; higher R² is better.",
                "Model",
                metric,
            )
        for model in ["Poisson", "Ridge", "RF", "NB"]:
            q = P[(P.scenario == s) & (P.model == model) & (P.features == "trend_all")]
            fig()
            scatter(q.actual, q.pred)
            lim = max(q.actual.max(), q.pred.max())
            plt.plot([0, lim], [0, lim], linestyle="--")
            save(
                "01_Models",
                names[s] + " actual versus predicted " + model,
                "All-factor predictor set; each point is a held-out day. Diagonal denotes perfect prediction.",
                "Synthetic actual visits",
                "Predicted visits",
            )
            fig()
            plt.hist(q.pred - q.actual, bins=30)
            zero() if False else plt.axvline(0, linestyle="--")
            save(
                "01_Models",
                names[s] + " residuals " + model,
                "Prediction minus synthetic actual count; positive values indicate overprediction.",
                "Prediction error (visits)",
                "Days",
            )
    for s in D:
        for metric in ["MAE", "R2"]:
            q = (
                F[(F.scenario == s) & F.features.isin(groups)]
                .pivot(index="features", columns="model", values=metric)
                .reindex(groups)
            )
            q.index = labels
            fig()
            bar(q, metric)
            zero() if metric == "R2" else None
            save(
                "02_Predictors",
                names[s] + " predictor sets " + metric,
                "Incremental feature comparison on the same held-out outcomes.",
                "Predictor set",
                metric,
            )
        q = B[(B.scenario == s) & (B.model == "Poisson")]
        fig()
        plt.errorbar(
            q.MAE_gain,
            range(len(q)),
            xerr=[q.MAE_gain - q.CI_low, q.CI_high - q.MAE_gain],
            fmt="o",
            capsize=4,
        )
        plt.yticks(range(len(q)), q.comparison)
        plt.axvline(0, linestyle="--")
        save(
            "02_Predictors",
            names[s] + " incremental predictor gains",
            "95% paired block-bootstrap intervals; positive gain indicates lower MAE after adding predictors.",
            "MAE reduction (visits)",
            "Comparison",
        )
    for s in D:
        q = P[
            (P.scenario == s) & (P.model == "Poisson") & P.features.isin(groups)
        ].pivot(index="date", columns="features", values="pred")
        q["Synthetic actual"] = (
            P[(P.scenario == s) & (P.model == "Poisson") & (P.features == "calendar")]
            .set_index("date")
            .actual
        )
        q = q[["Synthetic actual", "calendar", "trend_calendar"]].resample("MS").mean()
        fig()
        line(q)
        save(
            "03_Trends",
            names[s] + " trend adjustment over time",
            "Monthly averages of daily forecasts before and after trend adjustment; not month-ahead forecasts.",
            "Date",
            "Mean daily visits",
        )
        q = (
            F[(F.scenario == s) & F.features.isin(groups)]
            .pivot(index="model", columns="features", values="bias")
            .reindex(columns=groups)
        )
        q.columns = labels
        fig()
        bar(q, "bias")
        zero()
        save(
            "03_Trends",
            names[s] + " prediction bias",
            "Mean predicted minus synthetic actual daily count.",
            "Model",
            "Mean error (visits)",
        )
        q = (
            M[(M.scenario == s) & (M.model == "Poisson") & M.features.isin(groups)]
            .pivot(index="test_end", columns="features", values="R2")
            .reindex(columns=groups)
        )
        q.columns = labels
        fig()
        line(q)
        zero()
        save(
            "03_Trends",
            names[s] + " chronological validation",
            "Earlier expanding-window folds end in 2016 and 2017; final fold covers 2018–2019.",
            "Test end year",
            "R²",
        )
    for s in D:
        for metric in ["R2", "MAE", "RMSE"]:
            q = (
                H[H.scenario.eq(s)]
                .pivot(index="frequency", columns="features", values=metric)
                .reindex(["W-SUN", "MS"])
            )
            q.index = ["Weekly", "Monthly"]
            q = q.reindex(columns=groups[1:])
            q.columns = labels[1:]
            daily = (
                F[(F.scenario == s) & (F.model == "Poisson")]
                .set_index("features")
                .loc[groups[1:], metric]
            )
            q = pd.concat(
                [pd.DataFrame([daily.values], index=["Daily"], columns=labels[1:]), q]
            )
            fig()
            bar(q, metric)
            zero() if metric == "R2" else None
            save(
                "04_Timescales",
                names[s] + " period-ahead " + metric,
                "Separate daily, weekly and monthly models; absolute count errors have different units across periods.",
                "Forecast horizon",
                metric,
            )
        q = P[
            (P.scenario == s) & (P.model == "Poisson") & (P.features == "trend_all")
        ].set_index("date")
        for freq, label in [("W-SUN", "weekly"), ("MS", "monthly")]:
            z = q[["actual", "pred", "expected"]].resample(freq).sum()
            n = q.actual.resample(freq).size()
            z = z[n.eq(7)] if freq == "W-SUN" else z
            fig()
            line(z)
            save(
                "04_Timescales",
                names[s] + " " + label + " totals of daily forecasts",
                "Summed daily predictions and synthetic counts; not forecasts issued at period start.",
                "Date",
                "Visits per period",
            )
        q = (
            A[(A.scenario == s) & (A.model == "Poisson")]
            .pivot(index="frequency", columns="features", values="R2")
            .reindex(["W-SUN", "MS"])
        )
        q.index = ["Weekly", "Monthly"]
        fig()
        bar(q, "R2")
        zero()
        save(
            "04_Timescales",
            names[s] + " aggregated daily forecast R2",
            "R² after summing daily predictions; distinct from period-ahead models.",
            "Aggregation",
            "R²",
        )
    fig()
    for lag, q in S.groupby("lag"):
        q = q.sort_values("weather_strength")
        plt.errorbar(
            q.weather_strength,
            q.mean_weather_gain,
            yerr=[
                q.mean_weather_gain - q.MC_CI_low,
                q.MC_CI_high - q.mean_weather_gain,
            ],
            marker="o",
            capsize=3,
            label=lag,
        )
    zero()
    plt.legend()
    save(
        "05_Lags",
        "Weather gain by pollution exposure definition",
        "Mean paired MAE gain and Monte Carlo confidence interval over 50 seeds per condition; alternative generating lags, not fitted lag-specific clinical effects.",
        "Weather log-risk strength",
        "MAE reduction (visits)",
    )
    fig()
    bar(
        S.pivot(index="weather_strength", columns="lag", values="mean_pollution_gain"),
        "gain",
    )
    zero()
    save(
        "05_Lags",
        "Pollution predictor gain by generating lag",
        "Mean incremental PM2.5 predictor gain from saved simulations. The fitted PM predictor remains lag 3 in V4.",
        "Weather log-risk strength",
        "MAE reduction (visits)",
    )
    for lag, q in MC.groupby("lag"):
        fig()
        strengths = sorted(q.weather_strength.unique())
        plt.boxplot(
            [q[q.weather_strength == v].weather_gain for v in strengths],
            tick_labels=[str(v) for v in strengths],
        )
        zero()
        save(
            "06_Strength",
            f"{lag} weather gain distribution",
            "50 simulated seeds per condition; boxplots show variation across trials.",
            "Weather log-risk strength",
            "MAE reduction (visits)",
        )
    fig()
    bar(
        S.pivot(index="weather_strength", columns="lag", values="positive_fraction")
        * 100,
        "percent",
    )
    save(
        "06_Strength",
        "Frequency of positive weather gain",
        "Percentage of 50 simulation seeds per condition where adding weather reduces MAE.",
        "Weather log-risk strength",
        "Trials improved (%)",
    )
    for period, q in O.groupby("period"):
        fig()
        v = q.set_index("scenario").population_oracle_R2 * 100
        plt.bar(v.index, v, label="Predictable")
        plt.bar(v.index, 100 - v, bottom=v, label="Conditional stochastic")
        plt.legend()
        save(
            "07_Oracle",
            f"{period} population variance decomposition",
            "Population benchmark conditional on assumed annual totals and generating probabilities; not a clinical limit.",
            "Simulation",
            "Variance share (%)",
        )
    fig()
    q = O[O.period.eq("holdout")].set_index("scenario")
    best = F.groupby("scenario").R2.max()
    z = pd.DataFrame(
        {
            "Population oracle": q.population_oracle_R2,
            "Realized oracle": q.realized_oracle_R2,
            "Best empirical": best,
        }
    )
    bar(z, "R2")
    zero()
    save(
        "07_Oracle",
        "Daily oracle versus best empirical R2",
        "Best observed holdout R² compared with population and realized oracle benchmarks; population value is not a strict finite-sample bound.",
        "Simulation",
        "R²",
    )
    for s in D:
        q = (
            L[(L.scenario == s) & (L.training_target == "counts")]
            .pivot(index="model", columns="features", values="R2")
            .reindex(columns=groups)
        )
        q.columns = labels
        fig()
        bar(q, "R2")
        zero()
        save(
            "07_Oracle",
            names[s] + " latent expected count accuracy",
            "Models trained on synthetic realized counts, evaluated against generating expected counts.",
            "Model",
            "Latent R²",
        )
    if len(manifest) != 82:
        raise ValueError("Expected 82 data-generated supplementary figures.")
    for idx in range(82, len(reference)):
        entry = reference.iloc[idx].to_dict()
        legacy = RESULTS / Path(entry["original_file"]).name
        if legacy.exists():
            shutil.copy2(legacy, OUTPUT / entry["file"])
            entry["provenance"] = "Legacy visualization generated by run_analysis.py"
        else:
            shutil.copy2(
                ROOT / "figures/supplementary" / entry["file"], OUTPUT / entry["file"]
            )
            entry["provenance"] = (
                "Archived original; unchanged (no legacy rerun image present)"
            )
        manifest.append(entry)
    pd.DataFrame(manifest).to_csv(OUTPUT / "manifest.csv", index=False)
    (OUTPUT / "CAPTIONS.md").write_text(
        "# Supplementary figures\n\n"
        + "\n\n".join(
            f"**Figure {r['figure']}. {r['title']}.** {r['caption']}\n\nFile: `{r['file']}`"
            for r in manifest
        )
        + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
