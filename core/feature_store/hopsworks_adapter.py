from __future__ import annotations
from typing import Dict, Optional
from core.feature_store.base import FeatureStore

class HopsworksFeatureStore(FeatureStore):
    """Template adapter for Hopsworks Feature Store.

    To enable:
      - pip install hopsworks
      - create online feature group in your Hopsworks project
      - implement get/upsert with feature group APIs
    """
    def __init__(self, project: str, api_key: str, online: bool = True):
        self.project = project
        self.api_key = api_key
        self.online = online
        try:
            import hopsworks  # type: ignore
        except Exception as e:
            raise RuntimeError("hopsworks not installed. Use FEATURE_STORE_MODE=local or install hopsworks.") from e
        self.hopsworks = hopsworks
        self._connect()

    def _connect(self):
        self.project_handle = self.hopsworks.login(project=self.project, api_key_value=self.api_key)
        self.fs = self.project_handle.get_feature_store()

    def get_online_features(self, supplier_id: str, plant_id: str, po_id: Optional[str]) -> Dict:
        raise NotImplementedError("Wire this to your online feature group")

    def upsert_online_features(self, key: Dict, features: Dict) -> None:
        raise NotImplementedError("Wire this to your online feature group")
