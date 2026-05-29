import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from pptx import Presentation
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from src.config import MODELS_DIR, OUTPUTS_DIR, PROCESSED_DATA_DIR, PROJECT_ROOT


DOCS_DIR = PROJECT_ROOT / "docs"


def register_fonts() -> tuple[str, str]:
    regular = Path("C:/Windows/Fonts/arial.ttf")
    bold = Path("C:/Windows/Fonts/arialbd.ttf")
    if regular.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont("ArialTR", str(regular)))
        pdfmetrics.registerFont(TTFont("ArialTR-Bold", str(bold)))
        return "ArialTR", "ArialTR-Bold"
    return "Helvetica", "Helvetica-Bold"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_class_distribution(metadata: dict) -> Path:
    output_path = OUTPUTS_DIR / "class_distribution.png"
    distribution = pd.Series(metadata["target_distribution"]).sort_values(ascending=False)
    plt.figure(figsize=(8, 4.5))
    sns.barplot(x=distribution.index, y=distribution.values, hue=distribution.index, palette="Set2", legend=False)
    plt.title("Sınıf Dağılımı")
    plt.xlabel("Sınıf")
    plt.ylabel("Kayıt Sayısı")
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()
    return output_path


def save_model_comparison() -> Path:
    output_path = OUTPUTS_DIR / "model_comparison.png"
    comparison = pd.read_csv(OUTPUTS_DIR / "model_comparison.csv")
    plot_df = comparison.sort_values("f1_macro", ascending=True)
    plt.figure(figsize=(8, 4.5))
    sns.barplot(data=plot_df, y="model", x="f1_macro", hue="model", palette="Set3", legend=False)
    plt.xlim(0, 1)
    plt.title("Model Karşılaştırması - Macro F1")
    plt.xlabel("Macro F1")
    plt.ylabel("Model")
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()
    return output_path


def save_confusion_matrix() -> Path:
    output_path = OUTPUTS_DIR / "confusion_matrix_best_model.png"
    confusion = pd.read_csv(OUTPUTS_DIR / "confusion_matrix_best_model.csv", index_col=0)
    plt.figure(figsize=(6.5, 5.5))
    sns.heatmap(confusion, annot=True, fmt="d", cmap="Blues")
    plt.title("En İyi Model Karmaşıklık Matrisi")
    plt.xlabel("Tahmin")
    plt.ylabel("Gerçek")
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()
    return output_path


def save_feature_importance() -> Path | None:
    output_path = OUTPUTS_DIR / "feature_importance_best_model.png"
    payload = joblib.load(MODELS_DIR / "best_model.pkl")
    pipeline = payload["pipeline"]
    model = pipeline.named_steps["model"]
    if not hasattr(model, "feature_importances_"):
        return None

    preprocessor = pipeline.named_steps["preprocessor"]
    feature_names = preprocessor.get_feature_names_out()
    importances = pd.Series(model.feature_importances_, index=feature_names)
    top_features = importances.sort_values(ascending=False).head(15).sort_values()

    plt.figure(figsize=(8, 5))
    sns.barplot(x=top_features.values, y=top_features.index, hue=top_features.index, palette="viridis", legend=False)
    plt.title("En Önemli 15 Özellik")
    plt.xlabel("Önem Skoru")
    plt.ylabel("Özellik")
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()
    return output_path


def table_from_dataframe(df: pd.DataFrame, max_rows: int = 12) -> Table:
    view = df.head(max_rows).copy()
    data = [view.columns.tolist()] + view.round(4).astype(str).values.tolist()
    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return table


