from __future__ import annotations
from typing import Dict, Optional
from sqlalchemy import create_engine, text
from core.feature_store.base import FeatureStore
import json

class LocalSQLiteFeatureStore(FeatureStore):
    def __init__(self, sqlite_path: str = "/tmp/features.db"):
        self.engine = create_engine(f"sqlite:///{sqlite_path}", future=True)
        self._init()

    def _init(self):
        with self.engine.begin() as conn:
            conn.execute(text('''
                CREATE TABLE IF NOT EXISTS online_features (
                    supplier_id TEXT NOT NULL,
                    plant_id TEXT NOT NULL,
                    po_id TEXT NULL,
                    features_json TEXT NOT NULL,
                    updated_ts TEXT NOT NULL,
                    PRIMARY KEY (supplier_id, plant_id, po_id)
                );
            '''))

    def get_online_features(self, supplier_id: str, plant_id: str, po_id: Optional[str]) -> Dict:
        with self.engine.begin() as conn:
            row = conn.execute(
                text("SELECT features_json FROM online_features WHERE supplier_id=:s AND plant_id=:p AND po_id IS :po"),
                {"s": supplier_id, "p": plant_id, "po": po_id},
            ).fetchone()
            return json.loads(row[0]) if row else {}

    def upsert_online_features(self, key: Dict, features: Dict) -> None:
        from datetime import datetime, timezone
        s, p, po = key["supplier_id"], key["plant_id"], key.get("po_id")
        ts = datetime.now(timezone.utc).isoformat()
        with self.engine.begin() as conn:
            conn.execute(text('''
                INSERT INTO online_features(supplier_id, plant_id, po_id, features_json, updated_ts)
                VALUES (:s, :p, :po, :fj, :ts)
                ON CONFLICT(supplier_id, plant_id, po_id) DO UPDATE SET
                    features_json=excluded.features_json,
                    updated_ts=excluded.updated_ts;
            '''), {"s": s, "p": p, "po": po, "fj": json.dumps(features), "ts": ts})
