import argparse
import json

import joblib
import pandas as pd

from src.config import MODELS_DIR, OUTPUTS_DIR, PROCESSED_DATA_DIR, TARGET_COLUMN
from src.train_models import evaluate_predictions


def evaluate_saved_model() -> dict:
    payload = joblib.load(MODELS_DIR / "best_model.pkl")
    test_df = pd.read_csv(PROCESSED_DATA_DIR / "test.csv")
    feature_columns = payload["feature_columns"]
    y_true = test_df[TARGET_COLUMN].astype(str)
    y_pred = payload["pipeline"].predict(test_df[feature_columns])
    metrics = evaluate_predictions(y_true, y_pred)

    report = {
        "model_name": payload["model_name"],
        "metrics": metrics,
    }
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    with (OUTPUTS_DIR / "evaluation_saved_model.json").open("w", encoding="utf-8") as file_obj:
        json.dump(report, file_obj, indent=2, ensure_ascii=False)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Kayitli en iyi modeli test verisiyle degerlendir.")
    parser.parse_args()
    report = evaluate_saved_model()
    metrics = report["metrics"]
    print(f"Model: {report['model_name']}")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"F1 macro: {metrics['f1_macro']:.4f}")
    print(f"Rapor: {OUTPUTS_DIR / 'evaluation_saved_model.json'}")


if __name__ == "__main__":
    main()