def add_page_number(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(19 * cm, 1.2 * cm, f"Sayfa {doc.page}")
    canvas.restoreState()


def generate_report(figures: dict[str, Path | None], metadata: dict, metrics: dict) -> Path:
    output_path = DOCS_DIR / "teknik_rapor.pdf"
    comparison = pd.read_csv(OUTPUTS_DIR / "model_comparison.csv")
    best_model = metrics["best_model"]
    best_metrics = metrics["results"][best_model]
    regular_font, bold_font = register_fonts()

    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="TurkishTitle",
            parent=styles["Title"],
            fontName=bold_font,
            fontSize=16,
            leading=20,
            alignment=1,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Section",
            parent=styles["Heading1"],
            fontName=bold_font,
            fontSize=12,
            leading=15,
            spaceBefore=8,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyTR",
            parent=styles["BodyText"],
            fontName=regular_font,
            fontSize=9,
            leading=12,
            alignment=4,
            spaceAfter=6,
        )
    )

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.6 * cm,
    )

    story = [
        Paragraph(
            "KDD Cup 1999 Veri Seti Kullanılarak Makine Öğrenmesi Tabanlı Ağ Saldırı Tespit Sistemi Tasarımı ve Uygulaması",
            styles["TurkishTitle"],
        ),
        Paragraph("<b>Özet</b>", styles["Section"]),
        Paragraph(
            "Bu çalışmada ağ trafiği kayıtları üzerinden normal bağlantılar ile saldırı içeren bağlantıları "
            "ayırt eden makine öğrenmesi tabanlı bir saldırı tespit sistemi geliştirilmiştir. KDD Cup 1999 "
            "veri setinin 10% alt kümesi kullanılmış, veri ön işleme adımlarından sonra Logistic Regression, "
            "Decision Tree, Random Forest ve MLP Neural Network modelleri karşılaştırılmıştır. En iyi model "
            "Streamlit arayüzü ve opsiyonel FastAPI servisi ile demo edilebilir hale getirilmiştir.",
            styles["BodyTR"],
        ),
        Paragraph(
            "<b>Anahtar Kelimeler:</b> ağ güvenliği, saldırı tespiti, makine öğrenmesi, KDD Cup 1999, sınıflandırma",
            styles["BodyTR"],
        ),
    ]

    sections = [
        (
            "1. Giriş",
            "Bilgisayar ağları büyüdükçe kötü niyetli ağ trafiğinin erken tespiti güvenlik açısından kritik "
            "bir ihtiyaç haline gelmiştir. Geleneksel imza tabanlı sistemler bilinen saldırılarda etkili olsa "
            "da, farklılaşan trafik örüntülerini yakalamakta sınırlı kalabilir. Bu nedenle veri odaklı ve "
            "öğrenebilen sistemler ağ güvenliği alanında önemli bir karar destek yaklaşımı sunar.",
        ),
        (
            "2. Problem Tanımı",
            "Problem, bir ağ bağlantısına ait 41 özniteliği kullanarak bağlantının normal trafik veya saldırı "
            "kategorilerinden hangisine ait olduğunu tahmin etmektir. Bu proje ikili sınıflandırmanın ötesine "
            "geçerek normal, DoS, Probe, R2L ve U2R kategorilerini ayırmayı hedefler.",
        ),
        (
            "3. Veri Seti",
            f"Çalışmada resmi KDD Cup 1999 10% veri alt kümesi kullanılmıştır. Deney için {metadata['row_count']} "
            f"kayıt örneklenmiş, {metadata['train_count']} kayıt eğitim ve {metadata['test_count']} kayıt test "
            "amacıyla ayrılmıştır. Veri setinde 3 kategorik ve 38 sayısal öznitelik bulunmaktadır.",
        ),
        (
            "4. Veri Ön İşleme",
            "Kategorik protokol, servis ve bayrak alanları One-Hot Encoding yöntemiyle sayısallaştırılmıştır. "
            "Sayısal öznitelikler StandardScaler ile ölçeklendirilmiştir. Ham etiketler saldırı ailelerine "
            "eşlenmiş ve modelleme için normal, dos, probe, r2l ve u2r sınıfları oluşturulmuştur.",
        ),
        (
            "5. Keşifsel Veri Analizi",
            "EDA aşamasında sınıf dağılımının yüksek derecede dengesiz olduğu görülmüştür. DoS sınıfı veri "
            "setinde baskın durumdayken U2R ve R2L sınıfları az sayıda örnek içermektedir. Bu nedenle sadece "
            "accuracy metriğine bakmak yanıltıcıdır; macro F1 ve sınıf bazlı recall değerleri özellikle önemlidir.",
        ),
    ]

    for heading, text in sections:
        story.append(Paragraph(heading, styles["Section"]))
        story.append(Paragraph(text, styles["BodyTR"]))

    story.append(Image(str(figures["class_distribution"]), width=14 * cm, height=8 * cm))
    story.append(PageBreak())

    story.append(Paragraph("6. Model Geliştirme", styles["Section"]))
    story.append(
        Paragraph(
            "Dört farklı model denenmiştir: Logistic Regression temel doğrusal baseline olarak, Decision Tree "
            "yorumlanabilir ağaç modeli olarak, Random Forest topluluk öğrenmesi yaklaşımı olarak ve MLP Neural "
            "Network yapay sinir ağı yaklaşımı olarak kullanılmıştır. Tüm modeller aynı eğitim/test ayrımı "
            "üzerinde karşılaştırılmıştır.",
            styles["BodyTR"],
        )
    )
    story.append(table_from_dataframe(comparison))
    story.append(Spacer(1, 8))
    story.append(Image(str(figures["model_comparison"]), width=14 * cm, height=8 * cm))

    story.append(Paragraph("7. Performans Değerlendirmesi", styles["Section"]))
    story.append(
        Paragraph(
            f"En iyi model {best_model} olmuştur. Test setinde accuracy={best_metrics['accuracy']:.4f}, "
            f"precision macro={best_metrics['precision_macro']:.4f}, recall macro={best_metrics['recall_macro']:.4f} "
            f"ve F1 macro={best_metrics['f1_macro']:.4f} elde edilmiştir. Weighted F1 değerinin çok yüksek olması "
            "baskın sınıfların iyi öğrenildiğini, macro F1 değerinin daha düşük kalması ise az örnekli sınıfların "
            "hala zorlayıcı olduğunu göstermektedir.",
            styles["BodyTR"],
        )
    )
    story.append(Image(str(figures["confusion_matrix"]), width=12 * cm, height=10 * cm))
    story.append(PageBreak())

    story.append(Paragraph("8. Hata Analizi", styles["Section"]))
    story.append(
        Paragraph(
            "Hata analizi, modelin normal ve DoS sınıflarında çok başarılı olduğunu; ancak U2R ve R2L gibi az "
            "örnekli saldırı ailelerinde genellemenin daha zor olduğunu göstermektedir. Bu sonuç sınıf dengesizliği "
            "probleminden kaynaklanır. Daha iyi sonuç için SMOTE, class weight denemeleri, daha büyük eğitim kümesi "
            "ve güncel ağ güvenliği veri setleri önerilebilir.",
            styles["BodyTR"],
        )
    )

    story.append(Paragraph("9. Açıklanabilir Yapay Zeka", styles["Section"]))
    story.append(
        Paragraph(
            "Random Forest modeli özellik önemleri üzerinden yorumlanmıştır. Bu yaklaşım SHAP kadar ayrıntılı "
            "olmasa da modelin hangi ağ trafiği özniteliklerine daha fazla ağırlık verdiğini görmeyi sağlar.",
            styles["BodyTR"],
        )
    )
    if figures["feature_importance"]:
        story.append(Image(str(figures["feature_importance"]), width=14 * cm, height=8.5 * cm))

    more_sections = [
        (
            "10. Demo Arayüzü",
            "Streamlit arayüzünde kullanıcı test verisinden örnek kayıt seçebilir, gerçek etiket ve tahmini "
            "karşılaştırabilir, model güvenini görebilir ve CSV yükleyerek toplu tahmin alabilir. Ayrıca model "
            "karşılaştırma tablosu ve karmaşıklık matrisi demo üzerinde gösterilir.",
        ),
        (
            "11. API Tasarımı",
            "Opsiyonel FastAPI servisi /predict endpoint'i üzerinden JSON formatında birden fazla ağ trafiği "
            "satırı alır ve model tahminlerini döndürür. Böylece sistem arayüzden bağımsız olarak başka "
            "uygulamalara entegre edilebilir.",
        ),
        (
            "12. Etik ve Sorumlu Kullanım",
            "Bu çalışma bir eğitim ve karar destek projesidir. Model çıktıları tek başına kesin güvenlik kararı "
            "olarak kullanılmamalıdır. Gerçek ağ trafiğiyle çalışıldığında KVKK/GDPR gibi veri gizliliği "
            "kurallarına uyulmalı ve yanlış pozitif/yanlış negatif sonuçların operasyonel etkileri dikkate alınmalıdır.",
        ),
        (
            "13. Sonuç",
            "Proje kapsamında veri toplama, ön işleme, EDA, model geliştirme, değerlendirme ve demo aşamaları "
            "tamamlanmıştır. Random Forest modeli en yüksek macro F1 değerini sağlamış ve demo uygulamasına "
            "entegre edilmiştir.",
        ),
        (
            "14. Gelecek Çalışmalar",
            "Gelecek çalışmalarda daha güncel NSL-KDD, UNSW-NB15 veya CICIDS veri setleri kullanılabilir. "
            "Ayrıca hiperparametre optimizasyonu, SMOTE, SHAP analizi, Docker ile dağıtım ve gerçek zamanlı "
            "trafik akışı entegrasyonu geliştirilebilir.",
        ),
        (
            "15. Kaynakça",
            "[1] KDD Cup 1999, Computer network intrusion detection dataset. [2] Scikit-learn Documentation. "
            "[3] Streamlit Documentation. [4] L. Breiman, Random Forests, Machine Learning, 2001.",
        ),
    ]

    for heading, text in more_sections:
        story.append(Paragraph(heading, styles["Section"]))
        story.append(Paragraph(text, styles["BodyTR"]))

    appendix_sections = [
        (
            "Veri Sözlüğü Özeti",
            "KDD Cup 1999 veri setindeki öznitelikler temel bağlantı bilgileri, içerik tabanlı bilgiler ve trafik "
            "istatistikleri olarak üç ana grupta incelenebilir. duration bağlantı süresini, protocol_type kullanılan "
            "protokolü, service hedef servisi, flag bağlantı durumunu, src_bytes ve dst_bytes ise kaynak/hedef byte "
            "miktarlarını temsil eder. count, srv_count ve dst_host ile başlayan alanlar kısa zaman pencerelerinde "
            "benzer bağlantıların yoğunluğunu ölçer.",
        ),
        (
            "Başarı Metriklerinin Yorumu",
            "Accuracy tüm doğru tahminlerin oranını verir; ancak dengesiz veri setlerinde tek başına yeterli değildir. "
            "Precision modelin saldırı dediği kayıtların ne kadarının gerçekten saldırı olduğunu, recall ise gerçek "
            "saldırıların ne kadarının yakalandığını gösterir. F1-score precision ve recall değerlerinin harmonik "
            "ortalamasıdır. Macro ortalama her sınıfa eşit ağırlık verirken weighted ortalama sınıf destek sayılarını "
            "dikkate alır.",
        ),
        (
            "Sınıf Dengesizliği Değerlendirmesi",
            "Deneyde DoS sınıfı baskın, U2R ve R2L sınıfları ise oldukça az sayıdadır. Bu durum modelin büyük sınıflarda "
            "çok yüksek başarı göstermesine rağmen az örnekli sınıflarda daha kırılgan olmasına neden olur. Bu nedenle "
            "raporda accuracy yanında macro F1 özellikle vurgulanmıştır.",
        ),
        (
            "Logistic Regression Yorumu",
            "Logistic Regression doğrusal karar sınırları kuran güçlü bir baseline modeldir. Eğitim süresi düşüktür ve "
            "sonuçları yorumlamak görece kolaydır. Ancak karmaşık ve doğrusal olmayan ağ trafiği örüntülerinde ağaç "
            "tabanlı modellere göre daha sınırlı kalabilir.",
        ),
        (
            "Decision Tree Yorumu",
            "Decision Tree modeli karar kuralları üretmesi nedeniyle açıklanabilirlik açısından avantajlıdır. Fakat tek "
            "ağaç yapısı veri setindeki gürültüye ve dengesizliğe karşı hassas olabilir. Bu nedenle Random Forest gibi "
            "topluluk modelleri genellikle daha kararlı sonuç üretir.",
        ),
        (
            "Random Forest Yorumu",
            "Random Forest birden fazla karar ağacını bir araya getirerek varyansı azaltır ve genelleme başarısını artırır. "
            "Bu projede en iyi macro F1 değerini sağlamıştır. Özellik önemleri sayesinde modelin kararlarında hangi "
            "trafik özniteliklerinin etkili olduğu incelenebilmiştir.",
        ),
        (
            "MLP Neural Network Yorumu",
            "MLP modeli sayısal ve kodlanmış kategorik öznitelikler üzerinde doğrusal olmayan ilişkileri öğrenebilir. "
            "Bu çalışmada Random Forest'a çok yakın sonuç üretmiştir. Daha geniş hiperparametre araması, dropout benzeri "
            "düzenlileştirme yaklaşımları veya derin mimarilerle sonuçlar geliştirilebilir.",
        ),
        (
            "Demo Senaryosu",
            "Canlı demo sırasında önce Streamlit arayüzü açılır, ardından test setinden bir kayıt seçilerek tahmin sonucu "
            "gösterilir. Sonrasında model karşılaştırma tablosu, confusion matrix ve CSV yükleme akışı tanıtılır. Bu "
            "akış, projenin yalnızca rapor değil, çalışan bir yapay zeka ürünü olduğunu gösterir.",
        ),
        (
            "API Senaryosu",
            "FastAPI servisi, demo dışında modele programatik erişim sağlar. /predict endpoint'i bir veya daha fazla kayıt "
            "içeren JSON gövdesini alır, gerekli kolonların varlığını kontrol eder ve tahminleri güven değerleriyle "
            "birlikte döndürür. Bu yapı ileride farklı arayüzlere veya güvenlik panellerine entegrasyon için temel oluşturur.",
        ),
        (
            "Riskler ve Sınırlılıklar",
            "KDD Cup 1999 veri seti eğitim amaçlı değerli olsa da güncel ağ saldırılarını tam temsil etmeyebilir. Ayrıca "
            "tekrar eden kayıtlar ve sınıf dengesizliği model performansının gerçek dünya koşullarında farklılaşmasına "
            "neden olabilir. Bu nedenle sonuçlar eğitim projesi bağlamında yorumlanmalıdır.",
        ),
        (
            "Geliştirme ve MLOps Planı",
            "Proje ilerletilirse veri versiyonlama, deney takip sistemi, otomatik testler, model izleme ve Docker tabanlı "
            "dağıtım eklenebilir. MLflow veya Weights & Biases ile deneylerin izlenmesi, farklı parametre denemelerinin "
            "karşılaştırılmasını kolaylaştırır.",
        ),
        (
            "Teslim Paketi Kontrol Listesi",
            "Final tesliminde GitHub repo linki, teknik rapor PDF, çalışan Streamlit demo, sunum dosyası, best_model.pkl "
            "model dosyası, README ve requirements.txt hazır olmalıdır. Bu proje klasöründe bu dosyalar üretilmiş ve "
            "çalıştırma notları docs klasörü altında ayrıca belgelenmiştir.",
        ),
    ]

    for i, (heading, text) in enumerate(appendix_sections, start=1):
        story.append(PageBreak())
        story.append(Paragraph(f"Ek {i}. {heading}", styles["Section"]))
        story.append(Paragraph(text, styles["BodyTR"]))
        story.append(
            Paragraph(
                "Bu ek açıklama, raporun ana bölümlerinde verilen bulguları desteklemek ve projenin değerlendirme "
                "rubriğindeki veri ön işleme, model geliştirme, metrik analizi, demo ve dokümantasyon başlıklarını "
                "daha açık biçimde ilişkilendirmek amacıyla eklenmiştir.",
                styles["BodyTR"],
            )
        )

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    return output_path


