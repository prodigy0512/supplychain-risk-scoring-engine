from __future__ import annotations
import json, time
import pandas as pd
import streamlit as st
import plotly.express as px
from confluent_kafka import Consumer
from core.config import settings

st.set_page_config(page_title="Supply Chain Risk Scoring", layout="wide")
st.title("📦 Supply Chain Risk Scoring Engine")
st.caption("Kafka → Feature Store → XGBoost → Risk Scores")

@st.cache_resource
def get_consumer():
    c = Consumer({
        "bootstrap.servers": settings.kafka_bootstrap_servers,
        "group.id": "dashboard",
        "auto.offset.reset": "latest",
        "enable.auto.commit": True
    })
    c.subscribe([settings.kafka_topic_scores])
    return c

c = get_consumer()
rows = []

with st.sidebar:
    st.header("Filters")
    bands = st.multiselect("Risk band", ["low","medium","high","critical"], default=["high","critical"])
    refresh = st.slider("Refresh (seconds)", 1, 10, settings.dash_refresh_seconds, 1)

placeholder = st.empty()

while True:
    msg = c.poll(0.25)
    if msg is not None and not msg.error():
        rows.append(json.loads(msg.value().decode("utf-8")))
        rows = rows[-500:]

    if rows:
        df = pd.DataFrame(rows)
        df["scored_ts"] = pd.to_datetime(df["scored_ts"])
        if bands:
            df = df[df["risk_band"].isin(bands)]

        with placeholder.container():
            c1, c2, c3 = st.columns(3)
            c1.metric("Buffer", len(rows))
            c2.metric("Shown", len(df))
            c3.metric("Latest", f"{df.sort_values('scored_ts')['risk_score'].iloc[-1]:.1f}")

            left, right = st.columns([1.2, 1])
            with left:
                st.subheader("Latest Scores")
                st.dataframe(df.sort_values("scored_ts", ascending=False).head(25), use_container_width=True)
            with right:
                st.subheader("Mean Risk Trend")
                g = (df.sort_values("scored_ts")
                      .groupby(pd.Grouper(key="scored_ts", freq="1min"))["risk_score"]
                      .mean().reset_index())
                st.plotly_chart(px.line(g, x="scored_ts", y="risk_score"), use_container_width=True)

    time.sleep(refresh)
