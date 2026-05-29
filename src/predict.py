import argparse
import json
from pathlib import Path

import joblib
import pandas as pd

from src.config import MODELS_DIR


def predict_rows(input_csv: Path) -> pd.DataFrame:
    payload = joblib.load(MODELS_DIR / "best_model.pkl")
    df = pd.read_csv(input_csv)
    feature_columns = payload["feature_columns"]
    missing = [col for col in feature_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Tahmin dosyasinda eksik kolonlar var: {missing}")

    predictions = payload["pipeline"].predict(df[feature_columns])
    result = df.copy()
    result["prediction"] = predictions

    if hasattr(payload["pipeline"], "predict_proba"):
        probabilities = payload["pipeline"].predict_proba(df[feature_columns])
        result["confidence"] = probabilities.max(axis=1)
    return result


def predict_json(row_json: str) -> dict:
    payload = joblib.load(MODELS_DIR / "best_model.pkl")
    row = json.loads(row_json)
    feature_columns = payload["feature_columns"]
    df = pd.DataFrame([row])
    missing = [col for col in feature_columns if col not in df.columns]
    if missing:
        raise ValueError(f"JSON girdisinde eksik kolonlar var: {missing}")

    prediction = payload["pipeline"].predict(df[feature_columns])[0]
    response = {"prediction": str(prediction)}
    if hasattr(payload["pipeline"], "predict_proba"):
        probabilities = payload["pipeline"].predict_proba(df[feature_columns])
        response["confidence"] = float(probabilities.max())
    return response


def main() -> None:
    parser = argparse.ArgumentParser(description="Kayitli model ile tahmin yap.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--csv", type=Path, help="Tahmin edilecek CSV dosyasi.")
    group.add_argument("--json", type=str, help="Tek satirlik JSON girdi.")
    parser.add_argument("--output", type=Path, default=None, help="CSV tahmin cikti dosyasi.")
    args = parser.parse_args()

    if args.csv:
        result = predict_rows(args.csv)
        if args.output:
            result.to_csv(args.output, index=False)
            print(f"Tahminler kaydedildi: {args.output}")
        else:
            print(result.head(20).to_string(index=False))
    else:
        print(json.dumps(predict_json(args.json), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

