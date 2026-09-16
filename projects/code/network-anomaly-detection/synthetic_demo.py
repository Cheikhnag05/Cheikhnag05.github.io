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
    - out/model.joblib (loaded by api.py and dashboard.py)
"""

import json
import os

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import f1_score, classification_report
from sklearn.model_selection import train_test_split

from model import FEATURES, MODEL_PATH, OUT_DIR, build_classifier, make_synthetic_telemetry

CYAN = "#35e7ff"
VIOLET = "#9d6bff"
INK = "#0d1220"


def main() -> None:
    X, y = make_synthetic_telemetry()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=42
    )

    clf = build_classifier()
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)

    f1 = f1_score(y_test, preds)
    report = classification_report(y_test, preds, target_names=["normal", "anomaly"])
    print(f"F1-score (anomaly class), synthetic held-out set: {f1:.3f}\n")
    print(report)

    os.makedirs(OUT_DIR, exist_ok=True)

    joblib.dump(clf, MODEL_PATH)
    print(f"Wrote {MODEL_PATH} (loaded by api.py and dashboard.py)")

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
    print(f"Wrote {png_path}")
    print(f"Wrote {os.path.join(OUT_DIR, 'metrics.json')}")


if __name__ == "__main__":
    main()
