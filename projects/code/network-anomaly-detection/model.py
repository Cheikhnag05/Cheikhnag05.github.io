"""
Shared model module — network anomaly detection (public synthetic demo)
------------------------------------------------------------------------
Promobile's real network telemetry is proprietary, so this repo can't
ship the production dataset. This module holds the one, single source
of truth for the synthetic data generator and the trained classifier,
shared by three entry points:

    synthetic_demo.py   trains + evaluates + writes the chart shown on
                         the case study page
    api.py               a small FastAPI service that serves predictions
                         from the same model
    dashboard.py         a Streamlit view for a non-technical audience

Run `python synthetic_demo.py` first — it trains the model and writes
out/model.joblib, which api.py and dashboard.py both load.
"""

import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out")
MODEL_PATH = os.path.join(OUT_DIR, "model.joblib")

FEATURES = [
    "latency_ms",
    "packet_loss_pct",
    "throughput_mbps",
    "error_rate_pct",
    "retransmit_rate_pct",
    "jitter_ms",
]


def make_synthetic_telemetry(n_rows: int = 6000, anomaly_rate: float = 0.08, seed: int = 7):
    """Simulate network telemetry with a minority class of injected anomalies
    (elevated latency/loss/errors), the same feature shape used in the real
    Promobile pipeline (feature names only — values here are synthetic).
    Distributions overlap on purpose (wide spread, some anomalies mild) so
    the classification problem is realistically noisy rather than trivially
    separable."""
    rng = np.random.default_rng(seed)
    n_anom = int(n_rows * anomaly_rate)
    n_norm = n_rows - n_anom

    normal = np.column_stack([
        rng.normal(30, 14, n_norm).clip(5),          # latency_ms
        rng.normal(0.6, 0.6, n_norm).clip(0),        # packet_loss_pct
        rng.normal(82, 20, n_norm).clip(8),          # throughput_mbps
        rng.normal(0.7, 0.6, n_norm).clip(0),        # error_rate_pct
        rng.normal(0.8, 0.7, n_norm).clip(0),        # retransmit_rate_pct
        rng.normal(7, 4, n_norm).clip(0.5),          # jitter_ms
    ])

    # Anomalies: elevated on average, but with heavy overlap into the
    # normal range so a chunk of them look mild/ambiguous — mirrors how
    # real early-stage network anomalies rarely look catastrophic yet.
    anomalous = np.column_stack([
        rng.normal(58, 28, n_anom).clip(10),         # latency: elevated, noisy
        rng.normal(2.4, 1.8, n_anom).clip(0),        # packet loss: elevated, noisy
        rng.normal(55, 25, n_anom).clip(2),          # throughput: degraded, noisy
        rng.normal(2.6, 1.9, n_anom).clip(0),        # error rate: elevated, noisy
        rng.normal(2.4, 1.7, n_anom).clip(0),        # retransmit: elevated, noisy
        rng.normal(13, 7, n_anom).clip(0.5),         # jitter: elevated, noisy
    ])

    X = np.vstack([normal, anomalous])
    y = np.concatenate([np.zeros(n_norm), np.ones(n_anom)])

    idx = rng.permutation(len(X))
    return X[idx], y[idx]


def build_classifier(random_state: int = 42):
    """Single place the model hyperparameters are defined, so the training
    script, the API, and the tests can never drift out of sync with each
    other."""
    from sklearn.ensemble import RandomForestClassifier
    return RandomForestClassifier(
        n_estimators=200, max_depth=8, class_weight="balanced", random_state=random_state
    )


def load_model():
    """Load the trained model from disk. Raises FileNotFoundError with a
    helpful message if synthetic_demo.py hasn't been run yet."""
    import joblib
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"No trained model at {MODEL_PATH}. Run `python synthetic_demo.py` first."
        )
    return joblib.load(MODEL_PATH)


def features_from_dict(payload: dict):
    """Order a dict of {feature_name: value} into the fixed FEATURES order
    the model expects, raising a clear error on anything missing."""
    missing = [f for f in FEATURES if f not in payload]
    if missing:
        raise ValueError(f"Missing required feature(s): {', '.join(missing)}")
    return np.array([[payload[f] for f in FEATURES]])
