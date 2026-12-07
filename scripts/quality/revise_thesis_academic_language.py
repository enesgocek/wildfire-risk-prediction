"""Create an academic-language revision without changing retained scientific tables.

Tool-contribution records remain in AI_USE and the revision evidence, outside
the requested main report. No claim of exclusively manual authorship is added.
"""

import argparse
import hashlib
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree as E

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ROOT = Path(__file__).resolve().parents[2]
PRIOR = ROOT / "outputs/reports/dataset/thesis_template_review_v2/20261207T195104Z_66bac77a"
PRIOR_NAME = "Bitirme_Projesi_Ilerleme_Taslagi_2026-12-07.docx"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text(node):
    return "".join(t.text or "" for t in node.iter(W + "t"))


def replace(node, value):
    nodes = list(node.iter(W + "t"))
    nodes[0].text = value
    for n in nodes[1:]:
        n.text = ""


REPLACEMENTS = {
    62: ("Bitirme projesinin akademik danışmanlığını üstlenen {advisor}’a teşekkür ederim."),
    145: "Çalışmanın Yaklaşımı",
    146: (
        "Meteoroloji, arazi örtüsü ve geçmiş bitki örtüsü verileri ortak hücre ve zaman "
        "anahtarında bir araya getirilmiştir. Uydu tespitleri bağımsız yangın olayı olarak "
        "sayılmamış; tespit bulunmayan günlere otomatik negatif etiket atanmamıştır. "
        "Özgün özellik, üyelik ve veri kökeni dosyaları korunarak ayrı bir inceleme "
        "tablosu oluşturulmuştur."
    ),
    152: (
        "Araştırmada uydu gözlemleri, olay tanımı ve geçmiş özellikler ayrı "
        "değerlendirilmiştir. Veri kaynaklarındaki belirsizlikler model sonuçlarının "
        "yorumunda korunmuştur."
    ),
    155: (
        "Apostolakis vd. (2022), Yunanistan için ertesi gün yangın oluşumunu 500 m "
        "hücrelerde ele almış; çevresel özellikler, ağaç toplulukları ve sinir ağları "
        "kullanan bir yöntem sunmuştur. Zamansal ve mekânsal bağımlılık ile dengesiz "
        "değerlendirme dağılımına ilişkin bulguları bu araştırmanın yöntem tasarımı "
        "için dayanak oluşturmaktadır. Anılan çalışmanın etiketleme düzeni, bu "
        "araştırmadaki belirsiz S/U takviminden farklıdır."
    ),
    156: (
        "Kondylatos vd. (2023), Mesogeos veri kümesinde Akdeniz için 2006–2022 "
        "dönemini 1 km ve günlük çözünürlükte bir veri küpünde bir araya getirmiştir. "
        "Çalışmada yangın tehlikesi ve yanmış alan tahmini ayrı görevler olarak "
        "tanımlanmıştır. Mesogeos, çok kaynaklı veri hazırlığı ve hedef tanımı "
        "bakımından yöntemsel bir örnek oluşturmaktadır."
    ),
    157: (
        "Huot vd. (2022), Next Day Wildfire Spread çalışmasında ABD’de mevcut "
        "yangınların bir gün sonraki yayılımını ele almıştır. Yeni yangın oluşumu "
        "ile devam eden yangının yayılması farklı hedefler olduğundan, bu çalışmanın "
        "başarı değerleri yeni yangın tahmini için doğrudan karşılaştırma olarak "
        "kullanılmamıştır."
    ),
    158: (
        "Kiryo vd. (2017), pozitif ve etiketsiz verilerle öğrenmede negatif olmayan "
        "risk kestiricisini önermiştir. Yöntem, etiketsiz örnekleri doğrudan negatif "
        "kabul etmeden öğrenmeyi ele almaktadır. Bu araştırmada kullanılan S adayları "
        "ise kaynakla seçilmiştir ve hatalı pozitif içerebilir. Uygulanan rank:pairwise "
        "deneyi, söz konusu PU kestiricisinin uygulaması değildir. İncelenen "
        "çalışmaların karşılaştırması Tablo 2.1’de sunulmuştur."
    ),
    162: (
        "Bu araştırmada dört il için veri kökeni korunmuş deneysel veri hazırlığı, "
        "hücre örtüsü ile adayın yerel örtüsünün ayrı değerlendirilmesi ve günlük "
        "sıralamanın dokuz ayarda incelenmesi birlikte ele alınmıştır. Kaynak "
        "örtüşmesi ve yakın gün karşılaştırmaları, sonuçların veri seçimi ve "
        "gruplama ayarlarına duyarlılığını incelemek amacıyla kullanılmıştır."
    ),
    177: (
        "S/U üyelik önerileri doğrulanmış yangın etiketleri olarak değerlendirilmemiştir. "
        "Gerçek hedef ve kabul edilmiş L üyeliği alanları boştur. Günlük gözlem durumu "
        "unknown olarak tutulmuş ve negatif etiketlemeye izin verilmemiştir "
        "(negative_label_permitted=false). Kaynakla seçilmiş bu örneklemden çalışma "
        "alanının genel yangın sıklığı kestirilmemiştir."
    ),
    178: (
        "Özellikler, kaynak ve kalite kayıtları ile dokuz üyelik önerisi ortak anahtarda "
        "eşleştirilerek CSV ve Parquet biçimlerinde saklanmıştır. Toplam 106 sütunun "
        "27’si özellik alanıdır. Özgün dosyalar, üyelik önerileri ve veri kökeni "
        "kayıtları ayrıca korunmuştur (Proje yerel kayıtları, 2026a)."
    ),
    203: "Tekrarlanabilirlik",
    204: (
        "Veri parçaları, türetilmiş tablolar ve model dosyalarının kimlikleri SHA-256 "
        "özetleriyle izlenmiştir. Anahtarlar, şema, eksik değerler ve sayısal alanlar "
        "ayrı okuyucularla geri okunarak karşılaştırılmıştır. Dosya bütünlüğünün "
        "doğrulanması, gözlem yeterliliğinden ve yangın etiketlerinin geçerliliğinden "
        "ayrı değerlendirilmiştir."
    ),
    212: (
        "Şekil 4.1. Deneysel kohortun yıl bazında toplam ve ana teknik destekli "
        "satırları. Kaynak: 7 Aralık 2026 veri ve model devri kayıtları."
    ),
    252: (
        "Taşınabilir çalışma paketi 518 dosya ve 42.116.126 baytlık ZIP arşivi "
        "içermektedir. Önceki 499 dosya değiştirilmeden korunmuş; birleşik veri "
        "tablosu ve inceleme ekranı pakete eklenmiştir. Dosya dizini, CRC ve hash "
        "denetimleri ile farklı klasöre çıkarma kontrolleri gerçekleştirilmiştir "
        "(Proje yerel kayıtları, 2026a; 2026d)."
    ),
    255: (
        "Yerel Landsat uyumluluk kontrolü önce tek hücrede yürütülmüştür. "
        "7 Aralık dört il örnekleminde Antalya ve İzmir’in dört özet kontrolü "
        "tamamlanmıştır. Mersin’de raster veri yerine HTML yanıtı alınması "
        "üzerine işlem durdurulmuş, Muğla bu koşuda işlenmemiştir. Bu nedenle "
        "dört il için uyumluluk kontrolü ve 2024 bitki örtüsü üretimi tamamlanmamıştır. "
        "Bu durum, mevcut 2018–2022 deneysel tablosunun değerlerini değiştirmemiştir."
    ),
    260: (
        "Dört il için veri kökeni izlenebilen deneysel bir veri paketi oluşturulmuş "
        "ve günlük sıralama modelleri çalıştırılmıştır. Çalışma tablosu 44.082 "
        "hücre–günü, 27 özellik ve toplam 106 sütun içermektedir. Veri tablosu, "
        "sabit modeller ve yerel inceleme arayüzü araştırmanın mevcut teknik çıktılarıdır."
    ),
    261: (
        "Yardımcı ölçüler, dört il genelinde belirli bir sıralama ayrımına işaret "
        "etmektedir. Bununla birlikte ayrı kaynak ve yakın gün karşılaştırmaları, "
        "bu ayrımın genellenebilirliğine ilişkin sınırlamalar göstermiştir. Bulgular "
        "bu nedenle gerçek yangın olasılığı veya doğrulanmış yangın AP başarımı "
        "olarak değil, kaynak koşullu günlük sıralama davranışı olarak yorumlanmıştır."
    ),
    262: "Gelecek Çalışmalar",
    263: (
        "İlerleyen çalışmalarda S/U seçim sürecinin ve olay başlangıç belirsizliklerinin "
        "gerçek yeni yangın hedefiyle ilişkisi incelenmelidir. Bu ilişkinin yeterli "
        "kanıtla desteklenememesi durumunda sonuçlar koşullu sıralama kapsamında "
        "yorumlanmaya devam etmelidir. Ayrı yıl değerlendirmesi için eksik 2024 "
        "bitki örtüsü girdilerinin tamamlanması ve mevcut modelle uyumluluğunun "
        "sınanması gerekmektedir."
    ),
    264: (
        "Birleşik eğitim veri setinin oluşturulması öncesinde meteoroloji, arazi ve "
        "örtü, bitki örtüsü, gözlem ve hedef bileşenlerinin anahtar, şema, zaman "
        "aralığı ve eksiklik bakımından birlikte doğrulanması gerekmektedir. "
        "Gözlem yeterliliği ile hedef etiketlerinin uygunluğu, dosya bütünlüğünden "
        "ayrı değerlendirilmelidir."
    ),
}
REMOVE = {63, 143, 150, 153, 205}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    if not args.prepare:
        parser.error("Use --prepare")
    with ZipFile(PRIOR / PRIOR_NAME) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    root = E.fromstring(parts["word/document.xml"])
    body = root.find(W + "body")
    original = list(body)
    if len(original) < 264 or text(original[205]).startswith("Yapay zekâ destekli") is False:
        raise ValueError("The reviewed source document differs")
    original_table_text = [text(t) for t in root.iter(W + "tbl")]
    profile = json.loads((PRIOR / "cover_profile.json").read_text(encoding="utf8"))
    name = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8]
    folder = ROOT / "outputs/reports/dataset/thesis_academic_language_v1" / name
    folder.mkdir(parents=True)
    for item in (
        "reference.docx",
        "template_inventory.json",
        "artifact.md",
        "authoring_manifest.json",
    ):
        shutil.copyfile(PRIOR / item, folder / item)
    changes = []
    for index, value in REPLACEMENTS.items():
        value = value.replace("{advisor}", profile["advisor_tr"])
        before = text(original[index])
        if index == 212:
            nodes = list(original[index].iter(W + "t"))
            nodes[0].text = "Şekil 4.1. "
            nodes[1].text = value.removeprefix("Şekil 4.1. ")
            for node in nodes[2:]:
                node.text = ""
        else:
            replace(original[index], value)
        changes.append({"paragraph_index": index, "before": before, "after": value})
    for index in sorted(REMOVE, reverse=True):
        body.remove(original[index])
        changes.append({"paragraph_index": index, "before": text(original[index]), "after": None})
    # Update the abstract prose without altering the required two-language structure.
    for node in body:
        content = text(node)
        if "Bu ilerleme sürümünde," in content:
            replace(node, content.replace("Bu ilerleme sürümünde,", "Bu çalışmada,"))
        elif "This progress draft presents" in content:
            replace(node, content.replace("This progress draft presents", "This study presents"))
    if [text(t) for t in root.iter(W + "tbl")] != original_table_text:
        raise ValueError("Scientific table content changed")
    text_all = text(root)
    prohibited = [
        "Yapay zekâ destekli araçlar",
        "genel devam talimatı",
        "araştırmacı onayı",
        "kişisel manuel çalışma",
        "ChatGPT",
        "asistan olarak",
    ]
    if any(p.casefold() in text_all.casefold() for p in prohibited):
        raise ValueError("Assistant/process wording remains")
    parts["word/document.xml"] = E.tostring(
        root, encoding="UTF-8", xml_declaration=True, standalone=True
    )
    settings = E.fromstring(parts["word/settings.xml"])
    settings.find(W + "updateFields").set(W + "val", "true")
    parts["word/settings.xml"] = E.tostring(
        settings, encoding="UTF-8", xml_declaration=True, standalone=True
    )
    with ZipFile(folder / "authored.docx", "w", ZIP_DEFLATED) as z:
        for item, data in parts.items():
            z.writestr(item, data)
    audit = {
        "source_docx_sha256": sha(PRIOR / PRIOR_NAME),
        "date": "2026-12-08",
        "changes": changes,
        "scientific_tables_unchanged": True,
        "turkish_ozet_and_english_abstract_retained": True,
        "tool_use_record_retained_outside_report": "docs/research/AI_USE.md",
        "no_exclusive_manual_authorship_claim_added": True,
        "new_fit_prediction_or_final_merge": False,
    }
    (folder / "language_revision.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print(folder.relative_to(ROOT))


if __name__ == "__main__":
    main()
