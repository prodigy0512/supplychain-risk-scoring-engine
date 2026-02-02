from __future__ import annotations
from core.config import settings
from core.feature_store.base import FeatureStore
from core.feature_store.local_sqlite import LocalSQLiteFeatureStore

def get_feature_store() -> FeatureStore:
    if settings.feature_store_mode.lower() == "hopsworks":
        from core.feature_store.hopsworks_adapter import HopsworksFeatureStore
        return HopsworksFeatureStore(settings.hopsworks_project, settings.hopsworks_api_key, settings.hopsworks_fs_online)
    return LocalSQLiteFeatureStore()
