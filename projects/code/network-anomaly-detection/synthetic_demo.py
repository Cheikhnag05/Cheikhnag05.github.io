"""
Network Anomaly Detection — public synthetic demo
------------------------------------------------------------------------
Promobile's real network telemetry is proprietary, so this repo can't
ship the production dataset or the production FastAPI/Streamlit code.
This script is a public, runnable reconstruction of the *same approach*
(Random Forest classifier over engineered telemetry features) trained
on synthetic data, so the modeling technique is fully inspectable.

Run:
    pip install -r requirements.txt
    python synthetic_demo.py

Outputs:
    - Console: classification report + F1 score on a held-out split
    - out/feature_importance.png (real chart from this run)
    - out/metrics.json
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, classification_report
from sklearn.model_selection import train_test_split

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out")

CYAN = "#35e7ff"
VIOLET = "#9d6bff"
INK = "#0d1220"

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


def main() -> None:
    X, y = make_synthetic_telemetry()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=42
    )

    clf = RandomForestClassifier(
        n_estimators=200, max_depth=8, class_weight="balanced", random_state=42
    )
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)

    f1 = f1_score(y_test, preds)
    report = classification_report(y_test, preds, target_names=["normal", "anomaly"])
    print(f"F1-score (anomaly class), synthetic held-out set: {f1:.3f}\n")
    print(report)

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "metrics.json"), "w") as f:
        json.dump({"f1_score_anomaly_class": round(float(f1), 3)}, f, indent=2)

    importances = clf.feature_importances_
    order = np.argsort(importances)[::-1]

    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=160)
    fig.patch.set_facecolor(INK)
    ax.set_facecolor(INK)
    colors = [CYAN if i % 2 == 0 else VIOLET for i in range(len(order))]
    ax.barh([FEATURES[i] for i in order][::-1], importances[order][::-1], color=colors[::-1])
    ax.set_title("Feature importance — Random Forest (synthetic data)", color="#eef1fb", fontsize=11, pad=10)
    ax.set_xlabel("Relative importance", color="#cfd6ee", fontsize=9)
    ax.tick_params(colors="#9aa4c4", labelsize=9)
    for spine in ax.spines.values():
        spine.set_color("#2a3358")
    ax.grid(axis="x", color="#2a3358", linewidth=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    png_path = os.path.join(OUT_DIR, "feature_importance.png")
    fig.savefig(png_path, facecolor=INK)
    plt.close(fig)
    print(f"\nWrote {png_path}")
    print(f"Wrote {os.path.join(OUT_DIR, 'metrics.json')}")


if __name__ == "__main__":
    main()
