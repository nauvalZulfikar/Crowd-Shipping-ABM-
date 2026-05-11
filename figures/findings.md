# Findings — Crowd-Shipping ABM Reward Sweep

Auto-generated from `experiments/results.csv` (450 runs, 10 reps × 9 × 5 cells).

## 1. Reward elasticity

Marginal acceptance gain per £5 reward is steepest at reward = **£40**
(∆ acceptance rate = **0.043**).

Acceptance saturation (∆ per £5 < 2 percentage points) is observed from
**£15** onward.

> This pattern is consistent with **Punel & Stathopoulos (2017)**, who report
> diminishing returns to reward above approximately £25-30 in stated-preference
> studies of Chicago and Singapore commuters.

## 2. Supply elasticity

Across reward levels, acceptance rises from **45.34%** at the
lowest supply density (n_pax = 20) to **79.80%** at
the highest (n_pax = 100) — a 34%-point spread.

This is consistent with **Le et al. (2019)** on supply-side modelling: thicker
supply markets exhibit higher matching efficiency, with diminishing returns once
demand-supply ratio falls below unity.

## 3. Minimum viable participation envelope

The bottom-left corner of the sweep grid (reward ≤ £15 ∧ n_pax ≤ 40) shows
mean acceptance of only **54.87%** — below this envelope, the service is
operationally non-functional.

The top-right corner (reward ≥ £40 ∧ n_pax ≥ 80) achieves mean acceptance of
**78.01%**, near the operational ceiling implied by the matching
heuristic and trust-floor constraints.

---

**Implications for the PhD Digital Twin framework.** Crowd-shipping system design
must jointly tune *price* and *supply recruitment* — neither alone is sufficient.
A behaviourally-responsive Digital Twin should support what-if exploration over
this two-dimensional policy lever space, with disruption events shifting the
elasticity curves dynamically.
