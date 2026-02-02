from __future__ import annotations
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    kafka_bootstrap_servers: str = Field(default="localhost:9092", alias="KAFKA_BOOTSTRAP_SERVERS")
    kafka_topic_events: str = Field(default="sc.events", alias="KAFKA_TOPIC_EVENTS")
    kafka_topic_scores: str = Field(default="sc.scores", alias="KAFKA_TOPIC_SCORES")
    kafka_topic_dlq: str = Field(default="sc.dlq", alias="KAFKA_TOPIC_DLQ")
    kafka_group_id: str = Field(default="scoring-service", alias="KAFKA_GROUP_ID")

    mlflow_tracking_uri: str = Field(default="http://localhost:5001", alias="MLFLOW_TRACKING_URI")
    mlflow_experiment_name: str = Field(default="supplychain-risk-scoring", alias="MLFLOW_EXPERIMENT_NAME")

    feature_store_mode: str = Field(default="local", alias="FEATURE_STORE_MODE")  # local|hopsworks
    hopsworks_project: str = Field(default="", alias="HOPSWORKS_PROJECT")
    hopsworks_api_key: str = Field(default="", alias="HOPSWORKS_API_KEY")
    hopsworks_fs_online: bool = Field(default=True, alias="HOPSWORKS_FS_ONLINE")

    dash_refresh_seconds: int = Field(default=2, alias="DASH_REFRESH_SECONDS")

settings = Settings()
