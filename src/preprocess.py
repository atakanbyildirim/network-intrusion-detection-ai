import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import (
    CATEGORICAL_COLUMNS,
    KDD_COLUMNS,
    PROCESSED_DATA_DIR,
    RAW_DATA_DIR,
    TARGET_COLUMN,
    attack_category,
    ensure_project_dirs,
    normalize_label,
)


SUPPORTED_EXTENSIONS = {".csv", ".data", ".txt", ".gz", ".zip", ".corrected"}


def find_raw_file(raw_dir: Path = RAW_DATA_DIR) -> Path:
    candidates = [
        path
        for path in raw_dir.iterdir()
        if path.is_file()
        and not path.name.startswith(".")
        and (path.suffix.lower() in SUPPORTED_EXTENSIONS or path.suffix == "")
    ]
    if not candidates:
        raise FileNotFoundError(
            "Ham veri bulunamadi. KDD dosyasini data/raw klasorune koyun. "
            "Ornek: kddcup.data_10_percent_corrected veya CSV dosyasi."
        )
    return sorted(candidates, key=lambda p: p.stat().st_size, reverse=True)[0]


def _read_zip(path: Path) -> pd.DataFrame:
    with ZipFile(path) as archive:
        members = [
            name
            for name in archive.namelist()
            if Path(name).suffix.lower() in {".csv", ".data", ".txt"}
        ]
        if not members:
            raise ValueError(f"Zip icinde okunabilir veri dosyasi yok: {path}")
        with archive.open(members[0]) as file_obj:
            return pd.read_csv(file_obj, header=None, on_bad_lines="skip")


def read_kdd_file(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".zip":
        df = _read_zip(path)
    elif path.suffix.lower() == ".csv":
        df = pd.read_csv(path, on_bad_lines="skip")
        lowered_columns = {str(col).strip().lower() for col in df.columns}
        if "label" not in lowered_columns and "target" not in lowered_columns:
            df = pd.read_csv(path, header=None, on_bad_lines="skip")
    else:
        df = pd.read_csv(path, header=None, on_bad_lines="skip")

    if "label" not in df.columns:
        if df.shape[1] == len(KDD_COLUMNS):
            df.columns = KDD_COLUMNS
        elif df.shape[1] == len(KDD_COLUMNS) + 1:
            # NSL-KDD style files may contain a difficulty column after label.
            df.columns = KDD_COLUMNS + ["difficulty"]
            df = df.drop(columns=["difficulty"])
        else:
            df = pd.read_csv(path, header=None, on_bad_lines="skip")
            if df.shape[1] == len(KDD_COLUMNS):
                df.columns = KDD_COLUMNS
            elif df.shape[1] == len(KDD_COLUMNS) + 1:
                df.columns = KDD_COLUMNS + ["difficulty"]
                df = df.drop(columns=["difficulty"])
            else:
                raise ValueError(
                    f"Beklenmeyen kolon sayisi: {df.shape[1]}. "
                    f"KDD icin {len(KDD_COLUMNS)} kolon beklenir."
                )

    df.columns = [str(col).strip() for col in df.columns]
    return df


def add_target(df: pd.DataFrame, target_mode: str) -> pd.DataFrame:
    result = df.copy()
    if "label" not in result.columns:
        raise ValueError("Veri setinde label kolonu bulunamadi.")

    labels = result["label"].map(normalize_label)
    if target_mode == "binary":
        result[TARGET_COLUMN] = labels.map(lambda value: "normal" if value == "normal" else "attack")
    elif target_mode == "category":
        result[TARGET_COLUMN] = labels.map(attack_category)
    elif target_mode == "multiclass":
        result[TARGET_COLUMN] = labels
    else:
        raise ValueError("target_mode binary, category veya multiclass olmali.")
    return result


def prepare_dataset(
    input_path: Path | None = None,
    target_mode: str = "category",
    sample_size: int | None = None,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    ensure_project_dirs()
    raw_path = input_path or find_raw_file()
    df = read_kdd_file(raw_path)
    df = add_target(df, target_mode)

    if sample_size and sample_size > 0 and len(df) > sample_size:
        df = df.sample(n=sample_size, random_state=random_state)

    missing_required = [col for col in CATEGORICAL_COLUMNS if col not in df.columns]
    if missing_required:
        raise ValueError(f"Eksik zorunlu kolonlar: {missing_required}")

    stratify = df[TARGET_COLUMN] if df[TARGET_COLUMN].nunique() > 1 else None
    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify,
    )

    metadata = {
        "raw_file": str(raw_path),
        "target_mode": target_mode,
        "row_count": int(len(df)),
        "train_count": int(len(train_df)),
        "test_count": int(len(test_df)),
        "target_distribution": df[TARGET_COLUMN].value_counts().to_dict(),
        "categorical_columns": CATEGORICAL_COLUMNS,
        "feature_columns": [
            col for col in df.columns if col not in {"label", TARGET_COLUMN}
        ],
    }

    train_df.to_csv(PROCESSED_DATA_DIR / "train.csv", index=False)
    test_df.to_csv(PROCESSED_DATA_DIR / "test.csv", index=False)
    with (PROCESSED_DATA_DIR / "metadata.json").open("w", encoding="utf-8") as file_obj:
        json.dump(metadata, file_obj, indent=2, ensure_ascii=False)

    return train_df, test_df, metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="KDD veri setini hazirla.")
    parser.add_argument("--input", type=Path, default=None, help="Ham veri dosyasi yolu.")
    parser.add_argument(
        "--target-mode",
        choices=["binary", "category", "multiclass"],
        default="category",
        help="Hedef sinif bicimi.",
    )
    parser.add_argument("--sample-size", type=int, default=None, help="Hizli deneme icin ornek sayisi.")
    parser.add_argument("--test-size", type=float, default=0.2, help="Test orani.")
    args = parser.parse_args()

    _, _, metadata = prepare_dataset(
        input_path=args.input,
        target_mode=args.target_mode,
        sample_size=args.sample_size,
        test_size=args.test_size,
    )
    print("Veri hazirlama tamamlandi.")
    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
