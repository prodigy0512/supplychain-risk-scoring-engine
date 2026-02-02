from __future__ import annotations
import os
import joblib

DEFAULT_MODEL_PATH = "/models/model.joblib"

def load_model_local(path: str = DEFAULT_MODEL_PATH) -> object:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Model not found at {path}. Train first.")
    return joblib.load(path)
