"""
Generates a synthetic campus placement dataset mimicking real-world structure.
Run once to produce placement.csv if you don't have the Kaggle original.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 215

ssc_p     = rng.normal(67, 10, n).clip(40, 98)
hsc_p     = rng.normal(66, 11, n).clip(40, 98)
degree_p  = rng.normal(66, 9,  n).clip(40, 95)
etest_p   = rng.normal(72, 13, n).clip(40, 98)
mba_p     = rng.normal(62, 7,  n).clip(45, 90)

hsc_s     = rng.choice(["Commerce", "Science", "Arts"], n, p=[0.45, 0.40, 0.15])
degree_t  = rng.choice(["Sci&Tech", "Comm&Mgmt", "Others"], n, p=[0.60, 0.35, 0.05])
workex    = rng.choice(["Yes", "No"], n, p=[0.35, 0.65])

# Placement logic with intentional noise to create real contradictions
score = (
    0.20 * (ssc_p    - 40) / 58 +
    0.20 * (hsc_p    - 40) / 58 +
    0.25 * (degree_p - 40) / 55 +
    0.20 * (etest_p  - 40) / 58 +
    0.15 * (mba_p    - 45) / 45 +
    0.10 * (workex == "Yes").astype(float)
)
noise = rng.normal(0, 0.12, n)
placed = ((score + noise) > 0.52).astype(int)

salary = np.where(
    placed == 1,
    rng.normal(265000, 60000, n).clip(200000, 500000),
    np.nan
)

df = pd.DataFrame({
    "sl_no":      range(1, n + 1),
    "gender":     rng.choice(["M", "F"], n, p=[0.65, 0.35]),
    "ssc_p":      ssc_p.round(2),
    "ssc_b":      rng.choice(["Central", "Others"], n),
    "hsc_p":      hsc_p.round(2),
    "hsc_s":      hsc_s,
    "hsc_b":      rng.choice(["Central", "Others"], n),
    "degree_p":   degree_p.round(2),
    "degree_t":   degree_t,
    "workex":     workex,
    "etest_p":    etest_p.round(2),
    "specialisation": rng.choice(["Mkt&HR", "Mkt&Fin"], n, p=[0.55, 0.45]),
    "mba_p":      mba_p.round(2),
    "status":     np.where(placed == 1, "Placed", "Not Placed"),
    "salary":     np.where(placed == 1, salary.round(0), np.nan),
})

df.to_csv("placement.csv", index=False)
print(f"Generated {n} records — {placed.sum()} placed ({placed.mean():.1%})")
