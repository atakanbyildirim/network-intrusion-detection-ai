# KDD Cup 1999 Veri Seti Kullanılarak Makine Öğrenmesi Tabanlı Ağ Saldırı Tespit Sistemi Tasarımı ve Uygulaması

## Özet

Bu çalışmada, ağ trafiği verileri üzerinden normal bağlantılar ile saldırı içeren bağlantıları ayırt edebilen makine öğrenmesi tabanlı bir saldırı tespit sistemi geliştirilmesi amaçlanmaktadır. Çalışmada KDD Cup 1999 veri seti kullanılacak, veri ön işleme adımlarından sonra birden fazla sınıflandırma modeli eğitilecek ve modeller doğruluk, kesinlik, duyarlılık, F1-skoru ve karmaşıklık matrisi gibi metriklerle karşılaştırılacaktır. En başarılı model, kullanıcıların örnek ağ trafiği kayıtları üzerinden tahmin alabileceği Streamlit tabanlı bir demo arayüzü ile sunulacaktır.

Anahtar Kelimeler: ağ güvenliği, saldırı tespiti, makine öğrenmesi, sınıflandırma, KDD Cup 1999

## 1. Giriş

Bilgisayar ağlarının yaygınlaşmasıyla birlikte kötü niyetli ağ trafiğinin erken tespit edilmesi kritik bir güvenlik ihtiyacı haline gelmiştir. Geleneksel imza tabanlı güvenlik sistemleri bilinen saldırıları tespit etmekte etkili olsa da, değişken saldırı biçimleri ve büyük hacimli ağ trafiği karşısında makine öğrenmesi tabanlı yaklaşımlar önemli avantajlar sunmaktadır.

Bu proje, Yapay Zekaya Giriş dersi kapsamında uçtan uca bir yapay zeka proje yaşam döngüsü izleyerek ağ saldırı tespit problemi üzerine odaklanmaktadır. Çalışma yalnızca model eğitimi ile sınırlı tutulmayacak; veri analizi, model karşılaştırması, performans değerlendirmesi, açıklanabilirlik, demo arayüzü ve teknik dokümantasyon aşamalarını da kapsayacaktır.

## 2. Problem Tanımı

Bu projenin temel problemi, ağ bağlantılarına ait sayısal ve kategorik özellikleri kullanarak her bir bağlantının normal trafik mi yoksa saldırı trafiği mi olduğunu tahmin etmektir. Problem, çok sınıflı sınıflandırma problemi olarak ele alınacaktır. Bununla birlikte final demo aşamasında çıktı, kullanıcıya hem genel durum hem de saldırı kategorisi olarak sunulabilir.

### 2.1 Problem Cümlesi

Verilen bir ağ trafiği kaydındaki bağlantı süresi, protokol türü, servis, bayrak bilgisi, paket/byte sayıları ve bağlantı istatistikleri gibi özellikler kullanılarak bağlantının normal veya saldırı sınıfına ait olup olmadığı nasıl doğru ve açıklanabilir şekilde tahmin edilebilir?

### 2.2 Amaçlar

- KDD Cup 1999 veri setini temizleyip makine öğrenmesine uygun hale getirmek
- Veri setindeki sınıf dağılımını ve öznitelik ilişkilerini keşifsel veri analizi ile incelemek
- En az üç klasik makine öğrenmesi algoritması ve bir yapay sinir ağı modeli denemek
- Modelleri aynı eğitim/test ayrımı üzerinde karşılaştırmak
- En başarılı modeli kayıt altına alarak demo arayüzünde kullanılabilir hale getirmek
- Sonuçları teknik rapor ve sunum dosyası ile akademik biçimde açıklamak

### 2.3 Kapsam

Proje, hazır ve açık kaynaklı KDD Cup 1999 veri seti üzerinde yürütülecektir. Sistem gerçek zamanlı ağ trafiği yakalama aracı olarak değil, veri seti tabanlı bir sınıflandırma ve demo uygulaması olarak tasarlanacaktır. Modelin tahminleri güvenlik karar destek amacı taşır; tek başına kesin saldırı kanıtı olarak değerlendirilmemelidir.

### 2.4 Paydaşlar

- Öğrenci proje grubu
- Ders yürütücüsü
- Ağ güvenliği alanında çalışan teknik kullanıcılar
- Makine öğrenmesi tabanlı güvenlik sistemlerini inceleyen araştırmacılar

### 2.5 Başarı Kriterleri

Başarılı bir sistem için yalnızca yüksek accuracy değeri yeterli görülmeyecektir. Saldırı sınıflarının dengesiz dağılımı nedeniyle precision, recall ve F1-score değerleri de dikkate alınacaktır. Özellikle saldırı kayıtlarının normal trafik olarak sınıflandırılması güvenlik açısından daha riskli olduğundan recall metriği ayrıca yorumlanacaktır.

## 3. Literatür Özeti

Bu bölümde saldırı tespit sistemleri, imza tabanlı yaklaşımlar, anomali tabanlı yaklaşımlar ve makine öğrenmesi tabanlı sınıflandırma yöntemleri özetlenecektir. KDD Cup 1999 veri setinin akademik çalışmalarda sık kullanılan bir benchmark olduğu, ancak sınıf dengesizliği ve tekrar eden kayıtlar gibi sınırlılıkları bulunduğu tartışılacaktır.

