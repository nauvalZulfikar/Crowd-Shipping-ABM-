# Crowd-Shipping ABM — Reward-Acceptance Behavioural Sweep

> Agent-based simulation of crowd-shipper decision behaviour, with a systematic
> 450-run parameter sweep across reward and supply density.

---

## Research question

> **How does parcel acceptance change with the number of available crowd-shippers and
> with the reward level?**

We answer with a 450-run grid: 9 reward levels × 5 passenger-count levels × 10 replications.

In the code and results, a "passenger" is a driver in the crowd-shipping sense: a person already
making a trip of their own, who can accept or refuse to carry a parcel along the way.

---

## Method

### Agents

| Agent | Attributes | Decision rule |
|---|---|---|
| **Passenger** | `willingness_threshold_km`, `reward_min`, `trust_score`, `carrying_parcel_id` | Accept parcel iff detour ≤ threshold ∧ reward ≥ min ∧ trust ≥ 0.3 |
| **Parcel** | `origin`, `destination`, `reward`, `urgency`, `age_steps` | (Passive — match target) |
| **Platform** | (Implicit in `Model._match`) | Matchmaker iterating unassigned parcels against free passengers |

Passenger heterogeneity is captured via `gauss(reward_min_target, σ=5)` and
`gauss(threshold_target, σ=0.5)` draws — generating a population with realistic
variance around the configured mean.

### Time

Each simulation runs 30 discrete time steps. At each step:
1. Spawn ~Poisson(λ=2) new parcels into the system
2. Platform attempts to match each unassigned parcel against free passengers
3. Each carrier independently delivers with probability 0.3

### Sweep

- **Reward sweep**: `reward_min_target ∈ {10, 15, 20, 25, 30, 35, 40, 45, 50}` £
- **Supply sweep**: `n_passengers ∈ {20, 40, 60, 80, 100}`
- **Replications**: 10 per cell
- **Total runs**: 9 × 5 × 10 = **450 simulations**

The outcome is `acceptance_rate = assigned / total_parcels` at the end of each run.

---

## Results

Reproduce with:

```bash
python -m src.experiment
python -m src.plots
```

Two figures are generated:

- `figures/heatmap.png` — mean acceptance rate over (reward × n_passengers) grid
- `figures/reward_curves.png` — acceptance vs reward, one curve per supply level (with bootstrap CI)

### Findings (written by `src/plots.py` into `figures/findings.md`)

1. **Supply**: mean acceptance rises from 45.3% with 20 passengers to 79.8% with 100.
2. **Reward**: no consistent trend across the reward levels. This is not evidence that pay
   is unimportant. `reward_mean_target` raises the reward offered and the minimum reward
   asked together, so the sweep cannot measure the effect of pay.
3. **Next step**: hold the minimum reward fixed and vary only the reward offered.

---

## Files

```
src/
├── agents.py       # Passenger, Parcel, Model classes
├── model.py        # CrowdShippingModel orchestrator
├── experiment.py   # 450-run parameter sweep
└── plots.py        # Heatmap + reward curves + findings.md generator
experiments/
└── results.csv     # Output of experiment.py (generated)
figures/
├── heatmap.png         # Generated
├── reward_curves.png   # Generated
└── findings.md         # Generated quantitative findings
```

---

## Tech decision

Implemented in **pure Python** with a mesa-compatible class structure. Phase B will:

- Port to **AnyLogic Multimethod** (ABM + DES + System Dynamics) for a full prototype.
- Migrate the experiment runner to **mesa 3.x `batch_run`** for parallel execution + native agent registry.
- Extend the network from random grid to **real Birmingham GTFS-derived bus routes**.

---

## Citations

- **Punel & Stathopoulos (2017)** — *Modeling the acceptability of crowdsourced goods deliveries*
  — reward elasticity + detour tolerance baseline.
- **Archetti, Savelsbergh, Speranza (2016)** — *VRPOD* — formal structure of the occasional-driver
  decision rule.
- **Le, Stathopoulos, Van Woensel, Ukkusuri (2019)** — supply-side modelling of crowd-shipper
  willingness; informs supply-density sweep.

---

## Quick start

**Prerequisites:** Python 3.9+ · no external solver or API key.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run the 450-simulation sweep (~30-60 seconds)
python -m src.experiment

# Generate figures + findings.md
python -m src.plots
```

**Expected output** (numbers are seed-dependent; these are from the committed run):

```
Running 450 simulations...
Saved 450 rows to experiments/results.csv

Summary (mean ± std per cell):
...
Wrote figures/heatmap.png
Wrote figures/reward_curves.png
Wrote figures/findings.md
```

`figures/findings.md` is regenerated with the result, for example acceptance rising from
**45.3%** at n_pax=20 to **79.8%** at n_pax=100. See the committed [`figures/findings.md`](figures/findings.md).

---

## Author

Nauval Zulfikar — MSc Business Analytics (Aston, 2024, Distinction).
[Portfolio](https://nauvalzulfikar.vercel.app) · [GitHub](https://github.com/nauvalZulfikar)

## License

MIT.
