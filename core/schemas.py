from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Literal, Optional, Dict, Any
from datetime import datetime

class SupplyChainEvent(BaseModel):
    event_id: str
    event_ts: datetime
    event_type: Literal["po_update", "shipment_update", "inventory_snapshot", "supplier_signal", "weather_signal"]
    supplier_id: str
    plant_id: str
    po_id: Optional[str] = None
    sku: Optional[str] = None
    route_id: Optional[str] = None

    lead_time_days: Optional[float] = None
    qty: Optional[int] = None
    on_hand_qty: Optional[int] = None
    safety_stock_qty: Optional[int] = None
    shipment_delay_hours: Optional[float] = None
    fill_rate: Optional[float] = None
    supplier_otd_30d: Optional[float] = None
    disruption_index: Optional[float] = None

    raw: Dict[str, Any] = Field(default_factory=dict)

class RiskScore(BaseModel):
    score_id: str
    scored_ts: datetime
    supplier_id: str
    plant_id: str
    po_id: Optional[str] = None
    risk_score: float  # 0..100
    risk_band: Literal["low", "medium", "high", "critical"]
    model_version: str
    top_features: Dict[str, float] = Field(default_factory=dict)
