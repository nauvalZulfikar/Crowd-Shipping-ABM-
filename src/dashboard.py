"""Single-page Streamlit dashboard for the Crowd-Shipping ABM.

Sidebar: model parameters.
Main: live simulation runner + reward-supply sweep + saturation visualisations.

Run with:
    streamlit run src/dashboard.py
"""

from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import itertools
import random

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from src.model import CrowdShippingModel

st.set_page_config(
    page_title="Crowd-Shipping ABM — Reward-Acceptance Sweep",
    page_icon="🐜",
    layout="wide",
)


def sidebar_controls() -> dict:
    st.sidebar.title("🐜 Crowd-Shipping ABM")
    st.sidebar.caption("Aston PhD application prototype — p196342")

    st.sidebar.markdown("### Model parameters")
    n_passengers = st.sidebar.slider("Number of passengers", 10, 200, 50, 10)
    reward_mean = st.sidebar.slider("Reward mean target (£)", 5, 60, 25, 1)
    parcel_lambda = st.sidebar.slider("Parcel arrival rate (λ)", 0.5, 5.0, 2.0, 0.5)
    n_steps = st.sidebar.slider("Steps per simulation", 5, 60, 20, 5)
    seed = st.sidebar.number_input("Random seed", 1, 9999, 42)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Jump to section")
    st.sidebar.markdown(
        """
- [▶ Single Simulation](#single-simulation)
- [🎯 Reward × Supply Sweep](#sweep)
- [📊 Saturation Analysis](#saturation)
- [ℹ️ About](#about)
"""
    )
    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Companion repos:\n"
        "- [Mini Digital Twin](https://github.com/nauvalZulfikar/Mini-Digital-Twin)\n"
        "- [LLM Shipper Profiles](https://github.com/nauvalZulfikar/LLM-Shipper-Profiles-)\n"
        "- [VRP-MILP](https://github.com/nauvalZulfikar/VRP-MILP)"
    )
    return {
        "n_passengers": n_passengers,
        "reward_mean": reward_mean,
        "parcel_lambda": parcel_lambda,
        "n_steps": n_steps,
        "seed": seed,
    }


def section_header() -> None:
    st.title("🐜 Crowd-Shipping ABM")
    st.markdown(
        "**Agent-based simulation** of crowd-shipper decision behaviour with systematic "
        "parameter sweep characterising the reward-supply response surface."
    )
    st.caption(
        "Built for **Aston PhD application p196342** · Supervisors Dr. Sajadi & Dr. Al-Bazi · "
        "Aston Business School (Operations & SCM)"
    )
    st.divider()


def run_single(params: dict) -> tuple[CrowdShippingModel, list[dict]]:
    random.seed(params["seed"])
    model = CrowdShippingModel(
        n_passengers=params["n_passengers"],
        reward_mean_target=float(params["reward_mean"]),
        parcel_arrival_lambda=float(params["parcel_lambda"]),
        seed=params["seed"],
    )
    history = []
    for _ in range(params["n_steps"]):
        model.step()
        m = model.metrics()
        history.append({"step": m["step"], "acceptance_rate": m["acceptance_rate"], "delivery_rate": m["delivery_rate"]})
    return model, history


def section_single(params: dict) -> None:
    st.header("▶ Single Simulation", anchor="single-simulation")
    st.caption(
        "Run one ABM simulation with the sidebar parameters and observe acceptance + delivery rate over time."
    )

    if st.button("▶ Run simulation", type="primary", key="single_run"):
        with st.spinner(f"Running {params['n_steps']}-step simulation..."):
            model, history = run_single(params)
        st.session_state.single_model = model
        st.session_state.single_history = pd.DataFrame(history)
        st.success(f"Completed {params['n_steps']} ticks.")

    if "single_history" not in st.session_state:
        st.info("Click **▶ Run simulation** to step the model.")
        st.divider()
        return

    df = st.session_state.single_history
    m = st.session_state.single_model.metrics()
    cols = st.columns(4)
    cols[0].metric("Step", m["step"])
    cols[1].metric("Total parcels", m["total_parcels"])
    cols[2].metric("Acceptance", f"{m['acceptance_rate']:.1%}")
    cols[3].metric("Delivery", f"{m['delivery_rate']:.1%}")

    fig = px.line(
        df, x="step", y=["acceptance_rate", "delivery_rate"],
        labels={"value": "Rate", "variable": "Metric"},
        markers=True,
        title="Acceptance + delivery rate over time",
    )
    fig.update_yaxes(tickformat=".0%")
    fig.update_layout(height=320)
    st.plotly_chart(fig, use_container_width=True)
    st.divider()


