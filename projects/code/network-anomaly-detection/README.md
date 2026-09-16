# Network Anomaly Detection — public synthetic demo

A runnable, public reconstruction of the modeling approach behind the
"Network Anomaly Detection" case study on my portfolio: a Random Forest
classifier over engineered network-telemetry features.

**Why synthetic data:** the production system runs on Promobile's
proprietary network telemetry (8M+ rows/day), which I can't publish. This
demo generates a synthetic dataset with the same feature shape (latency,
packet loss, throughput, error rate, retransmit rate, jitter) and the same
minority-class anomaly pattern, so the classifier, evaluation and feature
importance analysis are fully inspectable and reproducible by anyone.

The real production system additionally wraps the model in a FastAPI
service and a Streamlit dashboard, and is covered by a 56-test pytest
suite — those are internal to Promobile's infrastructure and aren't in
this repo.

## Run it yourself

```bash
pip install -r requirements.txt
python synthetic_demo.py
```

This prints a classification report and F1-score for the run, and writes:

- `out/feature_importance.png` — real chart from this run
- `out/metrics.json` — the F1-score, consumed by the case study page

See the [case study](../../network-anomaly-detection.html) for the full
write-up of the production system.
