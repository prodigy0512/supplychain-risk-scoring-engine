from __future__ import annotations
from typing import Dict, Optional

class FeatureStore:
    def get_online_features(self, supplier_id: str, plant_id: str, po_id: Optional[str]) -> Dict:
        raise NotImplementedError

    def upsert_online_features(self, key: Dict, features: Dict) -> None:
        raise NotImplementedError
