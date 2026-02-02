from __future__ import annotations
import os
import joblib
import mlflow
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from xgboost import XGBRegressor
from core.config import settings
from core.features import FEATURE_COLUMNS
from core.utils import setup_logging

log = setup_logging("trainer")
DATA_PATH = "data/synthetic/train.csv"
MODEL_OUT = "/models/model.joblib"
MODEL_NAME = "supplychain_risk_xgb"

def ensure_data():
    if os.path.exists(DATA_PATH):
        return
    import subprocess, sys
    subprocess.check_call([sys.executable, "data/generate_offline_data.py", "--out", DATA_PATH, "--n", "25000"])

def main():
    ensure_data()
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURE_COLUMNS]
    y = df["risk_score"]
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    model = XGBRegressor(
        n_estimators=450, max_depth=5, learning_rate=0.05,
        subsample=0.85, colsample_bytree=0.85,
        reg_lambda=1.0, random_state=42, n_jobs=4
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_val)
    mae = float(mean_absolute_error(y_val, pred))
    r2 = float(r2_score(y_val, pred))

    mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
    mlflow.set_experiment(settings.mlflow_experiment_name)

    with mlflow.start_run(run_name="xgb_risk_regressor"):
        mlflow.log_params({"n_estimators": 450, "max_depth": 5, "learning_rate": 0.05})
        mlflow.log_metrics({"mae": mae, "r2": r2})
        import mlflow.xgboost
        mlflow.xgboost.log_model(model, artifact_path="model", registered_model_name=MODEL_NAME)
        os.makedirs(os.path.dirname(MODEL_OUT), exist_ok=True)
        joblib.dump(model, MODEL_OUT)
        mlflow.log_artifact(MODEL_OUT)

    log.info(f"✅ Trained. MAE={mae:.3f}, R2={r2:.3f}")

if __name__ == "__main__":
    main()
