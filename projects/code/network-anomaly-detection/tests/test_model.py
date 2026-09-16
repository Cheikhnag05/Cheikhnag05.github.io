"""
Example test suite — network anomaly detection (public synthetic demo)
------------------------------------------------------------------------
A small, genuine set of tests covering the data generator, the model,
and the API — illustrating the same testing approach (deterministic
fixtures, a performance floor, API schema/error-handling checks) used
in the production 56-test suite, which also covers the ingestion
pipeline and Streamlit dashboard code not included in this public repo.

Run:
    pip install -r requirements.txt
    pytest -v
"""

import os
import sys

import numpy as np
import pytest
from fastapi.testclient import TestClient
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model import FEATURES, build_classifier, features_from_dict, make_synthetic_telemetry


# ---------- Data generator ----------

def test_synthetic_data_shape():
    X, y = make_synthetic_telemetry(n_rows=500, seed=1)
    assert X.shape == (500, len(FEATURES))
    assert y.shape == (500,)


def test_synthetic_data_anomaly_rate_is_approximate():
    X, y = make_synthetic_telemetry(n_rows=5000, anomaly_rate=0.08, seed=1)
    observed_rate = y.mean()
    assert 0.06 <= observed_rate <= 0.10


def test_synthetic_data_is_deterministic_for_a_fixed_seed():
    X1, y1 = make_synthetic_telemetry(n_rows=200, seed=99)
    X2, y2 = make_synthetic_telemetry(n_rows=200, seed=99)
    assert np.array_equal(X1, X2)
    assert np.array_equal(y1, y2)


# ---------- Model ----------

@pytest.fixture(scope="module")
def trained_model():
    X, y = make_synthetic_telemetry(seed=7)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=42
    )
    clf = build_classifier()
    clf.fit(X_train, y_train)
    return clf, X_test, y_test


def test_model_meets_f1_floor_on_holdout(trained_model):
    from sklearn.metrics import f1_score
    clf, X_test, y_test = trained_model
    preds = clf.predict(X_test)
    f1 = f1_score(y_test, preds)
    # Regression floor, not a target — catches a future change that
    # quietly tanks accuracy, without demanding the model stay static.
    assert f1 >= 0.85


def test_predict_proba_is_a_valid_probability(trained_model):
    clf, X_test, _ = trained_model
    proba = clf.predict_proba(X_test)
    assert proba.shape[1] == 2
    assert np.all(proba >= 0) and np.all(proba <= 1)
    assert np.allclose(proba.sum(axis=1), 1.0)


def test_feature_importances_align_with_feature_list(trained_model):
    clf, _, _ = trained_model
    importances = clf.feature_importances_
    assert len(importances) == len(FEATURES)
    assert np.isclose(importances.sum(), 1.0)


def test_features_from_dict_orders_correctly():
    payload = {f: float(i) for i, f in enumerate(FEATURES)}
    row = features_from_dict(payload)
    assert row.shape == (1, len(FEATURES))
    assert list(row[0]) == [float(i) for i in range(len(FEATURES))]


def test_features_from_dict_rejects_missing_feature():
    payload = {f: 1.0 for f in FEATURES[:-1]}  # drop the last required feature
    with pytest.raises(ValueError):
        features_from_dict(payload)


# ---------- API ----------

@pytest.fixture(scope="module")
def api_client(trained_model, tmp_path_factory):
    """Point the API at a freshly-trained model so these tests don't
    depend on synthetic_demo.py having been run first."""
    import joblib
    import model as model_module

    clf, _, _ = trained_model
    tmp_dir = tmp_path_factory.mktemp("model_out")
    model_path = tmp_dir / "model.joblib"
    joblib.dump(clf, model_path)

    original_path = model_module.MODEL_PATH
    model_module.MODEL_PATH = str(model_path)
    try:
        import api as api_module
        # TestClient as a context manager fires the app's startup event,
        # which loads the model from (the now-patched) model_module.MODEL_PATH.
        with TestClient(api_module.app) as client:
            yield client
    finally:
        model_module.MODEL_PATH = original_path


def test_health_endpoint(api_client):
    resp = api_client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True


def test_predict_endpoint_returns_expected_shape(api_client):
    payload = {
        "latency_ms": 95, "packet_loss_pct": 3.1, "throughput_mbps": 40,
        "error_rate_pct": 3.4, "retransmit_rate_pct": 2.8, "jitter_ms": 18,
    }
    resp = api_client.post("/predict", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert set(body.keys()) == {"anomaly", "anomaly_probability", "features_used"}
    assert 0.0 <= body["anomaly_probability"] <= 1.0


def test_predict_endpoint_rejects_missing_field(api_client):
    payload = {"latency_ms": 20, "packet_loss_pct": 0.5}  # missing required fields
    resp = api_client.post("/predict", json=payload)
    assert resp.status_code == 422
