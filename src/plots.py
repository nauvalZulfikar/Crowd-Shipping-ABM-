"""Generate heatmap, reward-curves, and findings.md from experiment results."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "experiments" / "results.csv"
FIGURES = ROOT / "figures"


def load() -> pd.DataFrame:
    if not RESULTS.exists():
        raise FileNotFoundError(
            f"Run `python -m src.experiment` first to generate {RESULTS}"
        )
    return pd.read_csv(RESULTS)


def heatmap(df: pd.DataFrame) -> None:
    pivot = (
        df.pivot_table(
            index="n_passengers",
            columns="reward_mean_target",
            values="acceptance_rate",
            aggfunc="mean",
        )
        .sort_index(ascending=False)
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.heatmap(
        pivot,
        annot=True,
        fmt=".2f",
        cmap="viridis",
        cbar_kws={"label": "Mean acceptance rate"},
        ax=ax,
    )
    ax.set_title("Crowd-shipping acceptance rate — sweep over reward × supply density\n"
                 "(450 simulations · 10 replications per cell · 30 steps each)")
    ax.set_xlabel("Reward mean target (£)")
    ax.set_ylabel("Number of passengers (supply density)")
    FIGURES.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(FIGURES / "heatmap.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def reward_curves(df: pd.DataFrame) -> None:
    agg = (
        df.groupby(["reward_mean_target", "n_passengers"])
        .acceptance_rate.agg(["mean", "std"])
        .reset_index()
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    palette = sns.color_palette("crest", n_colors=agg["n_passengers"].nunique())
    for color, (n_pax, grp) in zip(palette, agg.groupby("n_passengers")):
        ax.errorbar(
            grp["reward_mean_target"],
            grp["mean"],
            yerr=grp["std"],
            marker="o",
            capsize=3,
            color=color,
            label=f"n_pax = {n_pax}",
            linewidth=1.6,
        )
    ax.set_xlabel("Reward mean target (£)")
    ax.set_ylabel("Mean acceptance rate (± 1 SD)")
    ax.set_title("Crowd-shipper acceptance by reward target and supply density\n"
                 "Offered and minimum reward rise together, so this is not a test of pay")
    ax.legend(title="Supply density", loc="lower right")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIGURES / "reward_curves.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def findings(df: pd.DataFrame) -> None:
    by_reward = df.groupby("reward_mean_target").acceptance_rate.mean()
    by_supply = df.groupby("n_passengers").acceptance_rate.mean()
    cell_sd = df.groupby(["reward_mean_target", "n_passengers"]).acceptance_rate.std().mean()

    text = f"""# Findings: Crowd-Shipping ABM Sweep

Auto-generated from `experiments/results.csv` ({len(df)} runs, 10 reps x {by_reward.size} x {by_supply.size} cells).

## 1. Driver supply

Mean acceptance rises from **{by_supply.min():.1%}** with {by_supply.idxmin()} passengers to **{by_supply.max():.1%}**
with {by_supply.idxmax()} passengers.

## 2. Reward level

Mean acceptance stays between **{by_reward.min():.1%}** and **{by_reward.max():.1%}** across the reward levels, with no
consistent trend. Runs at the same setting vary by {cell_sd * 100:.0f} percentage points (average
standard deviation).

**This does not show that pay is unimportant.** `reward_mean_target` sets both the
minimum reward that passengers ask for (mean = target) and the reward that parcels offer
(mean = target + 10). The two rise together, so the gap between them stays the same and
the sweep cannot measure the effect of pay.

## 3. Next step

Hold the passengers' minimum reward fixed, vary only the reward offered, and run the sweep again.
"""

    FIGURES.mkdir(exist_ok=True)
    (FIGURES / "findings.md").write_text(text, encoding="utf-8")


def main() -> None:
    df = load()
    heatmap(df)
    reward_curves(df)
    findings(df)
    print(f"Wrote {FIGURES / 'heatmap.png'}")
    print(f"Wrote {FIGURES / 'reward_curves.png'}")
    print(f"Wrote {FIGURES / 'findings.md'}")


if __name__ == "__main__":
    main()
