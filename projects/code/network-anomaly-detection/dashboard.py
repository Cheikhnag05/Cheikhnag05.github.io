"""
Streamlit dashboard — network anomaly detection (public synthetic demo)
------------------------------------------------------------------------
A small, runnable stand-in for the production Streamlit view described
on the case study page: a non-technical "ops team" view over the
model's flagged anomalies, rather than a notebook or a raw metrics
dump. Loads the model trained by synthetic_demo.py and scores a fresh
batch of synthetic telemetry so the flagged rows change on each rerun,
the way a live view would.

Run:
    python synthetic_demo.py     # trains + saves out/model.joblib (once)
    streamlit run dashboard.py
"""

import numpy as np
import pandas as pd
import streamlit as st

from model import FEATURES, load_model, make_synthetic_telemetry

st.set_page_config(page_title="Network Anomaly Detection — demo", page_icon="📡", layout="wide")

st.title("Network Anomaly Detection")
st.caption(
    "Public synthetic demo — same model and dashboard pattern as the production "
    "Streamlit view, scored here on synthetic telemetry instead of Promobile's "
    "real network data."
)

try:
    clf = load_model()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

seed = st.slider("Synthetic batch seed", min_value=1, max_value=200, value=11, help="Draw a different synthetic sample")
n_rows = st.slider("Rows in this batch", min_value=200, max_value=5000, value=1200, step=100)

X, y_true = make_synthetic_telemetry(n_rows=n_rows, seed=seed)
proba = clf.predict_proba(X)[:, 1]
flagged = proba >= 0.5

df = pd.DataFrame(X, columns=FEATURES)
df["anomaly_probability"] = proba.round(3)
df["flagged"] = flagged

col1, col2, col3 = st.columns(3)
col1.metric("Rows scored", f"{n_rows:,}")
col2.metric("Flagged as anomalous", f"{int(flagged.sum()):,}")
col3.metric("Flag rate", f"{flagged.mean() * 100:.1f}%")

st.subheader("Flagged rows")
st.dataframe(
    df[df["flagged"]].sort_values("anomaly_probability", ascending=False).head(50),
    use_container_width=True,
)

st.subheader("Anomaly probability distribution")
hist_values = np.histogram(proba, bins=20, range=(0, 1))[0]
st.bar_chart(pd.DataFrame({"count": hist_values}, index=[round(i * 0.05, 2) for i in range(20)]))

st.caption(
    "This view is illustrative — it's the same model and layout pattern used "
    "in production, run here against synthetic data so it's safe to publish."
)