def _trigger_sweep() -> None:
    st.session_state.sweep_should_run = True


def section_sweep(params: dict) -> None:
    st.header("🎯 Reward × Supply Sweep", anchor="sweep")
    st.caption(
        "Systematic parameter sweep across reward and supply density. Each cell averages "
        "across multiple replications to characterise the response surface."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        r_min = st.number_input("Reward min (£)", 5, 50, 10, 5, key="sw_rmin")
        r_max = st.number_input("Reward max (£)", 10, 80, 50, 5, key="sw_rmax")
    with col2:
        p_min = st.number_input("n_pax min", 10, 200, 30, 10, key="sw_pmin")
        p_max = st.number_input("n_pax max", 20, 300, 100, 10, key="sw_pmax")
    with col3:
        n_reward_steps = st.number_input("Reward grid points", 3, 12, 5, 1, key="sw_rsteps")
        n_pax_steps = st.number_input("Supply grid points", 2, 8, 4, 1, key="sw_psteps")
        reps = st.number_input("Replications per cell", 1, 10, 3, 1, key="sw_reps")

    st.button("▶ Run sweep", type="primary", key="sweep_btn", on_click=_trigger_sweep)

    if st.session_state.get("sweep_should_run", False):
        st.session_state.sweep_should_run = False

        rewards = np.linspace(r_min, r_max, n_reward_steps)
        n_paxs = np.linspace(p_min, p_max, n_pax_steps).astype(int)
        total = len(rewards) * len(n_paxs) * reps

        progress = st.progress(0.0)
        rows = []
        for i, (r, n_pax, rep) in enumerate(itertools.product(rewards, n_paxs, range(reps))):
            random.seed(int(r * 1000 + n_pax * 10 + rep))
            model = CrowdShippingModel(
                n_passengers=int(n_pax),
                reward_mean_target=float(r),
                seed=int(r * 1000 + n_pax * 10 + rep),
            )
            for _ in range(params["n_steps"]):
                model.step()
            m = model.metrics()
            rows.append({
                "reward": float(r),
                "n_passengers": int(n_pax),
                "rep": rep,
                "acceptance_rate": m["acceptance_rate"],
                "delivery_rate": m["delivery_rate"],
            })
            progress.progress((i + 1) / total)
        progress.empty()

        df = pd.DataFrame(rows)
        agg = (
            df.groupby(["reward", "n_passengers"])
            .agg(mean_acc=("acceptance_rate", "mean"), std_acc=("acceptance_rate", "std"))
            .reset_index()
        )
        st.session_state.sweep_df = df
        st.session_state.sweep_agg = agg
        st.success(f"Completed {total} simulations.")

    if "sweep_agg" not in st.session_state:
        st.info("Click **▶ Run sweep** to compute the response surface.")
        st.divider()
        return

    agg = st.session_state.sweep_agg

    st.markdown("#### Heatmap — acceptance × (reward × supply)")
    pivot = agg.pivot(index="n_passengers", columns="reward", values="mean_acc").sort_index(ascending=False)
    fig_h = px.imshow(
        pivot.values,
        x=[f"£{r:.0f}" for r in pivot.columns],
        y=[f"n={n}" for n in pivot.index],
        labels={"x": "Reward", "y": "Supply", "color": "Acceptance"},
        color_continuous_scale="Viridis",
        text_auto=".2f",
        aspect="auto",
    )
    fig_h.update_layout(height=360)
    st.plotly_chart(fig_h, use_container_width=True)

    st.markdown("#### Saturation curves — acceptance vs reward, by supply")
    fig_curve = px.line(
        agg, x="reward", y="mean_acc", color="n_passengers", markers=True,
        labels={"reward": "Reward (£)", "mean_acc": "Acceptance rate", "n_passengers": "Supply"},
    )
    fig_curve.update_yaxes(tickformat=".0%")
    fig_curve.update_layout(height=380)
    st.plotly_chart(fig_curve, use_container_width=True)
    st.divider()


def section_saturation() -> None:
    st.header("📊 Saturation Analysis", anchor="saturation")
    if "sweep_agg" not in st.session_state:
        st.info("Run a sweep above to enable saturation analysis.")
        st.divider()
        return

    agg = st.session_state.sweep_agg
    overall = agg.groupby("reward").mean_acc.mean().reset_index()
    overall["marginal_gain"] = overall["mean_acc"].diff()

    cols = st.columns(3)
    if len(overall) > 1:
        steepest_idx = overall["marginal_gain"].idxmax()
        sat_rows = overall[overall["marginal_gain"] < 0.02]
        sat = sat_rows["reward"].min() if not sat_rows.empty else None
        cols[0].metric("Steepest gain at", f"£{overall.loc[steepest_idx, 'reward']:.0f}")
        cols[1].metric("Saturation begins", f"£{sat:.0f}" if sat is not None else "n/a")
        cols[2].metric("Max marginal gain", f"{overall.marginal_gain.max():.1%}")

    fig_marg = px.bar(
        overall, x="reward", y="marginal_gain",
        labels={"reward": "Reward (£)", "marginal_gain": "Δ acceptance per step"},
        title="Marginal acceptance gain per reward step (averaged across supply levels)",
    )
    fig_marg.update_yaxes(tickformat=".1%")
    fig_marg.update_layout(height=320)
    st.plotly_chart(fig_marg, use_container_width=True)

    st.markdown(
        "**Interpretation.** Punel & Stathopoulos (2017) document reward saturation in the "
        "**£25-30 range** in stated-preference studies of Chicago and Singapore commuters. "
        "The bar chart above visualises where marginal acceptance gain falls below 2% — "
        "the inflection beyond which additional compensation yields diminishing returns."
    )
    st.divider()


def section_about() -> None:
    st.header("ℹ️ About", anchor="about")
    st.markdown(
        """
This prototype was built for **PhD application p196342** at Aston Business School
(Operations & SCM Department, supervisors Dr. Sajadi & Dr. Al-Bazi).

### Method
- **Agent classes**: Passenger (with willingness threshold, reward minimum, trust score)
  and Parcel (with reward, urgency, expiry)
- **Decision rule**: accept iff detour ≤ threshold ∧ reward ≥ min ∧ trust ≥ 0.3
  — follows Archetti et al. (2016) VRPOD logic and Punel & Stathopoulos (2017)
  detour-tolerance / reward-elasticity findings
- **Time**: 30-step discrete-time simulation per run; per-step spawn → match → deliver

### Citations
- **Punel & Stathopoulos (2017)** — reward elasticity + detour tolerance baseline
- **Archetti, Savelsbergh & Speranza (2016)** — VRPOD formal structure
- **Le, Stathopoulos, Van Woensel & Ukkusuri (2019)** — supply-side modelling

### Author
**Nauval Zulfikar** — MSc Business Analytics (Aston, 2024, 1:1 First Class).
MSc dissertation supervised by Dr. Ammar Al-Bazi.

[Portfolio](https://nauvalzulfikar.vercel.app) · [GitHub](https://github.com/nauvalZulfikar) · [LinkedIn](https://linkedin.com/in/nauval-zulfikar/)
"""
    )


def main() -> None:
    params = sidebar_controls()
    section_header()
    section_single(params)
    section_sweep(params)
    section_saturation()
    section_about()


if __name__ == "__main__":
    main()
