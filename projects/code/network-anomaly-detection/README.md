# Network Anomaly Detection — public synthetic demo

A runnable, public reconstruction of the modeling approach behind the
"Network Anomaly Detection" case study on my portfolio: a Random Forest
classifier over engineered network-telemetry features, wrapped in a
FastAPI service and a Streamlit dashboard, with an example pytest suite.

**Why synthetic data:** the production system runs on Promobile's
proprietary network telemetry (8M+ rows/day), which I can't publish. This
demo generates a synthetic dataset with the same feature shape (latency,
packet loss, throughput, error rate, retransmit rate, jitter) and the same
minority-class anomaly pattern, so the model, the API, and the dashboard
are fully inspectable and reproducible by anyone — same approach, same
service shapes, synthetic data standing in for the real telemetry.

**What's real vs. scaled down:** the model, the API, and the dashboard here
are the same code you'd write for the production version, just pointed at
synthetic data. What's scaled down is the test suite — this repo includes
11 example tests (data generator, model quality floor, API schema and
error handling) illustrating the same testing approach used in the
production 56-test suite, which additionally covers the ingestion
pipeline and infrastructure code that isn't published here.

## Files

| File | What it is |
|---|---|
| `model.py` | Shared source of truth: synthetic data generator, classifier config, prediction helpers. Imported by everything else so they can't drift out of sync. |
| `synthetic_demo.py` | Trains the model, prints a classification report, writes the feature-importance chart shown on the case study page, and saves `out/model.joblib`. |
| `api.py` | A small FastAPI service that loads the trained model and serves `/predict` — the same request/response shape as the production API. |
| `dashboard.py` | A Streamlit view scoring a fresh synthetic batch on each run and surfacing flagged anomalies — the same layout pattern as the production ops dashboard. |
| `tests/test_model.py` | 11 example tests: data generator shape/determinism, an F1 regression floor, and API schema/validation checks. |

## Run it yourself

```bash
pip install -r requirements.txt

# 1. Train the model (writes out/model.joblib, out/feature_importance.png, out/metrics.json)
python synthetic_demo.py

# 2. Serve predictions
uvicorn api:app --reload
# -> http://127.0.0.1:8000/docs for interactive Swagger UI
curl -s -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"latency_ms": 95, "packet_loss_pct": 3.1, "throughput_mbps": 40, "error_rate_pct": 3.4, "retransmit_rate_pct": 2.8, "jitter_ms": 18}'

# 3. Or the dashboard view
streamlit run dashboard.py

# 4. Run the tests
pytest -v
```

`synthetic_demo.py` prints a classification report and F1-score for the
run, and writes:

- `out/feature_importance.png` — real chart from this run
- `out/metrics.json` — the F1-score, consumed by the case study page
- `out/model.joblib` — loaded by `api.py` and `dashboard.py`

See the [case study](../../network-anomaly-detection.html) for the full
write-up of the production system.
