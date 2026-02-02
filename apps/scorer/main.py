from __future__ import annotations
import uuid
from datetime import datetime, timezone
from confluent_kafka import Consumer, Producer
from tenacity import retry, stop_after_attempt, wait_fixed
from core.config import settings
from core.utils import setup_logging, band
from core.schemas import SupplyChainEvent, RiskScore
from core.feature_store import get_feature_store
from core.features import make_frame
import joblib

log = setup_logging("scorer")
MODEL_PATH = "/models/model.joblib"

@retry(stop=stop_after_attempt(5), wait=wait_fixed(2))
def send(p: Producer, topic: str, payload: str):
    p.produce(topic, value=payload)
    p.flush(1)

def main():
    fs = get_feature_store()
    model = joblib.load(MODEL_PATH)

    c = Consumer({
        "bootstrap.servers": settings.kafka_bootstrap_servers,
        "group.id": settings.kafka_group_id,
        "auto.offset.reset": "latest",
        "enable.auto.commit": True
    })
    c.subscribe([settings.kafka_topic_events])

    p = Producer({"bootstrap.servers": settings.kafka_bootstrap_servers})

    while True:
        msg = c.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            log.error(msg.error())
            continue
        try:
            evt = SupplyChainEvent.model_validate_json(msg.value().decode("utf-8"))
            feats = fs.get_online_features(evt.supplier_id, evt.plant_id, evt.po_id) or {}
            X = make_frame(feats)
            pred = float(model.predict(X)[0])
            pred = max(0.0, min(100.0, pred))

            rs = RiskScore(
                score_id=str(uuid.uuid4()),
                scored_ts=datetime.now(timezone.utc),
                supplier_id=evt.supplier_id,
                plant_id=evt.plant_id,
                po_id=evt.po_id,
                risk_score=pred,
                risk_band=band(pred),
                model_version="local-joblib",
                top_features={}
            )
            send(p, settings.kafka_topic_scores, rs.model_dump_json())
        except Exception:
            send(p, settings.kafka_topic_dlq, msg.value().decode("utf-8"))
