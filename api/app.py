from pathlib import Path
import sys

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import MODELS_DIR  # noqa: E402


class PredictRequest(BaseModel):
    rows: list[dict]


app = FastAPI(title="Network Intrusion Detection API")


def load_payload() -> dict:
    model_path = MODELS_DIR / "best_model.pkl"
    if not model_path.exists():
        raise FileNotFoundError("Model dosyasi bulunamadi. Once egitim komutunu calistirin.")
    return joblib.load(model_path)


@app.get("/")
def root() -> dict:
    return {"status": "ok", "message": "Network Intrusion Detection API"}


@app.post("/predict")
def predict(request: PredictRequest) -> dict:
    try:
        payload = load_payload()
        df = pd.DataFrame(request.rows)
        feature_columns = payload["feature_columns"]
        missing = [col for col in feature_columns if col not in df.columns]
        if missing:
            raise HTTPException(status_code=400, detail={"missing_columns": missing})

        predictions = payload["pipeline"].predict(df[feature_columns])
        response = [{"prediction": str(prediction)} for prediction in predictions]

        if hasattr(payload["pipeline"], "predict_proba"):
            probabilities = payload["pipeline"].predict_proba(df[feature_columns])
            for item, confidence in zip(response, probabilities.max(axis=1)):
                item["confidence"] = float(confidence)
        return {"model": payload["model_name"], "results": response}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

