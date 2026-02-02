# Supply Chain Risk Scoring Engine (Real‑Time ML)  
**Python • XGBoost • Kafka • Hopsworks Feature Store • MLflow • Streamlit**

A portfolio-grade, end‑to‑end project that builds a **real-time risk scoring system** for supply chain operations.  
It simulates incoming events (supplier delays, PO status, inventory risk, logistics disruptions), **streams them through Kafka**, 
computes features, retrieves/updates the **Feature Store**, scores risk with an **XGBoost model**, tracks experiments with **MLflow**, 
and serves **live dashboards + alerts** using **Streamlit**.

> ✅ Built like a real enterprise system: streaming + feature store patterns + model registry + UI + CI + Docker Compose.

---

## 🔥 What this system does

**Continuously ingests supply chain events and produces a live “risk score” (0–100) per supplier/PO so teams can prevent delays.**

---

## 🏗️ Architecture

```
[Event Generator] → Kafka(topic: sc.events) → [Feature Builder] → Feature Store
                                                    ↓
                                              [Scoring Service]
                                                    ↓
                            Kafka(topic: sc.scores)  +  MLflow (tracking/registry)
                                                    ↓
                                             [Streamlit Dashboard]
```

---

## 📂 Repo structure

```
.
├── apps/
│   ├── producer/               # Kafka event generator
│   ├── feature_builder/        # streaming feature engineering + FS upserts
│   ├── trainer/                # offline training pipeline (XGBoost)
│   ├── scorer/                 # online scoring service (Kafka consumer)
│   └── dashboard/              # Streamlit UI (live scores)
├── core/
│   ├── config.py               # env config + validation
│   ├── schemas.py              # Pydantic schemas for events/scores
│   ├── feature_store/          # Hopsworks adapter + local fallback
│   ├── features.py             # feature definitions + transforms
│   ├── model.py                # model loading helpers
│   └── utils.py                # logging, helpers
├── infra/
│   └── docker-compose.yml      # local stack (Kafka + MLflow + services)
├── data/
│   └── generate_offline_data.py # synthetic labeled training data
├── tests/
└── .github/workflows/ci.yml
```

---

## 🚀 Quickstart (Local, Docker)

### 1) Start everything
```bash
cd infra
docker compose up -d --build
```

### 2) Open
- Streamlit dashboard: http://localhost:8501  
- MLflow UI: http://localhost:5001  

### 3) (Optional) Train model again
```bash
cd infra
docker compose run --rm trainer
```

---

## 🔐 Feature Store modes

### Mode A (default): Local Feature Store
Runs out-of-the-box using SQLite-backed online features (no external account needed).

### Mode B: Hopsworks Feature Store (optional)
Set `FEATURE_STORE_MODE=hopsworks` and provide Hopsworks env vars in `.env`.
A template adapter is included (wire it to your Hopsworks feature groups).

---

## 🧪 KPI / Risk Scoring

Risk score increases when:
- shipment delay ↑
- supplier OTD ↓
- fill rate ↓
- disruption index ↑
- inventory below safety stock

---

## 🗣️ Interview talking points

- “I built a real-time ML pipeline using Kafka + XGBoost.”
- “Features are managed in a feature store so offline training matches online inference.”
- “MLflow tracks experiments and versions the model.”
- “Streamlit provides live risk insights and alerting.”

---

## 📄 License
MIT
