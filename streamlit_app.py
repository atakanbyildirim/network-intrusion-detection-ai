import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.pkl"
TEST_PATH = PROJECT_ROOT / "data" / "processed" / "test.csv"
METRICS_PATH = PROJECT_ROOT / "outputs" / "metrics.json"
COMPARISON_PATH = PROJECT_ROOT / "outputs" / "model_comparison.csv"
CONFUSION_PATH = PROJECT_ROOT / "outputs" / "confusion_matrix_best_model.csv"


st.set_page_config(page_title="Ağ Saldırı Tespit Demo", layout="wide")
st.title("Ağ Saldırı Tespit Sistemi")

if not MODEL_PATH.exists():
    st.warning("Model dosyası bulunamadı. Önce eğitim komutunu çalıştırın.")
    st.code("py -m src.train_models --target-mode category --sample-size 50000 --force-preprocess")
    st.stop()

payload = joblib.load(MODEL_PATH)
st.caption(f"Aktif model: {payload['model_name']} | Hedef: {payload['target_mode']}")

left, right = st.columns([1, 1])

with left:
    st.subheader("Örnek Kayıt ile Tahmin")
    if TEST_PATH.exists():
        test_df = pd.read_csv(TEST_PATH)
        feature_columns = payload["feature_columns"]
        max_index = min(len(test_df) - 1, 500)
        selected_index = st.number_input("Test kaydı seç", min_value=0, max_value=max_index, value=0)
        row = test_df.iloc[[int(selected_index)]]
        prediction = payload["pipeline"].predict(row[feature_columns])[0]
        st.metric("Tahmin Sonucu", str(prediction))
        if "target" in row.columns:
            st.metric("Gerçek Etiket", str(row["target"].iloc[0]))
        if hasattr(payload["pipeline"], "predict_proba"):
            confidence = payload["pipeline"].predict_proba(row[feature_columns]).max()
            st.metric("Model Güveni", f"%{confidence * 100:.2f}")
        st.dataframe(row[feature_columns].T.rename(columns={row.index[0]: "değer"}), use_container_width=True)
    else:
        st.info("Test verisi bulunamadı. Önce preprocess veya train komutunu çalıştırın.")

with right:
    st.subheader("CSV Yükleyerek Tahmin")
    uploaded_file = st.file_uploader("KDD formatında CSV yükle", type=["csv"])
    if uploaded_file is not None:
        input_df = pd.read_csv(uploaded_file)
        feature_columns = payload["feature_columns"]
        missing = [col for col in feature_columns if col not in input_df.columns]
        if missing:
            st.error(f"Eksik kolonlar: {missing}")
        else:
            predictions = payload["pipeline"].predict(input_df[feature_columns])
            result_df = input_df.copy()
            result_df["prediction"] = predictions
            if hasattr(payload["pipeline"], "predict_proba"):
                result_df["confidence"] = payload["pipeline"].predict_proba(input_df[feature_columns]).max(axis=1)
            st.dataframe(result_df.head(100), use_container_width=True)

st.divider()
st.subheader("Model Performansı")

if COMPARISON_PATH.exists():
    st.write("Model karşılaştırması")
    st.dataframe(pd.read_csv(COMPARISON_PATH), use_container_width=True)

if CONFUSION_PATH.exists():
    st.write("En iyi model karmaşıklık matrisi")
    st.dataframe(pd.read_csv(CONFUSION_PATH, index_col=0), use_container_width=True)

if METRICS_PATH.exists():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    best_model = metrics["best_model"]
    best_metrics = metrics["results"][best_model]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Accuracy", f"{best_metrics['accuracy']:.4f}")
    c2.metric("Precision Macro", f"{best_metrics['precision_macro']:.4f}")
    c3.metric("Recall Macro", f"{best_metrics['recall_macro']:.4f}")
    c4.metric("F1 Macro", f"{best_metrics['f1_macro']:.4f}")

