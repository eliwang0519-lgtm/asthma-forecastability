from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATES = pd.Series(pd.date_range("2013-01-01", "2019-12-31"), name="date")
OBSERVED = ["pm25_ug_m3", "temperature_mean_f", "humidity_mean_pct"]
RESULT_ROWS = {
    "aggregated_daily_forecasts.csv": 64,
    "daily_predictions.csv": 23360,
    "latent_metrics.csv": 48,
    "model_metrics.csv": 108,
    "monte_carlo_runs.csv": 600,
    "monte_carlo_summary.csv": 12,
    "oracle.csv": 4,
    "paired_bootstrap.csv": 24,
    "period_ahead_metrics.csv": 12,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compare(reference, candidate, rtol, atol):
    expected = pd.read_csv(reference)
    actual = pd.read_csv(candidate)
    require(set(expected.columns) == set(actual.columns), f"{candidate}: columns")
    actual = actual[expected.columns]
    require(expected.shape == actual.shape, f"{candidate}: dimensions")
    numeric = expected.select_dtypes(include="number").columns
    other = expected.columns.difference(numeric)
    require(expected[other].equals(actual[other]), f"{candidate}: nonnumeric values")
    require(
        np.allclose(
            expected[numeric], actual[numeric], rtol=rtol, atol=atol, equal_nan=True
        ),
        f"{candidate}: numerical values differ beyond tolerance",
    )
    if "synthetic_asthma_count" in expected:
        require(
            expected.synthetic_asthma_count.equals(actual.synthetic_asthma_count),
            f"{candidate}: sampled daily counts",
        )


def validate_data(reproduced_data):
    raw = pd.read_csv(ROOT / "data/raw/suffolk_aqs_daily_monitor_records_2013_2019.csv")
    require(len(raw) == 26135, "Monitor record count")
    require(raw.state_code.eq(25).all() and raw.county_code.eq(25).all(), "County")
    require(set(raw.parameter_code) == {88101, 62101, 62201}, "EPA parameters")
    require(raw.source_member.nunique() == 21, "Expected 21 county source files")
    annual = pd.read_csv(
        ROOT / "data/raw/suffolk_annual_asthma_case_counts_2013_2023.csv"
    )
    totals = annual.query("included_in_benchmark == 1").set_index("year").case_count
    require(
        totals.to_dict()
        == dict(zip(range(2013, 2020), [7176, 7254, 7192, 6667, 6327, 6009, 5642])),
        "Annual totals",
    )
    processed = ROOT / "data/processed/suffolk_daily_environment_2013_2019.csv"
    observed = pd.read_csv(processed, parse_dates=["date"])
    require(observed.date.equals(DATES), "Observed date range")
    require(
        observed[OBSERVED].isna().sum().tolist() == [14, 1, 1], "Missing observations"
    )
    files = sorted((ROOT / "data/synthetic").glob("*.csv"))
    require(len(files) == 2, "Two scenarios")
    for file in files:
        data = pd.read_csv(file, parse_dates=["date"])
        require(data.shape == (2556, 29), f"{file}: dimensions")
        require(data.date.equals(DATES), f"{file}: chronological dates")
        require(data[list(observed)].equals(observed), f"{file}: shared observations")
        counts = data.synthetic_asthma_count
        require(
            counts.ge(0).all() and counts.mod(1).eq(0).all(), f"{file}: integer counts"
        )
        year = data.date.dt.year
        require(
            counts.groupby(year).sum().to_dict() == totals.to_dict(),
            f"{file}: annual sums",
        )
        require(
            np.allclose(data.annual_risk_probability.groupby(year).sum(), 1, atol=1e-8),
            f"{file}: annual probability sums",
        )
        require(
            np.allclose(
                data.expected_asthma_count,
                data.annual_risk_probability * year.map(totals),
                rtol=1e-7,
            ),
            f"{file}: latent expectations",
        )
        if reproduced_data is not None:
            compare(file, reproduced_data / file.name, rtol=1e-7, atol=1e-9)
    if reproduced_data is not None:
        compare(processed, reproduced_data / processed.name, rtol=1e-7, atol=1e-9)


def validate_results(reproduced_results):
    for name, rows in RESULT_ROWS.items():
        original = ROOT / "results" / name
        require(len(pd.read_csv(original)) == rows, f"{name}: row count")
        if reproduced_results is not None:
            compare(original, reproduced_results / name, rtol=1e-8, atol=1e-8)


def validate_figures():
    supplementary = ROOT / "figures/supplementary"
    manifest = pd.read_csv(supplementary / "manifest.csv")
    require(
        manifest.figure.tolist() == [f"S{i:02d}" for i in range(1, 88)],
        "Figure identifiers",
    )
    require(manifest.file.is_unique, "Duplicate supplementary figure file name")
    require(
        set(manifest.file) == {p.name for p in supplementary.glob("*.png")},
        "Supplementary manifest",
    )
    publication = ROOT / "figures/publication"
    stems = {p.stem for p in (publication / "png").glob("*.png")}
    require(len(stems) == 4, "Publication figure count")
    for extension in ("pdf", "svg"):
        require(
            {p.stem for p in (publication / extension).glob(f"*.{extension}")} == stems,
            f"Publication {extension} files",
        )


def main():
    parser = ArgumentParser(
        description="Validate the archived data, results and figure manifest."
    )
    parser.add_argument("--reproduced-data", type=Path)
    parser.add_argument(
        "--reproduced-results",
        type=Path,
        help="Compare results from the archived synthetic inputs.",
    )
    args = parser.parse_args()
    validate_data(args.reproduced_data)
    validate_results(args.reproduced_results)
    validate_figures()


if __name__ == "__main__":
    main()
