# Çalıştırma ve Yönetim Notları

Bu notlar projeyi adım adım çalıştırmak ve yönetmek için hazırlanmıştır. Komutları PowerShell içinde çalıştır.

## 1. Proje Klasörüne Gir

```powershell
cd C:\Users\MEZARC1\Desktop\network-intrusion-detection-ai
```

## 2. Python Ortamı Hazırla

Önerilen yöntem sanal ortam kullanmaktır.

Not: Makine öğrenmesi kütüphaneleri için Python 3.10, 3.11 veya 3.12 daha sorunsuzdur. Eğer Python 3.14 ile paket kurulum hatası alırsan Python 3.11 kurup sanal ortamı onunla oluştur.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

Eğer `pip` bulunamadı hatası alırsan önce şunu dene:

```powershell
py -m ensurepip --upgrade
```

## 3. Veri Setini Yerleştir

KDD Cup 1999 veri setini indir ve ham dosyayı şu klasöre koy:

```text
data/raw/
```

Kabul edilen örnek dosya adları:

```text
data/raw/kddcup.data_10_percent_corrected
data/raw/kddcup.data_10_percent_corrected.csv
data/raw/kddcup.data_10_percent_corrected.zip
```

Veri dosyasını GitHub'a yükleme. `.gitignore` ham veriyi dışarıda bırakacak şekilde ayarlandı.

## 4. Veri Ön İşleme

Veriyi eğitim ve test dosyalarına ayırmak için:

```powershell
py -m src.preprocess --target-mode category --sample-size 50000
```

Çıktılar:

```text
data/processed/train.csv
data/processed/test.csv
data/processed/metadata.json
```

Hedef modu seçenekleri:

```text
binary      normal / attack
category    normal / dos / probe / r2l / u2r / other_attack
multiclass  normal, neptune, smurf gibi ham sınıflar
```

Ödev için en dengeli anlatım genelde `category` modudur.

## 5. Modelleri Eğit

Hızlı ve yeterli bir ilk eğitim:

```powershell
py -m src.train_models --target-mode category --sample-size 50000 --force-preprocess
```

Daha büyük eğitim için örnek sayısını artırabilirsin:

```powershell
py -m src.train_models --target-mode category --sample-size 150000 --force-preprocess
```

Tüm veriyle eğitim yapmak istersen `--sample-size` değerini kaldır:

```powershell
py -m src.train_models --target-mode category --force-preprocess
```

Çıktılar:

```text
models/best_model.pkl
outputs/metrics.json
outputs/model_comparison.csv
outputs/confusion_matrix_best_model.csv
```

Bu projede yapılan son eğitimde en iyi model `random_forest` olmuştur.

```text
Accuracy: 0.9992
Macro F1: 0.7751
Weighted F1: 0.9991
```

## 6. Kaydedilen Modeli Tekrar Değerlendir

```powershell
py -m src.evaluate
```

Çıktı:

```text
outputs/evaluation_saved_model.json
```

## 7. CSV ile Tahmin Yap

Tahmin için KDD kolonlarını içeren bir CSV dosyası hazırla. Örnek:

```powershell
py -m src.predict --csv data/processed/test.csv --output outputs/test_predictions.csv
```

Tek satırlık JSON ile tahmin de yapılabilir; ama 41 özellik gerektiği için demo aşamasında CSV veya Streamlit daha pratiktir.

## 8. Streamlit Demo Çalıştır

```powershell
py -m streamlit run streamlit_app.py
```

Tarayıcıda genelde şu adres açılır:

```text
http://localhost:8501
```

Demo içinde:

- Test verisinden örnek kayıt seçebilirsin
- Tahmin sonucunu görebilirsin
- Gerçek etiket ile model tahminini karşılaştırabilirsin
- Model karşılaştırma tablosunu ve confusion matrix çıktısını gösterebilirsin
- CSV yükleyerek toplu tahmin alabilirsin

## 9. FastAPI Demo Çalıştır

Streamlit yeterli olur; ama API göstermek istersen:

```powershell
py -m uvicorn api.app:app --reload
```

API adresi:

```text
http://localhost:8000
```

Swagger arayüzü:

```text
http://localhost:8000/docs
```

## 10. Projeyi Yönetme Sırası

Önerilen çalışma sırası:

1. README ve rapor taslağını oku.
2. Dataseti `data/raw/` içine koy.
3. `src.preprocess` komutunu çalıştır.
4. `src.train_models` komutunu çalıştır.
5. `outputs/model_comparison.csv` dosyasından en iyi modeli incele.
6. Streamlit demo aç ve canlı demo akışını test et.
7. `py -m src.generate_artifacts` ile grafik, PDF rapor ve PPTX sunumu üret.
8. Rapor ve sunum dosyalarını kontrol et.
9. GitHub'a düzenli commit at.

## 11. GitHub Yönetimi

Kılavuz en az 10 commit istediği için her aşamayı küçük commitlere böl:

```powershell
git status
git add README.md docs src streamlit_app.py requirements.txt
git commit -m "Initialize intrusion detection project structure"
```

Sonraki commit örnekleri:

```text
Add preprocessing pipeline
Add model training scripts
Add evaluation reports
Add Streamlit demo
Update technical report draft
Add presentation outline
Document setup instructions
Add model comparison results
Finalize README usage guide
Prepare final delivery package
```

GitHub'da boş repo oluşturduktan sonra hazır push scripti kullanılabilir:

```powershell
cd C:\Users\MEZARC1\Desktop\network-intrusion-detection-ai
.\scripts\push_to_github.ps1 -RepoUrl "https://github.com/KULLANICI_ADI/network-intrusion-detection-ai.git"
```

Ham veri, model dosyası çok büyükse ve GitHub'a koymak istemezsen `.gitignore` zaten bunları dışarıda bırakır. Ancak ödev finalinde model dosyası istenirse dosyayı ayrıca teslim paketine koy.

## 12. Rapor İçin Doldurulacak Yerler

Model eğitimi bittikten sonra rapora şunları ekle:

- Dataset toplam kayıt sayısı
- Sınıf dağılım grafiği
- Eksik veri kontrolü
- Model karşılaştırma tablosu
- En iyi modelin confusion matrix çıktısı
- Accuracy, precision, recall, F1-score yorumu
- Hata analizi
- Streamlit ekran görüntüsü
- Etik ve sorumlu kullanım değerlendirmesi
