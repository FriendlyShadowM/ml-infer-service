from fastapi import FastAPI
from fastapi.responses import JSONResponse
from .schemas import PredictRequest, PredictResponse, HealthResponse
from .model import load_model, predict
from .utils import timer

app = FastAPI(title="ML Inference Service", version="0.1.0")


@app.on_event("startup")
def _startup():
    # Load model once at startup (use weights_path if you have a .pt file)
    load_model(weights_path=None, device="cpu")


@app.get("/health", response_model=HealthResponse)
def health():
    try:
        _ = load_model()
        return HealthResponse(status="ok", model_ready=True)
    except Exception:
        return HealthResponse(status="degraded", model_ready=False)


@app.post("/predict", response_model=PredictResponse)
def predict_endpoint(req: PredictRequest):
    with timer() as elapsed:
        out = predict(req.features)
    headers = {"Server-Timing": f"infer;dur={elapsed()*1000:.2f}"}
    return JSONResponse(content=out, headers=headers)
