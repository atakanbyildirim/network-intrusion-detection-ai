import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

from src.config import (
    CATEGORICAL_COLUMNS,
    MODELS_DIR,
    OUTPUTS_DIR,
    PROCESSED_DATA_DIR,
    TARGET_COLUMN,
    ensure_project_dirs,
)
from src.preprocess import prepare_dataset


def make_one_hot_encoder() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def build_preprocessor(feature_columns: list[str]) -> ColumnTransformer:
    numeric_columns = [col for col in feature_columns if col not in CATEGORICAL_COLUMNS]
    return ColumnTransformer(
        transformers=[
            ("categorical", make_one_hot_encoder(), CATEGORICAL_COLUMNS),
            ("numeric", StandardScaler(), numeric_columns),
        ],
        remainder="drop",
    )


def build_models(random_state: int) -> dict[str, object]:
    return {
        "logistic_regression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=random_state,
        ),
        "decision_tree": DecisionTreeClassifier(
            max_depth=18,
            class_weight="balanced",
            random_state=random_state,
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=120,
            max_depth=None,
            class_weight="balanced_subsample",
            n_jobs=-1,
            random_state=random_state,
        ),
        "mlp_neural_network": MLPClassifier(
            hidden_layer_sizes=(64, 32),
            max_iter=120,
            early_stopping=False,
            random_state=random_state,
        ),
    }


def evaluate_predictions(y_true: pd.Series, y_pred: list[str]) -> dict:
    labels = sorted(pd.Series(y_true).astype(str).unique().tolist())
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision_macro": precision_score(y_true, y_pred, average="macro", zero_division=0),
        "recall_macro": recall_score(y_true, y_pred, average="macro", zero_division=0),
        "f1_macro": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "precision_weighted": precision_score(y_true, y_pred, average="weighted", zero_division=0),
        "recall_weighted": recall_score(y_true, y_pred, average="weighted", zero_division=0),
        "f1_weighted": f1_score(y_true, y_pred, average="weighted", zero_division=0),
        "classification_report": classification_report(y_true, y_pred, zero_division=0, output_dict=True),
        "labels": labels,
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
    }


def train_all_models(
    target_mode: str,
    sample_size: int | None,
    random_state: int,
    force_preprocess: bool,
) -> dict:
    ensure_project_dirs()

    train_path = PROCESSED_DATA_DIR / "train.csv"
    test_path = PROCESSED_DATA_DIR / "test.csv"
    if force_preprocess or not train_path.exists() or not test_path.exists():
        train_df, test_df, metadata = prepare_dataset(
            target_mode=target_mode,
            sample_size=sample_size,
            random_state=random_state,
        )
    else:
        train_df = pd.read_csv(train_path)
        test_df = pd.read_csv(test_path)
        metadata_path = PROCESSED_DATA_DIR / "metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}

    feature_columns = [col for col in train_df.columns if col not in {"label", TARGET_COLUMN}]
    X_train = train_df[feature_columns]
    y_train = train_df[TARGET_COLUMN].astype(str)
    X_test = test_df[feature_columns]
    y_test = test_df[TARGET_COLUMN].astype(str)

    results = {}
    fitted_models = {}
    for model_name, estimator in build_models(random_state).items():
        print(f"Egitiliyor: {model_name}")
        pipeline = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor(feature_columns)),
                ("model", estimator),
            ]
        )
        pipeline.fit(X_train, y_train)
        predictions = pipeline.predict(X_test)
        metrics = evaluate_predictions(y_test, predictions)
        results[model_name] = {
            key: value
            for key, value in metrics.items()
            if key not in {"classification_report", "confusion_matrix"}
        }
        results[model_name]["classification_report"] = metrics["classification_report"]
        results[model_name]["confusion_matrix"] = metrics["confusion_matrix"]
        fitted_models[model_name] = pipeline
        print(f"{model_name} F1 macro: {metrics['f1_macro']:.4f}")

    best_model_name = max(results, key=lambda name: results[name]["f1_macro"])
    best_pipeline = fitted_models[best_model_name]

    model_payload = {
        "model_name": best_model_name,
        "pipeline": best_pipeline,
        "feature_columns": feature_columns,
        "target_mode": target_mode,
        "metadata": metadata,
    }
    joblib.dump(model_payload, MODELS_DIR / "best_model.pkl")

    summary_rows = []
    for name, metrics in results.items():
        summary_rows.append(
            {
                "model": name,
                "accuracy": metrics["accuracy"],
                "precision_macro": metrics["precision_macro"],
                "recall_macro": metrics["recall_macro"],
                "f1_macro": metrics["f1_macro"],
                "f1_weighted": metrics["f1_weighted"],
            }
        )
    pd.DataFrame(summary_rows).sort_values("f1_macro", ascending=False).to_csv(
        OUTPUTS_DIR / "model_comparison.csv",
        index=False,
    )

    report = {
        "best_model": best_model_name,
        "target_mode": target_mode,
        "results": results,
    }
    with (OUTPUTS_DIR / "metrics.json").open("w", encoding="utf-8") as file_obj:
        json.dump(report, file_obj, indent=2, ensure_ascii=False)

    labels = results[best_model_name]["labels"]
    pd.DataFrame(
        results[best_model_name]["confusion_matrix"],
        index=labels,
        columns=labels,
    ).to_csv(OUTPUTS_DIR / "confusion_matrix_best_model.csv")

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="KDD modellerini egit ve karsilastir.")
    parser.add_argument(
        "--target-mode",
        choices=["binary", "category", "multiclass"],
        default="category",
    )
    parser.add_argument("--sample-size", type=int, default=50000)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--force-preprocess", action="store_true")
    args = parser.parse_args()

    report = train_all_models(
        target_mode=args.target_mode,
        sample_size=args.sample_size,
        random_state=args.random_state,
        force_preprocess=args.force_preprocess,
    )
    print("Egitim tamamlandi.")
    print(f"En iyi model: {report['best_model']}")
    print(f"Metrikler: {OUTPUTS_DIR / 'metrics.json'}")
    print(f"Model dosyasi: {MODELS_DIR / 'best_model.pkl'}")


if __name__ == "__main__":
    main()
