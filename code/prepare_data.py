from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
START = "2013-01-01"
END = "2019-12-31"
PARAMETERS = {
    88101: ("pm25_ug_m3", "Micrograms/cubic meter (LC)"),
    62101: ("temperature_mean_f", "Degrees Fahrenheit"),
    62201: ("humidity_mean_pct", "Percent relative humidity"),
}
BENCHMARK_FILES = {
    "PM25": "Suffolk_Asthma_Synthetic_PM25_Only_2013_2019_Lag3.csv",
    "All": "Suffolk_Asthma_Synthetic_PM25_Temperature_Humidity_2013_2019_Lag3.csv",
}


def aggregate_monitors(path):
    data = pd.read_csv(
        path, dtype={"state_code": str, "county_code": str, "site_num": str}
    )
    data["date_local"] = pd.to_datetime(data["date_local"], errors="raise")
    data = data.loc[
        data.state_code.eq("25")
        & data.county_code.eq("025")
        & data.date_local.between(START, END)
        & data.parameter_code.isin(PARAMETERS)
    ].copy()

    output = pd.DataFrame(index=pd.date_range(START, END, name="date"))
    for parameter, (name, units) in PARAMETERS.items():
        subset = data.loc[
            data.parameter_code.eq(parameter)
            & data.units_of_measure.eq(units)
            & data.observation_percent.ge(75)
            & data.arithmetic_mean.notna()
        ].copy()
        if parameter == 88101:
            subset = subset.loc[subset.arithmetic_mean.ge(0)].copy()
            subset["duration_rank"] = subset.sample_duration.map(
                {"24 HOUR": 0, "24-HR BLK AVG": 1, "1 HOUR": 2}
            ).fillna(3)
        else:
            subset["duration_rank"] = 0

        subset = subset.sort_values(
            [
                "date_local",
                "site_num",
                "poc",
                "duration_rank",
                "observation_percent",
                "source_member",
                "source_row",
            ],
            ascending=[True, True, True, True, False, True, True],
            kind="stable",
        ).drop_duplicates(["date_local", "site_num", "poc"])
        site = subset.groupby(["date_local", "site_num"]).arithmetic_mean.mean()
        daily = site.groupby(level=0).agg(["mean", "size"])
        output[name] = daily["mean"]
        output[f"{name}_site_count"] = daily["size"].reindex(output.index, fill_value=0)
    return output.reset_index()


def risk_components(d):
    pm = d.pm25_ug_m3.ffill()
    temp = d.temperature_mean_f.ffill()
    hum = d.humidity_mean_pct.ffill()
    if pd.concat([pm, temp, hum], axis=1).isna().any().any():
        raise ValueError("Leading missing observations cannot be forward-filled.")

    lag8 = pm.shift(1).rolling(8, min_periods=1).mean().fillna(pm)
    lag3 = pm.shift(3).fillna(pm.iloc[0])
    weighted = sum(
        w * pm.shift(i).fillna(pm.iloc[0])
        for i, w in enumerate([0.15, 0.20, 0.40, 0.25], 1)
    )
    t1 = temp.shift(1).fillna(temp)
    h1 = hum.shift(1).fillna(hum)
    phase = (d.date.dt.dayofyear - 1) / (365 + d.date.dt.is_leap_year.astype(int))

    return pd.DataFrame(
        {
            "pm25_simulation_ug_m3": pm,
            "temperature_simulation_f": temp,
            "humidity_simulation_pct": hum,
            "pm25_lagged_8day_mean": lag8,
            "pm25_lag3": lag3,
            "pm25_weighted_lag1_4": weighted,
            "pollution_risk_multiplier_weighted4": np.exp(
                np.log(1.023) / 10 * (weighted - 7.35)
            ),
            "pollution_risk_multiplier_mean8": np.exp(
                np.log(1.016) / 6.3 * (lag8 - 7.35)
            ),
            "temperature_lag1_f": t1,
            "humidity_lag1_pct": h1,
            "pollution_risk_multiplier": np.exp(np.log(1.023) / 10 * (lag3 - 7.35)),
            "temperature_risk_multiplier": np.exp(
                np.interp(
                    t1, [20, 40, 60, 80, 85, 95], np.log([1.20, 1.10, 1, 1, 1.10, 1.20])
                )
            ),
            "humidity_risk_multiplier": np.exp(
                np.interp(
                    h1, [25, 35, 45, 55, 70, 85], np.log([1.10, 1.05, 1, 1, 1.05, 1.10])
                )
            ),
            "seasonal_risk_multiplier": np.exp(
                np.interp(
                    phase,
                    [0, 0.125, 0.375, 0.625, 0.875, 1],
                    np.log([np.sqrt(1.1), 1, 1.05, 0.90, 1.10, np.sqrt(1.1)]),
                )
            ),
        },
        index=d.index,
    )


