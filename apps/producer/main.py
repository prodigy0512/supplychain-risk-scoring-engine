from __future__ import annotations
import time, uuid, random
from datetime import datetime, timezone
from confluent_kafka import Producer
from core.config import settings
from core.schemas import SupplyChainEvent
from core.utils import setup_logging

log = setup_logging("producer")
R = random.Random(42)

SUPPLIERS = [f"SUP-{i:03d}" for i in range(1, 26)]
PLANTS = [f"PLT-{i:03d}" for i in range(1, 6)]
SKUS = [f"TIR-{i:03d}" for i in [1,2,3,101,201,202,301]]
ROUTES = [f"RTE-{i:03d}" for i in range(1, 21)]

def rand_event() -> SupplyChainEvent:
    etype = R.choices(
        ["po_update", "shipment_update", "inventory_snapshot", "supplier_signal", "weather_signal"],
        weights=[0.25, 0.30, 0.25, 0.15, 0.05],
        k=1
    )[0]
    supplier = R.choice(SUPPLIERS)
    plant = R.choice(PLANTS)
    po_id = f"PO-{R.randint(20260000, 20269999)}" if etype in ("po_update","shipment_update") else None
    sku = R.choice(SKUS) if etype in ("po_update","inventory_snapshot") else None
    route = R.choice(ROUTES) if etype in ("shipment_update","weather_signal") else None

    lead_time = delay = fill = on_hand = safety = otd = disrupt = None
    qty = None

    if etype == "po_update":
        qty = R.randint(100, 5000)
        lead_time = max(1, R.gauss(8, 3))
        fill = min(1.0, max(0.4, R.gauss(0.93, 0.07)))
    elif etype == "shipment_update":
        delay = max(0.0, R.gauss(6, 10))
        disrupt = min(1.0, max(0.0, R.gauss(0.25, 0.2)))
    elif etype == "inventory_snapshot":
        safety = R.randint(200, 1200)
        on_hand = max(0, int(R.gauss(safety * 1.2, safety * 0.5)))
    elif etype == "supplier_signal":
        otd = min(1.0, max(0.4, R.gauss(0.92, 0.08)))
        lead_time = max(1, R.gauss(8, 2.5))
    else:
        disrupt = min(1.0, max(0.0, R.gauss(0.35, 0.25)))
        delay = max(0.0, R.gauss(10, 14))

    return SupplyChainEvent(
        event_id=str(uuid.uuid4()),
        event_ts=datetime.now(timezone.utc),
        event_type=etype,
        supplier_id=supplier,
        plant_id=plant,
        po_id=po_id,
        sku=sku,
        route_id=route,
        lead_time_days=lead_time,
        qty=qty,
        on_hand_qty=on_hand,
        safety_stock_qty=safety,
        shipment_delay_hours=delay,
        fill_rate=fill,
        supplier_otd_30d=otd,
        disruption_index=disrupt,
        raw={"source": "simulator", "version": 1},
    )

def main():
    p = Producer({"bootstrap.servers": settings.kafka_bootstrap_servers})
    log.info(f"Producing to {settings.kafka_topic_events} on {settings.kafka_bootstrap_servers}")
    while True:
        evt = rand_event()
        p.produce(settings.kafka_topic_events, value=evt.model_dump_json())
        p.poll(0)
        time.sleep(R.uniform(0.2, 1.2))

if __name__ == "__main__":
    main()