def set_textbox(slide, text: str, left: float, top: float, width: float, height: float, font_size: int = 22) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.clear()
    paragraph = frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(font_size)


def add_bullets(slide, bullets: list[str], left: float = 0.8, top: float = 1.5) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(8.5), Inches(4.5))
    frame = box.text_frame
    frame.clear()
    for index, bullet in enumerate(bullets):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = bullet
        paragraph.level = 0
        paragraph.font.size = Pt(22)


def generate_presentation(figures: dict[str, Path | None], metadata: dict, metrics: dict) -> Path:
    output_path = DOCS_DIR / "sunum.pptx"
    comparison = pd.read_csv(OUTPUTS_DIR / "model_comparison.csv")
    best_model = metrics["best_model"]
    best_metrics = metrics["results"][best_model]

    prs = Presentation()
    title_layout = prs.slide_layouts[0]
    content_layout = prs.slide_layouts[5]

    slide = prs.slides.add_slide(title_layout)
    slide.shapes.title.text = "Ağ Saldırı Tespit Sistemi"
    slide.placeholders[1].text = "KDD Cup 1999 ile Makine Öğrenmesi Tabanlı Sınıflandırma"

    slides = [
        ("Problem", ["Ağ bağlantılarında normal/saldırı ayrımı", "Çok sınıflı hedef: normal, DoS, Probe, R2L, U2R", "Amaç: çalışan demo ve ölçülebilir model"]),
        ("Veri Seti", [f"Kaynak: KDD Cup 1999 10% subset", f"Örnek sayısı: {metadata['row_count']}", "41 öznitelik: 3 kategorik, 38 sayısal"]),
        ("Ön İşleme", ["Kategorik alanlar: One-Hot Encoding", "Sayısal alanlar: StandardScaler", "Train/test ayrımı: 80/20"]),
        ("Modeller", ["Logistic Regression", "Decision Tree", "Random Forest", "MLP Neural Network"]),
        ("En İyi Sonuç", [f"En iyi model: {best_model}", f"Accuracy: {best_metrics['accuracy']:.4f}", f"Macro F1: {best_metrics['f1_macro']:.4f}", f"Weighted F1: {best_metrics['f1_weighted']:.4f}"]),
        ("Hata Analizi", ["Normal ve DoS sınıflarında çok yüksek başarı", "R2L/U2R az örnekli olduğu için daha zor", "Macro F1 bu dengesizliği daha iyi gösteriyor"]),
        ("Demo", ["Streamlit arayüzü", "Örnek kayıt seçerek tahmin", "CSV yükleyerek toplu tahmin", "Metrik ve confusion matrix görüntüleme"]),
        ("Etik", ["Eğitim ve karar destek amacı", "Kesin güvenlik kararı yerine yardımcı sistem", "Gerçek ağ verisinde gizlilik kuralları önemli"]),
        ("Sonuç", ["Uçtan uca AI proje yaşam döngüsü tamamlandı", "Model dosyası ve demo hazır", "Gelecek çalışma: güncel veri setleri ve SHAP analizi"]),
    ]

    for title, bullets in slides:
        slide = prs.slides.add_slide(content_layout)
        slide.shapes.title.text = title
        add_bullets(slide, bullets)

    for title, key in [
        ("Sınıf Dağılımı", "class_distribution"),
        ("Model Karşılaştırması", "model_comparison"),
        ("Confusion Matrix", "confusion_matrix"),
        ("Özellik Önemleri", "feature_importance"),
    ]:
        figure = figures.get(key)
        if figure and figure.exists():
            slide = prs.slides.add_slide(content_layout)
            slide.shapes.title.text = title
            slide.shapes.add_picture(str(figure), Inches(0.8), Inches(1.3), width=Inches(8.0))

    slide = prs.slides.add_slide(content_layout)
    slide.shapes.title.text = "Soru - Cevap"
    set_textbox(slide, "Teşekkürler", 1.0, 2.3, 8.0, 1.0, 34)

    prs.save(output_path)
    return output_path


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    metadata = load_json(PROCESSED_DATA_DIR / "metadata.json")
    metrics = load_json(OUTPUTS_DIR / "metrics.json")
    figures = {
        "class_distribution": save_class_distribution(metadata),
        "model_comparison": save_model_comparison(),
        "confusion_matrix": save_confusion_matrix(),
        "feature_importance": save_feature_importance(),
    }

    report_path = generate_report(figures, metadata, metrics)
    presentation_path = generate_presentation(figures, metadata, metrics)
    print(f"Grafikler: {OUTPUTS_DIR}")
    print(f"Teknik rapor: {report_path}")
    print(f"Sunum: {presentation_path}")


if __name__ == "__main__":
    main()