def allocate(dates, weights, totals, seed=42):
    rng = np.random.default_rng(seed)
    counts = np.zeros(len(dates), dtype=int)
    expected = np.zeros(len(dates))
    probability = np.zeros(len(dates))
    for year, total in sorted(totals.items()):
        mask = dates.dt.year.eq(year).to_numpy()
        w = np.asarray(weights)[mask]
        p = w / w.sum()
        cdf = np.cumsum(p)
        cdf[-1] = 1
        counts[mask] = np.bincount(
            np.searchsorted(cdf, rng.random(total), side="right"), minlength=len(p)
        )
        expected[mask] = total * p
        probability[mask] = p
    return counts, expected, probability


def generate_scenarios(environment, totals, output):
    reference_columns = pd.read_csv(
        ROOT / "data/synthetic" / BENCHMARK_FILES["All"], nrows=0
    ).columns
    risks = risk_components(environment)
    for scenario, filename in BENCHMARK_FILES.items():
        d = environment.copy()
        for name, flag in [
            ("pm25_ug_m3", "pm25"),
            ("temperature_mean_f", "temperature"),
            ("humidity_mean_pct", "humidity"),
        ]:
            d[f"{flag}_imputed_for_simulation"] = d[name].isna().astype(int)
        for column in risks:
            d[column] = risks[column]
        if scenario == "PM25":
            d["temperature_risk_multiplier"] = 1.0
            d["humidity_risk_multiplier"] = 1.0
        d["daily_risk_score"] = (
            d.pollution_risk_multiplier
            * d.temperature_risk_multiplier
            * d.humidity_risk_multiplier
            * d.seasonal_risk_multiplier
        )
        (
            d["synthetic_asthma_count"],
            d["expected_asthma_count"],
            d["annual_risk_probability"],
        ) = allocate(d.date, d.daily_risk_score, totals)
        d["simulation_seed"] = 42
        if d.groupby(d.date.dt.year).synthetic_asthma_count.sum().to_dict() != totals:
            raise ValueError("Annual count reconciliation failed.")
        d.loc[:, reference_columns].to_csv(
            output / filename, index=False, float_format="%.10g"
        )


def main():
    parser = ArgumentParser(
        description="Rebuild Suffolk County daily inputs and paired synthetic outcomes."
    )
    parser.add_argument(
        "--monitor-data",
        type=Path,
        default=ROOT / "data/raw/suffolk_aqs_daily_monitor_records_2013_2019.csv",
    )
    parser.add_argument(
        "--annual-counts",
        type=Path,
        default=ROOT / "data/raw/suffolk_annual_asthma_case_counts_2013_2023.csv",
    )
    parser.add_argument("--output", type=Path, default=ROOT / "reproduced/data")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    environment = aggregate_monitors(args.monitor_data)
    observed_path = args.output / "suffolk_daily_environment_2013_2019.csv"
    environment.to_csv(observed_path, index=False, float_format="%.10g")
    environment = pd.read_csv(observed_path, parse_dates=["date"])
    annual = pd.read_csv(args.annual_counts).query("included_in_benchmark == 1")
    totals = annual.set_index("year").case_count.to_dict()
    generate_scenarios(environment, totals, args.output)


if __name__ == "__main__":
    main()
