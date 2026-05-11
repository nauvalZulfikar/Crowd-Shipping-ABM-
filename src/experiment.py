"""450-run parameter sweep across reward and supply density.

Grid: reward_mean ∈ {10..50 step 5}  ×  n_passengers ∈ {20..100 step 20}  ×  10 reps.
Each simulation runs 30 steps; outcome = end-of-run acceptance_rate.
"""

from __future__ import annotations

import itertools
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from src.model import CrowdShippingModel

REWARDS = [10, 15, 20, 25, 30, 35, 40, 45, 50]
N_PASSENGERS = [20, 40, 60, 80, 100]
N_REPS = 10
N_STEPS = 30

ROOT = Path(__file__).parent.parent
OUTPUT = ROOT / "experiments" / "results.csv"


def run_one(reward_mean: int, n_pax: int, rep: int) -> dict:
    seed = 10000 * reward_mean + 100 * n_pax + rep
    model = CrowdShippingModel(
        n_passengers=n_pax,
        reward_mean_target=float(reward_mean),
        seed=seed,
    )
    for _ in range(N_STEPS):
        model.step()
    m = model.metrics()
    return {
        "reward_mean_target": reward_mean,
        "n_passengers": n_pax,
        "rep": rep,
        "seed": seed,
        "total_parcels": m["total_parcels"],
        "assigned": m["assigned"],
        "delivered": m["delivered"],
        "acceptance_rate": m["acceptance_rate"],
        "delivery_rate": m["delivery_rate"],
    }


def run_sweep() -> pd.DataFrame:
    rows = []
    combos = list(itertools.product(REWARDS, N_PASSENGERS, range(N_REPS)))
    for reward, n_pax, rep in tqdm(combos, desc="Sweeping"):
        rows.append(run_one(reward, n_pax, rep))
    return pd.DataFrame(rows)


def main() -> None:
    print(f"Running {len(REWARDS) * len(N_PASSENGERS) * N_REPS} simulations...")
    df = run_sweep()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False)
    print(f"\nSaved {len(df)} rows to {OUTPUT}")

    summary = (
        df.groupby(["reward_mean_target", "n_passengers"])
        .acceptance_rate.agg(["mean", "std"])
        .reset_index()
    )
    print("\nSummary (mean ± std per cell):")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
