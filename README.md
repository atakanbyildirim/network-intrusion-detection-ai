# Ağ Trafiği Verileri Üzerinden Yapay Zeka Destekli Saldırı Tespit Sistemi

Bu depo, Yapay Zekaya Giriş dersi dönem projesi için hazırlanacak ağ saldırı tespit sisteminin çalışma alanıdır. Projede KDD Cup 1999 veri seti kullanılarak ağ bağlantılarının normal trafik veya saldırı sınıfı olarak sınıflandırılması hedeflenmektedir.

## Proje Amacı

Amaç, ağ trafiği kayıtlarından makine öğrenmesi modelleri ile saldırı tespiti yapabilen, performansı metriklerle değerlendirilen ve Streamlit arayüzü ile demo edilebilen uçtan uca bir yapay zeka uygulaması geliştirmektir.

## Veri Seti

- Dataset: KDD Cup 1999 Network Intrusion Detection
- Kaynak: Kaggle / KDD Cup 1999
- Problem türü: Sınıflandırma ve anomali tespiti
- Hedef çıktı: Normal trafik veya saldırı türü tahmini

## Planlanan Klasör Yapısı

```text
network-intrusion-detection-ai/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_baseline_model.ipynb
│   └── 03_model_comparison.ipynb
├── src/
│   ├── preprocess.py
│   ├── train_models.py
│   ├── evaluate.py
│   └── predict.py
├── api/
│   └── app.py
├── docs/
│   ├── teknik_rapor_taslak.md
│   └── sunum_plani.md
├── models/
│   └── best_model.pkl
├── streamlit_app.py
├── requirements.txt
└── README.md
```

## Kullanılacak Modeller

İlk aşamada aşağıdaki modeller karşılaştırılacaktır:

- Logistic Regression
- Decision Tree
- Random Forest
- MLP Neural Network

Gerekirse XGBoost veya LightGBM bonus model olarak eklenecektir.

## Başarı Metrikleri

- Accuracy
- Precision
- Recall
- F1-score
- Confusion Matrix
- Çok sınıflı sınıflandırma için macro ve weighted ortalamalar

## Final Teslim Paketi

- GitHub repo linki
- En az 15 sayfalık IEEE formatında teknik rapor: `docs/teknik_rapor.pdf`
- Çalışan Streamlit veya Flask demo: `streamlit_app.py` ve `api/app.py`
- En fazla 15 slaytlık sunum dosyası: `docs/sunum.pptx`
- Eğitilmiş model dosyası: `models/best_model.pkl`
- README kullanım kılavuzu
- requirements.txt

## Güncel Model Sonuçları

50.000 örnekli KDD Cup 1999 alt kümesi üzerinde en iyi model Random Forest olmuştur.

| Model | Accuracy | Macro F1 | Weighted F1 |
| --- | ---: | ---: | ---: |
| Random Forest | 0.9992 | 0.7751 | 0.9991 |
| MLP Neural Network | 0.9991 | 0.7748 | 0.9990 |
| Decision Tree | 0.9988 | 0.7647 | 0.9987 |
| Logistic Regression | 0.9967 | 0.7207 | 0.9969 |

Not: Veri seti dengesiz olduğu için accuracy çok yüksek görünür. Rapor ve sunumda macro F1 ayrıca yorumlanmıştır.

## Çalıştırma

Detaylı adım adım kullanım için:

```text
docs/calistirma_ve_yonetim_notlari.md
```

Kısa akış:

```powershell
cd C:\Users\MEZARC1\Desktop\network-intrusion-detection-ai
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

KDD dosyasını `data/raw/` içine koyduktan sonra:

```powershell
py -m src.preprocess --target-mode category --sample-size 50000
py -m src.train_models --target-mode category --sample-size 50000 --force-preprocess
py -m src.generate_artifacts
py -m streamlit run streamlit_app.py
```

Streamlit demo varsayılan olarak şu adreste açılır:

```text
http://localhost:8501
```

Opsiyonel API:

```powershell
py -m uvicorn api.app:app --reload
```
