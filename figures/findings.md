# Findings: Crowd-Shipping ABM Sweep

Auto-generated from `experiments/results.csv` (450 runs, 10 reps x 9 x 5 cells).

## 1. Driver supply

Mean acceptance rises from **45.3%** with 20 passengers to **79.8%**
with 100 passengers.

## 2. Reward level

Mean acceptance stays between **63.4%** and **68.0%** across the reward levels, with no
consistent trend. Runs at the same setting vary by 9 percentage points (average
standard deviation).

**This does not show that pay is unimportant.** `reward_mean_target` sets both the
minimum reward that passengers ask for (mean = target) and the reward that parcels offer
(mean = target + 10). The two rise together, so the gap between them stays the same and
the sweep cannot measure the effect of pay.

## 3. Next step

Hold the passengers' minimum reward fixed, vary only the reward offered, and run the sweep again.