## 4. Veri Seti Tanıtımı

KDD Cup 1999 veri seti, ağ bağlantı kayıtlarından oluşan ve her kaydı normal trafik ya da belirli bir saldırı türü ile etiketleyen klasik bir ağ güvenliği veri setidir. Veri setinde süre, protokol, servis, bağlantı bayrağı, kaynak byte sayısı, hedef byte sayısı ve bağlantı istatistikleri gibi öznitelikler yer alır.

Bu bölümde şu bilgiler tablo ve grafiklerle sunulacaktır:

- Toplam kayıt sayısı
- Toplam öznitelik sayısı
- Kategorik ve sayısal öznitelikler
- Sınıf dağılımı
- Normal ve saldırı kayıt oranları

## 5. Veri Ön İşleme

Veri ön işleme aşamasında kategorik değişkenler sayısal forma dönüştürülecek, hedef sınıf ayrıştırılacak ve eğitim/test veri bölmesi oluşturulacaktır. Gerekli durumlarda sınıf dengesizliği için örnekleme veya class weight yaklaşımı değerlendirilecektir.

Planlanan işlemler:

- Eksik veya hatalı değer kontrolü
- Kategorik değişkenler için One-Hot Encoding
- Sayısal değişkenler için ölçeklendirme
- Hedef sınıfın ikili veya çok sınıflı yapıda hazırlanması
- Eğitim, doğrulama ve test ayrımı

## 6. Keşifsel Veri Analizi

Bu bölümde veri setinin istatistiksel özeti, sınıf dağılımları, korelasyon ilişkileri ve seçili özniteliklerin sınıflara göre değişimi incelenecektir. Grafikler Matplotlib, Seaborn veya Plotly ile üretilecektir.

## 7. Model Geliştirme

İlk model olarak Logistic Regression kullanılacaktır. Daha sonra Decision Tree, Random Forest ve MLP Neural Network modelleri denenerek performans karşılaştırması yapılacaktır. Her model için algoritma seçiminin gerekçesi, kullanılan hiperparametreler ve eğitim süreci açıklanacaktır.

## 8. Model Karşılaştırması

Modeller aynı test verisi üzerinde karşılaştırılacaktır. Karşılaştırma tablosunda accuracy, precision, recall, F1-score ve eğitim/tahmin süresi gibi değerler yer alacaktır.

## 9. Performans Metrikleri

Bu bölümde karmaşıklık matrisi ve sınıf bazlı metrikler yorumlanacaktır. Özellikle yanlış negatif ve yanlış pozitif örneklerin güvenlik açısından etkisi tartışılacaktır.

## 10. Hata Analizi

Yanlış sınıflandırılan örnekler incelenecek ve modelin hangi saldırı türlerinde zorlandığı açıklanacaktır. Sınıf dengesizliği, benzer ağ davranışları ve veri seti yapısının hatalara etkisi değerlendirilecektir.

## 11. Açıklanabilir Yapay Zeka

Model kararlarını yorumlamak için özellik önemleri ve mümkünse SHAP veya LIME analizi kullanılacaktır. Amaç, modelin hangi ağ trafiği özelliklerine daha fazla önem verdiğini göstermek ve karar sürecini daha şeffaf hale getirmektir.

## 12. Demo Arayüzü

Streamlit demo arayüzünde kullanıcı örnek bir ağ trafiği kaydı seçebilecek veya temel özellikleri girebilecektir. Arayüz tahmin sonucunu, model güvenini ve seçili modelin metrik özetini gösterecektir.

Beklenen demo çıktıları:

- Tahmin sonucu
- Saldırı türü veya normal trafik bilgisi
- Model güven değeri
- Confusion matrix görselleştirmesi
- Model karşılaştırma tablosu

## 13. Etik ve Sorumlu Kullanım

Bu sistem eğitim ve karar destek amacıyla tasarlanacaktır. Model çıktıları tek başına kesin güvenlik kararı olarak kullanılmamalıdır. Veri seti açık kaynaklı olduğundan kişisel veri riski sınırlıdır; ancak gerçek ağ trafiğiyle çalışılması durumunda KVKK/GDPR gibi veri gizliliği kurallarına uyulmalıdır. Ayrıca sistemin kötüye kullanım riskleri ve yanlış güvenlik algısı oluşturma ihtimali raporda tartışılacaktır.

## 14. Sonuç ve Gelecek Çalışmalar

Sonuç bölümünde en başarılı model, elde edilen metrikler ve demo uygulamasının katkısı özetlenecektir. Gelecek çalışmalarda daha güncel veri setleri, gerçek zamanlı trafik analizi, gelişmiş derin öğrenme modelleri ve model izleme süreçleri önerilecektir.

## 15. Kaynakça

Kaynakça IEEE formatına uygun şekilde düzenlenecektir. Kullanılacak temel kaynaklar:

- KDD Cup 1999 veri seti dokümantasyonu
- Scikit-learn dokümantasyonu
- Saldırı tespit sistemleri üzerine akademik makaleler
- SHAP veya LIME dokümantasyonu

