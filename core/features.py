from __future__ import annotations
import pandas as pd

FEATURE_COLUMNS = [
    "lead_time_days",
    "shipment_delay_hours",
    "fill_rate",
    "on_hand_ratio",
    "below_safety_flag",
    "supplier_otd_30d",
    "disruption_index",
    "po_qty",
    "lead_time_var_7d",
    "delay_avg_7d",
]

def compute_derived(event: dict) -> dict:
    on_hand = event.get("on_hand_qty")
    safety = event.get("safety_stock_qty")
    on_hand_ratio = None
    below = 0
    if on_hand is not None and safety and safety > 0:
        on_hand_ratio = float(on_hand) / float(safety)
        below = 1 if on_hand < safety else 0
    return {"on_hand_ratio": on_hand_ratio, "below_safety_flag": below, "po_qty": event.get("qty")}

def sanitize_features(row: dict) -> dict:
    out = {}
    for c in FEATURE_COLUMNS:
        v = row.get(c)
        if v is None:
            if c in ("fill_rate", "supplier_otd_30d"): v = 0.95
            elif c in ("disruption_index","shipment_delay_hours","lead_time_var_7d","delay_avg_7d"): v = 0.0
            elif c == "below_safety_flag": v = 0
            elif c == "on_hand_ratio": v = 1.2
            elif c == "lead_time_days": v = 7.0
            elif c == "po_qty": v = 0
            else: v = 0.0
        out[c] = int(v) if c == "below_safety_flag" else float(v)
    return out

def make_frame(features: dict) -> pd.DataFrame:
    return pd.DataFrame([sanitize_features(features)], columns=FEATURE_COLUMNS)
