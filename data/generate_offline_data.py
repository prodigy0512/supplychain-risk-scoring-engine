"""Generate a labeled offline dataset for training."""
from __future__ import annotations
import argparse
import numpy as np
import pandas as pd
from pathlib import Path
from core.features import FEATURE_COLUMNS

np.random.seed(7)

def label(row):
    s = 0.0
    s += min(1.0, row["shipment_delay_hours"] / 48) * 0.30
    s += (1.0 - row["fill_rate"]) * 0.22
    s += row["below_safety_flag"] * 0.18
    s += (1.0 - row["supplier_otd_30d"]) * 0.18
    s += min(1.0, row["disruption_index"]) * 0.12
    s = min(1.0, max(0.0, s + np.random.normal(0, 0.05)))
    return float(round(s * 100, 2))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/synthetic/train.csv")
    ap.add_argument("--n", type=int, default=25000)
    args = ap.parse_args()

    n = args.n
    df = pd.DataFrame({
        "lead_time_days": np.clip(np.random.normal(8, 3, n), 1, 30),
        "shipment_delay_hours": np.clip(np.random.normal(6, 12, n), 0, 72),
        "fill_rate": np.clip(np.random.normal(0.93, 0.07, n), 0.4, 1.0),
        "on_hand_ratio": np.clip(np.random.normal(1.2, 0.6, n), 0.0, 4.0),
        "below_safety_flag": np.random.binomial(1, 0.22, n),
        "supplier_otd_30d": np.clip(np.random.normal(0.92, 0.08, n), 0.4, 1.0),
        "disruption_index": np.clip(np.random.normal(0.25, 0.2, n), 0.0, 1.0),
        "po_qty": np.clip(np.random.normal(1400, 900, n), 0, 6000).astype(int),
        "lead_time_var_7d": np.clip(np.random.normal(1.8, 1.6, n), 0, 10),
        "delay_avg_7d": np.clip(np.random.normal(5.0, 6.0, n), 0, 48),
    })[FEATURE_COLUMNS]
    df["risk_score"] = df.apply(label, axis=1)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"✅ Wrote {len(df):,} rows to {out}")

if __name__ == "__main__":
    main()
