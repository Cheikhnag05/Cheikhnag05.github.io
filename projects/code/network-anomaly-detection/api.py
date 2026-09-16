"""
FastAPI service — network anomaly detection (public synthetic demo)
------------------------------------------------------------------------
A small, runnable stand-in for the production FastAPI service described
on the case study page. It loads the model trained by synthetic_demo.py
and serves predictions over HTTP, with the same request/response shape
(feature dict in, anomaly flag + probability out) the production service
uses — just pointed at the synthetic model instead of the real one.

Run:
    python synthetic_demo.py        # trains + saves out/model.joblib (once)
    uvicorn api:app --reload        # starts the service on :8000

Try it:
    curl -s http://127.0.0.1:8000/health
    curl -s -X POST http://127.0.0.1:8000/predict \
      -H "Content-Type: application/json" \
      -d '{"latency_ms": 95, "packet_loss_pct": 3.1, "throughput_mbps": 40,
           "error_rate_pct": 3.4, "retransmit_rate_pct": 2.8, "jitter_ms": 18}'

Interactive docs (Swagger UI) once running: http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from model import FEATURES, features_from_dict, load_model

_model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the model once, at boot, so /health accurately reflects
    readiness and a bad model file fails fast instead of on someone's
    first request."""
    global _model
    try:
        _model = load_model()
    except FileNotFoundError:
        # Left unset — /health will report this; /predict raises a clear 503.
        _model = None
    yield


app = FastAPI(
    title="Network Anomaly Detection API (public synthetic demo)",
    description=(
        "Serves predictions from a Random Forest classifier trained on "
        "synthetic network telemetry. Public stand-in for Promobile's "
        "production anomaly-detection service — same request shape, "
        "same model class, synthetic data."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


def get_model():
    if _model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Run `python synthetic_demo.py` to train and save it first.",
        )
    return _model


class TelemetryReading(BaseModel):
    latency_ms: float = Field(..., ge=0, description="Round-trip latency in milliseconds")
    packet_loss_pct: float = Field(..., ge=0, le=100, description="Packet loss percentage")
    throughput_mbps: float = Field(..., ge=0, description="Throughput in Mbps")
    error_rate_pct: float = Field(..., ge=0, le=100, description="Error rate percentage")
    retransmit_rate_pct: float = Field(..., ge=0, le=100, description="Retransmit rate percentage")
    jitter_ms: float = Field(..., ge=0, description="Jitter in milliseconds")


class PredictionResponse(BaseModel):
    anomaly: bool
    anomaly_probability: float
    features_used: list[str]


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": _model is not None}


@app.get("/schema")
def schema():
    return {"features": FEATURES}


@app.post("/predict", response_model=PredictionResponse)
def predict(reading: TelemetryReading):
    clf = get_model()
    try:
        X = features_from_dict(reading.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    proba = float(clf.predict_proba(X)[0][1])
    return PredictionResponse(
        anomaly=bool(proba >= 0.5),
        anomaly_probability=round(proba, 4),
        features_used=FEATURES,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
