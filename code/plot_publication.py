from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle, Patch
from matplotlib.colors import LinearSegmentedColormap
from argparse import ArgumentParser

BASE = Path(__file__).resolve().parents[1]


def main():
    parser = ArgumentParser(description="Generate the four publication figures.")
    parser.add_argument("--data-dir", type=Path, default=BASE / "data/synthetic")
    parser.add_argument("--results-dir", type=Path, default=BASE / "results")
    parser.add_argument(
        "--output", type=Path, default=BASE / "reproduced/figures/publication"
    )
    args = parser.parse_args()
    ROOT = args.output
    DATA = args.data_dir
    RES = args.results_dir

    def read(name):
        return pd.read_csv(RES / (name + ".csv"))

    F = read("model_metrics").query("split=='holdout'")
    P = read("daily_predictions")
    P.date = pd.to_datetime(P.date)
    B = read("paired_bootstrap")
    S = read("monte_carlo_summary")
    MC = read("monte_carlo_runs")
    O = read("oracle")
    D = pd.read_csv(next(DATA.glob("*Humidity*Lag3.csv")), parse_dates=["date"])
    INK = "#153749"
    NAVY = "#174D68"
    TEAL = "#087F86"
    MID = "#428D9F"
    SKY = "#94C7CC"
    PALE = "#E7F4F4"
    NEUTRAL = "#9BABB3"
    DARKGRAY = "#647985"
    GRID = "#DCE6E8"
    WHITE = "#FFFFFF"
    SC = ["PM25", "All"]
    SN = ["PM-only", "Multifactor"]
    CS = [NAVY, TEAL]
    MODELS = ["Poisson", "Ridge", "RF", "NB"]
    ML = ["Poisson", "Ridge", "Random forest", "Neg. binomial"]
    G = ["calendar", "trend_calendar", "trend_PM25", "trend_all"]
    GN = ["Calendar", "+ Trend", "+ PM₂.₅", "+ Weather"]
    LAGS = ["lag3", "weighted4", "mean8"]
    LN = ["Lag 3", "Weighted 1–4", "Mean 8"]
    LC = [NAVY, TEAL, MID]
    ST = [0, 0.5, 1, 1.5]
    CM = LinearSegmentedColormap.from_list(
        "Ocean", ["#F1F7F7", "#C9E7E8", "#78BAC1", "#278995", "#174D68"]
    )
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.5,
            "axes.labelsize": 10.8,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": DARKGRAY,
            "ytick.color": DARKGRAY,
            "axes.edgecolor": GRID,
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": True,
            "xtick.major.size": 3,
            "ytick.major.size": 0,
            "legend.frameon": False,
            "legend.fontsize": 9.0,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "pdf.fonttype": 42,
            "svg.fonttype": "none",
            "savefig.facecolor": "white",
        }
    )

    def fig(h=6.4):
        return plt.figure(figsize=(12, h))

    def panel(ax, letter, title):
        ax.annotate(
            letter,
            (0, 1),
            xycoords="axes fraction",
            xytext=(0, 8),
            textcoords="offset points",
            color=TEAL,
            fontweight="bold",
            fontsize=13,
            va="bottom",
            ha="left",
        )

    def grid(ax, axis="y"):
        ax.set_axisbelow(True)
        ax.grid(axis=axis, color=GRID, linewidth=0.75)

    def zero(ax, axis="y"):
        (ax.axhline if axis == "y" else ax.axvline)(
            0, color=DARKGRAY, lw=1, ls=(0, (3, 3)), zorder=1
        )

    def note(f, s):
        f.text(0.044, 0.026, s, color=DARKGRAY, fontsize=9.0, ha="left", va="bottom")

    def leg(f, handles, labels, y=0.078):
        f.legend(
            handles,
            labels,
            loc="center",
            bbox_to_anchor=(0.53, y),
            ncol=len(labels),
            handlelength=2,
            handletextpad=0.6,
            columnspacing=1.9,
        )

    def l(c, mark=None, ls="-"):
        return Line2D([0], [0], color=c, lw=2, marker=mark, ms=5, ls=ls)

    def save(f, name):
        for typ in ["PDF", "SVG", "PNG"]:
            (ROOT / typ.lower()).mkdir(exist_ok=True, parents=True)
            f.savefig(
                ROOT / typ.lower() / (name + "." + typ.lower()),
                dpi=450 if typ == "PNG" else None,
            )
        plt.close(f)

    f = fig(6.25)
    gs = f.add_gridspec(
        2,
        2,
        left=0.095,
        right=0.964,
        bottom=0.16,
        top=0.92,
        width_ratios=[0.97, 1.13],
        height_ratios=[0.85, 1.2],
        wspace=0.43,
        hspace=0.56,
    )
    ax = f.add_subplot(gs[0, 0])
    panel(ax, "A", "Annual asthma ED visit totals")
    ann = D.groupby(D.date.dt.year).synthetic_asthma_count.sum()
    ax.axvspan(2017.5, 2019.35, color=PALE, zorder=0)
    ax.plot(ann.index, ann.values / 1000, "o-", color=NAVY, lw=2.3, ms=5)
    for x, y in ann.items():
        ax.annotate(
            f"{y:,}",
            (x, y / 1000),
            xytext=(0, 7),
            textcoords="offset points",
            ha="center",
            fontsize=8.2,
            color=INK,
        )
    ax.set_xlim(2012.7, 2019.4)
    ax.set_ylim(5.25, 7.72)
    ax.set_xticks(ann.index)
    ax.set_ylabel("Annual ED visits (thousands)")
    grid(ax)
    ax.text(
        2018.37, 7.53, "Holdout", ha="center", fontsize=9, color=TEAL, fontweight="bold"
    )
    ax.text(
        2013.0,
        5.49,
        "−21.4% from 2013 to 2019",
        fontsize=9.5,
        fontweight="bold",
        color=NAVY,
    )
    ax = f.add_subplot(gs[1, 0])
    panel(ax, "B", "Monthly means of daily counts")
    q = P.query(
        "scenario=='All' and model=='Poisson' and features in ['calendar','trend_calendar']"
    ).pivot(index="date", columns="features", values="pred")
    q["actual"] = (
        P.query("scenario=='All' and model=='Poisson' and features=='calendar'")
        .set_index("date")
        .actual
    )
    q = q.resample("MS").mean()
    ax.fill_between(q.index, q.actual, q.calendar, color=SKY, alpha=0.2, zorder=0)
    ax.plot(
        q.index, q.actual, color=INK, marker="o", ms=3, lw=1.3, label="Synthetic count"
    )
    ax.plot(q.index, q.calendar, color=MID, lw=2, ls="--", label="Calendar")
    ax.plot(q.index, q.trend_calendar, color=TEAL, lw=2.35, label="+ Trend")
    ax.set_ylabel("Monthly mean of daily visits")
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=5))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    grid(ax)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=3,
        fontsize=8.3,
        handlelength=1.5,
        handletextpad=0.4,
        columnspacing=0.9,
    )
    ax = f.add_subplot(gs[:, 1])
    panel(ax, "C", "Model × feature-set performance")
    mae = []
    r2 = []
    for s in SC:
        q = F.query("scenario==@s and features in @G").set_index(["model", "features"])
        mae.extend([[q.loc[(m, g), "MAE"] for g in G] for m in MODELS])
        r2.extend([[q.loc[(m, g), "R2"] for g in G] for m in MODELS])
    mae = np.array(mae)
    r2 = np.array(r2)
    v = np.insert(mae, 4, np.nan, axis=0)
    v2 = np.insert(r2, 4, np.nan, axis=0)
    im = ax.imshow(
        v,
        cmap=CM.reversed(),
        vmin=3.45,
        vmax=4.46,
        aspect="auto",
        interpolation="nearest",
    )
    for i in range(9):
        if i == 4:
            continue
        for j in range(4):
            color = im.cmap(im.norm(v[i, j]))
            lum = 0.3 * color[0] + 0.59 * color[1] + 0.11 * color[2]
            tc = "white" if lum < 0.48 else INK
            ax.text(
                j,
                i - 0.13,
                f"{v[i, j]:.3f}",
                ha="center",
                va="center",
                color=tc,
                fontweight="bold",
                fontsize=10,
            )
            ax.text(
                j,
                i + 0.23,
                f"R² {v2[i, j]:+.3f}",
                ha="center",
                va="center",
                color=tc,
                fontsize=8,
            )
    for base in [0, 5]:
        a = v[base : base + 4]
        i, j = np.unravel_index(np.argmin(a), a.shape)
        ax.add_patch(
            Rectangle(
                (j - 0.48, base + i - 0.48), 0.96, 0.96, fill=False, ec=INK, lw=3.5
            )
        )
        ax.add_patch(
            Rectangle(
                (j - 0.445, base + i - 0.445), 0.89, 0.89, fill=False, ec=WHITE, lw=1.5
            )
        )
    ax.set_xticks(range(4), GN, fontsize=9)
    ax.set_yticks(
        [0, 1, 2, 3, 5, 6, 7, 8],
        [
            s + " · " + m
            for s in ["PM-only", "Multi"]
            for m in ["Poisson", "Ridge", "RF", "NB"]
        ],
        fontsize=8.6,
    )
    ax.tick_params(axis="both", length=0)
    ax.set_xticks(np.arange(-0.5, 4, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 9, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.4)
    ax.tick_params(which="minor", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.text(
        0.0,
        -0.09,
        "Cell: MAE (visits/day) and R²  |  darker = lower MAE",
        transform=ax.transAxes,
        fontsize=9,
        color=DARKGRAY,
    )
    ax.text(
        0.0,
        -0.126,
        "Outlined: minimum MAE in each scenario",
        transform=ax.transAxes,
        fontsize=9,
        color=DARKGRAY,
    )
    note(
        f,
        "Synthetic daily holdout: n = 730 per scenario. Seasonal baseline MAE: PM-only 4.386; multifactor 4.281.",
    )
    save(f, "Figure_01_Trend_and_Model_Performance")
    f = fig(5.3)
    gs = f.add_gridspec(
        1,
        3,
        left=0.17,
        right=0.965,
        bottom=0.27,
        top=0.9,
        wspace=0.37,
        width_ratios=[1.1, 1, 1],
    )
    comps = [
        "calendar -> trend_calendar",
        "trend_calendar -> trend_PM25",
        "trend_PM25 -> trend_all",
    ]
    ttl = ["Add secular trend", "Add lag-3 PM₂.₅", "Add lag-1 weather"]
    ranges = [(-0.04, 1.035), (-0.054, 0.026), (-0.19, 0.082)]
    for j, (co, t, lim) in enumerate(zip(comps, ttl, ranges)):
        ax = f.add_subplot(gs[0, j])
        panel(ax, "ABC"[j], t)
        ax.set_xlim(*lim)
        ax.set_ylim(-0.68, 3.68)
        zero(ax, "x")
        grid(ax, "x")
        for i, m in enumerate(MODELS):
            y = 3 - i
            if i % 2 == 0:
                ax.axhspan(y - 0.39, y + 0.39, color=PALE, alpha=0.6, zorder=0)
            for k, s in enumerate(SC):
                r = B.query("scenario==@s and model==@m and comparison==@co").iloc[0]
                yy = y + (0.16 if k == 0 else -0.16)
                filled = not r.CI_low <= 0 <= r.CI_high
                ax.errorbar(
                    r.MAE_gain,
                    yy,
                    xerr=[[r.MAE_gain - r.CI_low], [r.CI_high - r.MAE_gain]],
                    fmt=["o", "D"][k],
                    ms=5.7,
                    lw=1.7,
                    capsize=2.8,
                    color=CS[k],
                    mfc=CS[k] if filled else WHITE,
                    mec=CS[k],
                    mew=1.4,
                    zorder=3,
                )
        ax.set_yticks([3, 2, 1, 0], ML if j == 0 else [""] * 4)
        ax.set_xlabel("MAE reduction (visits/day)\n" + t, linespacing=1.3)
        ax.xaxis.set_major_locator(mt.MaxNLocator(4))
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        r = B.query("scenario=='All' and model=='Poisson' and comparison==@co").iloc[0]
    leg(
        f,
        [
            l(NAVY, "o", ""),
            l(TEAL, "D", ""),
            Line2D([0], [0], marker="o", mfc="white", mec=DARKGRAY, ls="", ms=6),
        ],
        ["PM-only", "Multifactor", "Interval includes zero"],
        y=0.092,
    )
    note(
        f,
        "ΔMAE = MAE before − MAE after; positive = lower error. 95% CIs: 2,000 circular 14-day block-bootstrap draws; axes differ.",
    )
    save(f, "Figure_02_Paired_Feature_Ablation")
    f = fig(4.15)
    gs = f.add_gridspec(
        1, 3, left=0.09, right=0.965, bottom=0.32, top=0.87, wspace=0.38
    )
    rng = np.random.default_rng(817)
    ymax = max(abs(MC.weather_gain.min()), abs(MC.weather_gain.max())) * 1.11
    for i, lag in enumerate(LAGS):
        ax = f.add_subplot(gs[0, i])
        panel(ax, "ABC"[i], LN[i] + " · generating kernel")
        for k, v in enumerate(ST):
            values = MC.query(
                "lag==@lag and weather_strength==@v"
            ).weather_gain.to_numpy()
            s = S.query("lag==@lag and weather_strength==@v").iloc[0]
            ax.scatter(
                k + rng.uniform(-0.1, 0.1, len(values)) - 0.13,
                values,
                s=9,
                c=LC[i],
                alpha=0.3,
                edgecolors="none",
                zorder=2,
            )
            violin = ax.violinplot(
                values,
                [k + 0.09],
                widths=0.31,
                showmeans=False,
                showextrema=False,
                showmedians=False,
            )
            for body in violin["bodies"]:
                body.set_facecolor(SKY)
                body.set_edgecolor(LC[i])
                body.set_alpha(0.38)
            ax.errorbar(
                k + 0.09,
                s.mean_weather_gain,
                yerr=[
                    [s.mean_weather_gain - s.MC_CI_low],
                    [s.MC_CI_high - s.mean_weather_gain],
                ],
                fmt="D",
                ms=4.8,
                lw=1.45,
                capsize=3,
                color=LC[i],
                zorder=4,
            )
        ax.set_ylim(-ymax, ymax)
        ax.set_xlim(-0.45, 3.45)
        ax.set_xticks(range(4), ["0", "0.5", "1", "1.5"])
        ax.set_xlabel("Weather strength, a\n" + LN[i] + " kernel", linespacing=1.3)
        if i == 0:
            ax.set_ylabel("Weather ΔMAE (visits/day)")
        else:
            ax.set_yticklabels([])
        zero(ax)
        grid(ax)
        ax.axvspan(1.72, 2.28, color=PALE, alpha=0.55, zorder=0)
    leg(
        f,
        [
            Line2D([0], [0], marker="o", mfc=MID, mec="none", alpha=0.55, ls="", ms=5),
            Patch(facecolor=SKY, edgecolor=MID, alpha=0.38),
            l(TEAL, "D", ""),
        ],
        [
            "Individual simulated runs",
            "Seed-level distribution",
            "Mean ± 95% MC interval",
        ],
        y=0.113,
    )
    note(
        f,
        "600 Ridge runs (3 kernels × 4 weather strengths × 50 seeds); positive ΔMAE = lower error. Intervals reflect simulation repetitions.",
    )
    save(f, "Figure_04_Monte_Carlo_Sensitivity")
    f = fig(4.3)
    gs = f.add_gridspec(
        1,
        2,
        left=0.108,
        right=0.967,
        bottom=0.265,
        top=0.875,
        wspace=0.4,
        width_ratios=[0.86, 1.14],
    )
    ax = f.add_subplot(gs[0, 0])
    panel(ax, "A", "Empirical prediction vs. oracle")
    for k, s in enumerate(SC):
        r = O.query("scenario==@s and period=='holdout'").iloc[0]
        y = 1 - k
        values = [
            F.query("scenario==@s").R2.max(),
            r.realized_oracle_R2,
            r.population_oracle_R2,
        ]
        ax.plot([values[0], values[-1]], [y, y], color=SKY, lw=3)
        for j, (v, col, mark) in enumerate(
            zip(values, [NAVY, MID, TEAL], ["s", "^", "o"])
        ):
            ax.scatter(v, y, color=col, marker=mark, s=66, zorder=3)
            ax.annotate(
                f"{v:.3f}",
                (v, y),
                xytext=(0, 12 if j != 1 else -16),
                textcoords="offset points",
                ha="center",
                fontsize=9,
                color=col,
                fontweight="bold",
            )
    ax.set_yticks([1, 0], SN)
    ax.set_xlim(-0.01, 0.16)
    ax.set_ylim(-0.5, 1.5)
    ax.set_xlabel("Holdout R²")
    zero(ax, "x")
    grid(ax, "x")
    ax.legend(
        [l(NAVY, "s", ""), l(MID, "^", ""), l(TEAL, "o", "")],
        ["Best empirical", "Realized oracle", "Population oracle"],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.22),
        ncol=3,
        fontsize=8.4,
        handletextpad=0.42,
        handlelength=1.1,
        columnspacing=0.9,
    )
    ax = f.add_subplot(gs[0, 1])
    panel(ax, "B", "First 90 holdout days · multifactor")
    q = (
        P.query("scenario=='All' and model=='Ridge' and features=='trend_calendar'")
        .sort_values("date")
        .iloc[:90]
    )
    ax.plot(
        q.date,
        q.actual,
        c=NEUTRAL,
        lw=0.8,
        marker=".",
        ms=4,
        alpha=0.85,
        label="Synthetic daily count",
    )
    ax.plot(q.date, q.expected, c=TEAL, lw=2.2, label="Generating mean")
    ax.plot(q.date, q.pred, c=NAVY, lw=2.0, ls="--", label="Ridge forecast")
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_ylabel("Daily visits · multifactor")
    grid(ax)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.22),
        ncol=3,
        fontsize=8.5,
        handlelength=1.6,
        handletextpad=0.5,
        columnspacing=1.1,
    )
    note(
        f,
        "Population oracle R² = Var(μ) / [Var(μ) + E(Np(1−p))]. Conditional simulation benchmark, not a strict finite-sample bound.",
    )
    save(f, "Figure_05_Oracle_and_Latent_Signal")


if __name__ == "__main__":
    main()
