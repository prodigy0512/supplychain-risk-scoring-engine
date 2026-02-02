from __future__ import annotations
from collections import defaultdict, deque
from datetime import datetime, timezone
from confluent_kafka import Consumer
from tenacity import retry, stop_after_attempt, wait_fixed
from core.config import settings
from core.utils import setup_logging
from core.schemas import SupplyChainEvent
from core.features import compute_derived, sanitize_features
from core.feature_store import get_feature_store

log = setup_logging("feature_builder")
WINDOW = 7

lead_hist = defaultdict(lambda: deque(maxlen=WINDOW))
delay_hist = defaultdict(lambda: deque(maxlen=WINDOW))

@retry(stop=stop_after_attempt(5), wait=wait_fixed(2))
def upsert(fs, key, feats):
    fs.upsert_online_features(key, feats)

def main():
    fs = get_feature_store()
    c = Consumer({
        "bootstrap.servers": settings.kafka_bootstrap_servers,
        "group.id": "feature-builder",
        "auto.offset.reset": "earliest"
    })
    c.subscribe([settings.kafka_topic_events])
    log.info("Feature builder started")

    while True:
        msg = c.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            log.error(msg.error())
            continue

        evt = SupplyChainEvent.model_validate_json(msg.value().decode("utf-8"))
        key_id = f"{evt.supplier_id}|{evt.plant_id}"

        if evt.lead_time_days is not None:
            lead_hist[key_id].append(float(evt.lead_time_days))
        if evt.shipment_delay_hours is not None:
            delay_hist[key_id].append(float(evt.shipment_delay_hours))

        lead_var = float((max(lead_hist[key_id]) - min(lead_hist[key_id])) if len(lead_hist[key_id]) > 1 else 0.0)
        delay_avg = float(sum(delay_hist[key_id]) / len(delay_hist[key_id])) if delay_hist[key_id] else 0.0

        derived = compute_derived(evt.model_dump())
        feats = {
            "lead_time_days": evt.lead_time_days,
            "shipment_delay_hours": evt.shipment_delay_hours,
            "fill_rate": evt.fill_rate,
            "supplier_otd_30d": evt.supplier_otd_30d,
            "disruption_index": evt.disruption_index,
            "on_hand_ratio": derived["on_hand_ratio"],
            "below_safety_flag": derived["below_safety_flag"],
            "po_qty": derived["po_qty"],
            "lead_time_var_7d": lead_var,
            "delay_avg_7d": delay_avg,
            "updated_ts": datetime.now(timezone.utc).isoformat(),
        }
        feats = sanitize_features(feats)

        key = {"supplier_id": evt.supplier_id, "plant_id": evt.plant_id, "po_id": evt.po_id}
        upsert(fs, key, feats)

if __name__ == "__main__":
    main()
