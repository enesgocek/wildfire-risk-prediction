# ruff: noqa: E501
"""Fill the retained school template from frozen, attributed research evidence.

Personal cover metadata is supplied in a local output-only profile. This command
does not fit a model, access new scientific years, or accept/merge fire labels.
Run with the bundled document Python (lxml and python-docx are required).
"""

import argparse
import hashlib
import json
import re
from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from docx import Document
from docx.shared import Inches
from lxml import etree as E

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P = "{http://schemas.openxmlformats.org/package/2006/relationships}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
REF_HASH = "2c55aa78a710c4f7f28b9f479858b58cbefff767ab52cf9bf79951ea05bf91c9"
BASE = Path("outputs/reports/dataset")
OLD = BASE / "thesis_research_report_v1/20261124T192159Z_4f479211"
ASSEMBLY = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99"
RELEASE = BASE / "working_research_release_v1/20261207T173736Z_3223ddc8"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def plain(element):
    return "".join(t.text or "" for t in element.iter(W + "t"))


def remove_annotations(element):
    # Instructional shapes are not research figures. Retain the cover logo blip.
    for node in list(element.iter()):
        if node.tag == W + "pict" or (
            node.tag == W + "drawing" and not list(node.iter(A + "blip"))
        ):
            node.getparent().remove(node)
    for node in list(element.iter()):
        if node.tag in (W + "bookmarkStart", W + "bookmarkEnd"):
            node.getparent().remove(node)
    return element


def replace_text(element, text):
    """Replace a slot while retaining its original formatted runs and properties."""
    nodes = list(element.iter(W + "t"))
    if nodes:
        nodes[0].text = text
        nodes[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        for node in nodes[1:]:
            node.text = ""
    else:
        r = E.SubElement(element, W + "r")
        E.SubElement(r, W + "t").text = text
    return element


def prop(parent, tag, **attributes):
    node = parent.find(W + tag)
    if node is None:
        node = E.SubElement(parent, W + tag)
    for key, value in attributes.items():
        node.set(W + key, str(value))
    return node


def new_paragraph(proto, text, *, page_break=False, size=None):
    p = E.Element(W + "p")
    pp = proto.find(W + "pPr")
    if pp is not None:
        pp = deepcopy(pp)
        for section in pp.findall(W + "sectPr"):
            pp.remove(section)
        p.append(pp)
    else:
        pp = E.SubElement(p, W + "pPr")
    # Borrow the first ordinary text run, never the instruction textbox run.
    runs = [r for r in proto.findall(W + "r") if r.find(W + "t") is not None]
    r = E.SubElement(p, W + "r")
    rp = runs[0].find(W + "rPr") if runs else None
    if rp is not None:
        rp = deepcopy(rp)
        r.append(rp)
    else:
        rp = E.SubElement(r, W + "rPr")
    if page_break:
        prop(pp, "pageBreakBefore")
    if size:
        prop(rp, "sz", val=size)
    E.SubElement(r, W + "t").text = text
    return p


def section_end(proto):
    p = deepcopy(proto)
    for child in list(p):
        if child.tag != W + "pPr":
            p.remove(child)
    return p


def field_paragraph(proto, instruction):
    p = new_paragraph(proto, "")
    for r in p.findall(W + "r"):
        p.remove(r)
    for tag, value in (("fldChar", "begin"), ("instrText", instruction), ("fldChar", "separate")):
        r = E.SubElement(p, W + "r")
        x = E.SubElement(r, W + tag)
        if tag == "fldChar":
            x.set(W + "fldCharType", value)
        else:
            x.text = value
            x.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r = E.SubElement(p, W + "r")
    E.SubElement(r, W + "t").text = "Dizin hazırlanıyor."
    E.SubElement(E.SubElement(p, W + "r"), W + "fldChar").set(W + "fldCharType", "end")
    return p


def caption(proto, label, text, *, keep_next=True):
    p = new_paragraph(proto, "")
    for r in p.findall(W + "r"):
        p.remove(r)
    pp = p.find(W + "pPr")
    prop(pp, "keepNext", val=int(keep_next))
    prop(pp, "ind", firstLine=0)
    for part, bold in ((label + " ", True), (text, False)):
        r = E.SubElement(p, W + "r")
        rp = E.SubElement(r, W + "rPr")
        prop(rp, "b", val=int(bold))
        t = E.SubElement(r, W + "t")
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = part
    return p


def data_table(proto, headers, rows, widths):
    table = deepcopy(proto)
    for child in list(table):
        if child.tag not in (W + "tblPr", W + "tblGrid"):
            table.remove(child)
    pr = table.find(W + "tblPr")
    prop(pr, "tblW", w=8787, type="dxa")
    prop(pr, "tblLayout", type="fixed")
    grid = table.find(W + "tblGrid")
    grid.clear()
    twips = [round(x * 8787) for x in widths]
    twips[-1] = 8787 - sum(twips[:-1])
    for width in twips:
        E.SubElement(grid, W + "gridCol").set(W + "w", str(width))
    prototype_rows = proto.findall(W + "tr")
    for row_index, values in enumerate([headers] + rows):
        source_row = prototype_rows[0 if row_index == 0 else 1]
        row = E.Element(W + "tr")
        trpr = E.SubElement(row, W + "trPr")
        prop(trpr, "cantSplit")
        if row_index == 0:
            prop(trpr, "tblHeader")
        cells = source_row.findall(W + "tc")
        for column, value in enumerate(values):
            tc = E.Element(W + "tc")
            source_cell = cells[min(column, len(cells) - 1)]
            tcpr = source_cell.find(W + "tcPr")
            if tcpr is not None:
                tcpr = deepcopy(tcpr)
                for x in list(tcpr):
                    if x.tag in (W + "gridSpan", W + "vMerge", W + "tcW"):
                        tcpr.remove(x)
            else:
                tcpr = E.Element(W + "tcPr")
            prop(tcpr, "tcW", w=twips[column], type="dxa")
            prop(tcpr, "vAlign", val="top")
            tc.append(tcpr)
            p = new_paragraph(source_cell.find(W + "p"), str(value))
            pp = p.find(W + "pPr")
            prop(pp, "ind", left=0, right=0, firstLine=0)
            prop(pp, "jc", val="left")
            prop(pp, "spacing", before=0, after=60, line=240, lineRule="auto")
            if row_index == 0 or (len(rows) <= 8 and row_index < len(rows)):
                prop(pp, "keepNext")
            else:
                for x in pp.findall(W + "keepNext"):
                    pp.remove(x)
            for rp in p.iter(W + "rPr"):
                prop(rp, "b", val=int(row_index == 0))
                prop(rp, "vertAlign", val="baseline")
            tc.append(p)
            row.append(tc)
        table.append(row)
    return table


def prepare_content():
    old = load("docs/research/thesis_report_content_2026-11-24.json")
    tables = load(OLD / "report_tables.json")
    citation_map = {
        "[1]": "(Apostolakis vd., 2022)",
        "[2]": "(Kondylatos vd., 2023)",
        "[3]": "(Huot vd., 2022)",
        "[4]": "(Kiryo vd., 2017)",
        "[K1]": "(Proje yerel kayıtları, 2026a)",
        "[K2]": "(Proje yerel kayıtları, 2026b)",
        "[K3]": "(Proje yerel kayıtları, 2026c)",
        "[K4]": "(Proje yerel kayıtları, 2026d)",
    }
    for page in old["pages"]:
        for block in page["blocks"]:
            if "text" in block:
                for key, value in citation_map.items():
                    block["text"] = block["text"].replace(key, value)
                block["text"] = block["text"].replace("ve arkadaşları", "vd.")
                block["text"] = block["text"].replace("vd.nın", "vd.'nin")
                for name, year in (
                    ("Apostolakis", 2022),
                    ("Kondylatos", 2023),
                    ("Huot", 2022),
                    ("Kiryo", 2017),
                ):
                    block["text"] = block["text"].replace(
                        f"{name} vd. ({name} vd., {year})", f"{name} vd. ({year})"
                    )
                block["text"] = block["text"].replace(
                    "Özellikler, kaynak üyeliği önerileri ve köken bilgileri ayrı dosyalarda tutulur.",
                    "Özgün özellik, üyelik ve köken dosyaları korunmuş; 7 Aralık'ta inceleme kopyası ortak anahtarda birleştirilmiştir.",
                )
    return old, tables


def build(folder, profile_path, figure_path):
    reference = folder / "reference.docx"
    if sha(reference.read_bytes()) != REF_HASH or not (folder / "artifact.md").is_file():
        raise ValueError("Template distillation contract is absent or reference differs")
    profile = load(profile_path)
    with ZipFile(reference) as z:
        parts = {name: z.read(name) for name in z.namelist()}
    root = E.fromstring(parts["word/document.xml"])
    body = root.find(W + "body")
    original = list(body)
    old, tables = prepare_content()
    title = profile["title"]
    upper = title.translate(str.maketrans({"i": "İ", "ı": "I"})).upper()
    author = profile["author"]
    advisor = "Danışman: [Unvan, ad ve soyad eklenecek]"
    for child in list(body):
        body.remove(child)
    edits = {
        6: profile["department_upper"],
        33: profile["department_upper"],
        15: upper,
        44: upper,
        19: author,
        48: author,
        53: advisor,
        28: "BURDUR, ARALIK 2026",
        60: "BURDUR, ARALIK 2026",
    }
    for index in range(61):
        p = remove_annotations(deepcopy(original[index]))
        if index in edits:
            replace_text(p, edits[index])
        if index in (7, 34):
            # A dated progress draft must not appear to be an approved final thesis.
            replace_text(p, "BİTİRME PROJESİ — İLERLEME TASLAĞI")
        body.append(p)
    body.append(new_paragraph(remove_annotations(deepcopy(original[62])), "TEŞEKKÜR"))
    body.append(
        new_paragraph(
            original[233],
            "Bu belge, 7 Aralık 2026 itibarıyla tamamlanan veri hazırlığı ve deneysel modelleme çalışmalarının danışman incelemesine sunulması için hazırlanmış ilerleme taslağıdır. Nihai bitirme projesi, jüri kabulü veya tamamlanmış yangın riski ürünü olarak sunulmamaktadır.",
        )
    )
    body.append(
        new_paragraph(
            original[233],
            "Teşekkür bölümü, araştırmacı tarafından gerçek katkılar ve danışman bilgisi doğrulandıktan sonra son teslimde tamamlanacaktır. Bu taslakta herhangi bir kurum desteği veya danışman onayı ileri sürülmemektedir.",
        )
    )
    body.append(section_end(original[73]))
    # Keep the source native contents control and replace only its editable field cache.
    body.append(new_paragraph(remove_annotations(deepcopy(original[74])), "İÇİNDEKİLER"))
    control = deepcopy(original[75])
    content = control.find(W + "sdtContent")
    for child in list(content):
        content.remove(child)
    content.append(field_paragraph(original[81], ' TOC \\o "1-3" \\h \\z \\u '))
    body.append(control)
    body.append(section_end(original[78]))
    for heading_index, field_index, end_index, heading, instruction in (
        (79, 81, 102, "ŞEKİL DİZİNİ", ' TOC \\h \\z \\t "Şekiller;1" '),
        (103, 105, 132, "ÇİZELGE DİZİNİ", ' TOC \\h \\z \\t "Tablolar;1" '),
    ):
        body.append(new_paragraph(remove_annotations(deepcopy(original[heading_index])), heading))
        body.append(field_paragraph(original[field_index], instruction))
        body.append(section_end(original[end_index]))
    body.append(
        new_paragraph(remove_annotations(deepcopy(original[133])), "SİMGELER VE KISALTMALAR DİZİNİ")
    )
    abbreviations = [
        ("AP", "Ortalama kesinlik; ana gerçek-hedef ölçütü, burada doğrulanmadı"),
        ("CSV", "Virgülle ayrılmış metin dosyası"),
        ("ERA5-Land", "Geriye dönük kara yüzeyi yeniden analiz veri seti"),
        ("FIRMS", "NASA yangın bilgisi ve kaynak yönetim sistemi"),
        ("FWI", "Yangın hava indeksi"),
        ("NDMI", "Normalize fark nem indeksi"),
        ("NDVI", "Normalize fark bitki örtüsü indeksi"),
        ("PU", "Pozitif ve etiketsiz verilerle öğrenme"),
        ("QA", "Kalite değerlendirmesi"),
        ("S", "Kaynak/uydu bağlamlı üyelik önerisi; gerçek Y=1 değil"),
        ("U", "Atanmamış/belirsiz kayıt; gerçek Y=0 değil"),
        ("UTC", "Eşgüdümlü evrensel zaman"),
        ("XGBoost", "Gradyan artırmalı ağaç kütüphanesi"),
    ]
    for short, meaning in abbreviations:
        p = new_paragraph(original[134], short + ": " + meaning)
        prop(p.find(W + "pPr"), "spacing", line=240, lineRule="auto", after=100)
        body.append(p)
    body.append(section_end(original[149]))
    abstracts = {
        "tr": "Bu bitirme araştırmasının amacı, Antalya, Muğla, İzmir ve Mersin'de uydu ve meteoroloji verilerinden yararlanarak 5 km hücreler için sonraki 24 saatlik yeni orman/çalılık yangını riskini incelemektir. Bu ilerleme sürümünde, 2018–2022 döneminden kaynak koşullu seçilmiş 44.082 hücre–gün ve 27 özellik içeren deneysel veri paketi hazırlanmıştır. Meteoroloji, arazi/örtü ve geçmiş bitki örtüsü alanları; köken, kalite ve dokuz üyelik senaryosuyla 106 sütunlu inceleme tablosunda birleştirilmiştir. Uydu tespitleri bağımsız yangın sayılmamış, atanmamış kayıtlara otomatik negatif etiket verilmemiştir. On beş dinamik girdi kullanan dokuz sabit XGBoost sıralama modeli, 2018–2021 öğrenme verisi ve daha önce incelenmiş 2022 takvimleri üzerinde değerlendirilmiştir. Dört il takvimindeki genel yardımcı çift kredisi 0,567280–0,601843; ayrı Mersin takviminde 0,528110–0,566892 aralığındadır. Bu değerler dokuz ayar arasındaki aralıkları gösterir; yangın olasılığı, güven aralığı veya gerçek yangın AP başarımı değildir. Yerel inceleme prototipi ve taşınabilir çalışma paketi hazırlanmıştır. Kaynak seçimi, gerçek yeni yangına aktarım ve ayrı yıl girdileri açık araştırma konularıdır. Sonuçlar, teknik olarak izlenebilir bir araştırma altyapısının kurulduğunu göstermekte; operasyonel risk doğrulamasının tamamlandığı anlamına gelmemektedir.",
        "en": "This undergraduate study investigates the use of satellite and meteorological data to assess next-24-hour new forest and shrubland fire risk in 5 km cells across Antalya, Muğla, İzmir and Mersin. This progress draft presents an experimental, source-conditioned cohort of 44,082 cell-days and 27 features from 2018–2022. Weather, terrain, land-cover and past vegetation features were assembled into a 106-column inspection table with provenance, quality information and nine membership scenarios. Satellite detections were not equated with independent fires, and unassigned records were not automatically labelled negative. Nine fixed XGBoost ranking models with 15 dynamic inputs were fitted on 2018–2021 data and examined using previously explored 2022 calendars. Overall auxiliary pair credit ranged from 0.567280 to 0.601843 in the four-province calendar and from 0.528110 to 0.566892 in a separate Mersin calendar. These are ranges across nine settings, not confidence intervals, fire probabilities or validated fire-target average precision. A local inspection prototype and portable research package were prepared. Source selection, transfer to actual new-fire occurrence and separate-year inputs remain unresolved. The completed work provides a traceable research infrastructure; it does not establish an operationally validated fire-risk system.",
    }
    for language, start, end, title_i, author_i, department_i, advisor_i, date_i, text_i, key_i in (
        ("tr", 150, 191, 154, 156, 160, 162, 164, 167, 170),
        ("en", 192, 231, 196, 198, 202, 204, 206, 209, 212),
    ):
        mapping = {
            start: "ÖZET" if language == "tr" else "ABSTRACT",
            title_i: title
            if language == "tr"
            else "AI-Based 24-Hour Forest Fire Risk Prediction Using Satellite and Meteorological Data",
            author_i: author,
            department_i: "Bilişim Sistemleri Mühendisliği Bölümü"
            if language == "tr"
            else "Department of Information Systems Engineering",
            advisor_i: advisor if language == "tr" else "Supervisor: [Title and name to be added]",
            date_i: "Aralık 2026 — İlerleme taslağı"
            if language == "tr"
            else "December 2026 — Progress draft",
            text_i: abstracts[language],
            key_i: "Anahtar Kelimeler: Orman yangını, uzaktan algılama, meteoroloji, zayıf gözetim, günlük sıralama."
            if language == "tr"
            else "Keywords: Forest fire, remote sensing, meteorology, weak supervision, daily ranking.",
        }
        # Preserve the source metadata rhythm, remove dotted sample fillers and bottom padding.
        for index in range(start, key_i + 1):
            if index == text_i + 1:
                continue
            p = remove_annotations(deepcopy(original[index]))
            if index in mapping:
                replace_text(p, mapping[index])
            body.append(p)
        body.append(section_end(original[end]))
    tables["dataset"]["rows"].insert(3, ["Birleşik inceleme tablosunun toplam sütunu", "106"])
    for row in tables["literature"]["rows"]:
        for key, value in {
            "[1] Apostolakis": "Apostolakis vd. (2022)",
            "[2] Mesogeos": "Kondylatos vd. (2023)",
            "[3] Huot": "Huot vd. (2022)",
            "[4] Kiryo": "Kiryo vd. (2017)",
        }.items():
            row[0] = row[0].replace(key, value)
    tables["delivery"]["rows"][0][1] = (
        "44.082 anahtar; 106 sütunlu CSV/Parquet; özgün girdiler korunuyor"
    )
    tables["delivery"]["rows"][-1][1] = "518 dosya; 42.116.126 bayt ZIP; tek başlangıç sayfası"
    tables["support"] = {
        "headers": ["Yıl", "Toplam satır", "Sonlu 15 alan", "Ana teknik destek"],
        "widths": [0.12, 0.22, 0.28, 0.38],
        "rows": [
            ["2018", "6.620", "6.324", "5.167"],
            ["2019", "7.964", "7.416", "6.194"],
            ["2020", "9.806", "9.039", "7.373"],
            ["2021", "13.119", "12.597", "10.790"],
            ["2022", "6.573", "5.982", "4.841"],
            ["Toplam", "44.082", "41.358", "34.365"],
        ],
    }
    tables["missing"] = {
        "headers": ["Eksiklik kesiti", "Satır", "Yorum"],
        "widths": [0.46, 0.17, 0.37],
        "rows": [
            ["En az bir meteoroloji eksiği", "1.374", "Sıfıra dönüştürülmedi"],
            ["En az bir bitki örtüsü eksiği", "1.380", "Gözlem desteği korunuyor"],
            ["İki ailede de eksik", "30", "Kesitler örtüşüyor"],
            ["Arazi/örtü eksiği", "0", "Bu kohortta"],
            ["En az bir özellik eksiği", "2.724", "1.374 + 1.380 − 30"],
        ],
    }
    content = []

    def h(text, level=2):
        content.append({"type": "heading", "text": text, "level": level})

    def p(text):
        content.append({"type": "p", "text": text})

    def old_page(index, heading=True):
        page = old["pages"][index]
        if heading:
            h(re.sub(r"^\d+\s+", "", page["heading"]))
        for b in page["blocks"]:
            if b["type"] == "h":
                h(b["text"], 3 if heading else 2)
            else:
                content.append(deepcopy(b))

    h("GİRİŞ", 1)
    p(
        "Bu ilerleme taslağı, 7 Aralık 2026'ya kadar tamamlanan çalışma ürünlerini ve henüz kapanmamış bilimsel koşulları birlikte sunar. Projenin okulda kayıtlı başlığı 24 saatlik orman yangını risk tahminidir. Mevcut uygulamanın doğrulanmış çıktısı ise kaynak koşullu deneysel veri hazırlığı, günlük sıralama deneyleri ve yerel inceleme prototipidir."
    )
    old_page(0, False)
    h("Araştırmanın Kapsamı ve Katkısı")
    p(
        "Amaç yalnız uydu görüntüsünde yangın bulmak değildir. Hava, geçmiş bitki örtüsü ve arazi bağlamını kullanarak gelecekteki yeni yangın koşullarını incelemek hedeflenir. Uydu gözlemi, olayın hedef tanımı ve modelin kullanabildiği geçmiş özellikler bu nedenle ayrı bileşenlerdir. Mevcut veriden güçlü bir iddia üretmek yerine, hangi iddianın hangi kanıtla desteklenebildiği kayıt altında tutulmuştur."
    )
    p(
        "Bu uygulamanın katkısı yeni bir genel öğrenme algoritması değildir. Dört il için kaynak izi korunmuş veri düzeni, hücrenin örtüsü ile tespit alanının örtüsünü ayrı inceleme ve dokuz gruplama ayarında günlük ayrımı sınama birlikte uygulanmıştır. Dünyada ilk çalışma veya literatüre göre kanıtlanmış üstünlük iddiası yoktur."
    )
    h("GENEL BİLGİLER", 1)
    old_page(1, False)
    h("Yeni Yangın, Tespit ve Yayılım Ayrımı")
    p(
        "Bir uydu tespiti, belirli bir tarama anındaki termal anomali kaydıdır. Aynı olay farklı geçişlerde ve komşu piksellerde tekrar görülebilir. İlk kayıtlı uydu zamanı gerçek tutuşma zamanı olarak kabul edilmemiştir. Bir gün tespit bulunmaması da bulut, eksik tarama veya algılama koşulları nedeniyle gerçek yokluğu tek başına kanıtlamaz. Bu ayrım gözlem kaydını doğrudan Y=0/1 hedefe çevirmeyi engeller."
    )
    h("Pozitif–Belirsiz Öğrenme Yönünün Sınırı")
    p(
        "PU yöntemleri, bütün etiketlenmemiş örnekleri negatif saymadan öğrenme olanağı sunar (Kiryo vd., 2017). Bununla birlikte burada kaynakla seçilmiş S önerileri hatalı pozitif içerebilir; konum, saat ve seçim süreci de belirsizdir. Bu nedenle yalnız PU adını kullanmak gerçek yangın hedefinin tanımlandığını veya modelin kalibre olduğunu göstermez. Mevcut XGBoost deneyi, bu koşullardaki sıralama davranışını inceleyen sınırlı bir yardımcı deneydir."
    )
    h("MATERYAL VE YÖNTEM", 1)
    old_page(2)
    p(
        "7 Aralık tarihli inceleme kopyasında aynı anahtarların kaynak/QA alanları ve dokuz üyelik önerisi, özgün dosyalar değiştirilmeden CSV ve Parquet biçimlerinde bir araya getirilmiştir. Toplam 106 sütunun yalnız 27'si özellik alanıdır. Gerçek hedef ve kabul edilmiş L alanları boş; günlük gözlem durumu unknown, negatif etiket izni false olarak korunur (Proje yerel kayıtları, 2026a)."
    )
    h("Zaman Sözleşmesi ve Gerçek Zamanlı Kullanım Sınırı")
    p(
        "Özellik pencereleri tahmin zamanından önceki kayıtları esas alır. Buna karşılık ERA5-Land bir geriye dönük yeniden analiz ürünüdür: meteorolojik geçerlilik zamanının T'den önce olması, dosyanın geçmişte o anda gerçekten yayımlanmış ve erişilebilir olduğunu kanıtlamaz. Özellik sözlüğündeki historical_available_at_verified alanı doğrulanmış sayılmaz. Bu çalışma bir canlı erken uyarı veya geçmişte yapılmış gerçek zamanlı tahmin deneyi olarak sunulmaz."
    )
    p(
        "Genel proje planında 2018–2023 geliştirme, 2024 doğrulama ve 2025 kapalı final test rolleri tanımlıdır. 2023'ü kalibrasyon yönünde ayırma hazırlığı bulunmakla birlikte burada kalibrasyon yapılmamıştır. Raporlanan sınırlı deneyde 2018–2021 öğrenme ve daha önce keşfedilmiş 2022 karşılaştırması kullanılmıştır. 2024'te kaynak ve meteoroloji uygulanabilirliği incelenmiş, aynı modelin ayrı yıl değerlendirmesi tamamlanmamıştır. 2025 final bilimsel verisi bu çalışma kapsamında açılmamıştır."
    )
    old_page(3)
    old_page(4)
    h("Tekrarlanabilirlik ve Katkı Beyanı")
    p(
        "Veri parçaları, türetilmiş tablolar, model dosyaları ve raporların kimlikleri SHA-256 özetleriyle izlenir. Geri okuma denetimleri kaynak anahtarlarını, şemayı, eksiklikleri ve sayısal alanları ayrı okuyucuyla karşılaştırır. Otomatik doğrulama insanın görsel örtü yorumu veya bağımsız yangın doğrulaması olarak adlandırılmaz. İnceleme amaçlı teknik bağlama, nihai etiketli eğitim veri setinin kabulü değildir."
    )
    p(
        "Yapay zekâ destekli araçlar kodlama, veri/çıktı denetimi, literatür araştırmasına yardımcı olma ve metin taslağı düzenleme için kullanılmıştır. Araştırmacı yöntem yönlerini belirlemiş ve seçili örtü görüntülerini yorumlamıştır. Katkı kapsamı proje kayıtlarında izlenmektedir. Son akademik katkı beyanı ve bütün bilimsel iddiaların sorumluluğu araştırmacı tarafından kontrol edilmelidir; otomatik hesaplar kişisel manuel çalışma olarak sunulmamıştır."
    )
    h("ARAŞTIRMA BULGULARI VE TARTIŞMA", 1)
    h("Birleşik İnceleme Tablosu ve Kalite Desteği")
    p(
        "7 Aralık yerel denetiminde 44.082 farklı hücre–gün ve 822 hücre korunmuştur. 41.358 satırda 27 özellik sonludur; 2.724 satırda en az bir eksik vardır. İki saklama biçimi ayrı okuyucuyla karşılaştırılmış; bağlı 3.670 dosyanın toplam 8.053.045.148 baytı ve 60 ay makbuzu güncel hash kimlikleriyle eşleşmiştir. Bu denetim bilinen deneysel kohortun dosya bütünlüğünü gösterir; bütün ham kaynakların yeniden üretildiği veya etiketlerin doğrulandığı anlamına gelmez (Proje yerel kayıtları, 2026a)."
    )
    content.append({"type": "table", "name": "missing"})
    content.append(
        {
            "type": "figure",
            "path": str(figure_path),
            "text": "Deneysel kohortun yıl bazında toplam ve ana teknik destekli satırları. Kaynak: 7 Aralık model devri geri okuması; etiket kabulü veya yeni eğitim değildir.",
        }
    )
    content.append({"type": "table", "name": "support"})
    p(
        "34.365 satırda tam meteoroloji desteği ve 15 sonlu dinamik alan birlikte bulunur. Bu sayı, dokuz senaryonun her birinde bütün satırların öğrenmeye alındığı anlamına gelmez; senaryoya bağlı grup ve üyelik koşulları ayrıca uygulanır. Model dosyalarının özellik sırası doğrulanmış, bu veri birleştirme adımında yeni model öğrenimi veya yeni skor üretilmemiştir."
    )
    old_page(5)
    old_page(6)
    old_page(7)
    # The old prototype description is useful, but stale package counts must be replaced.
    h("Yerel Prototip ve Taşınabilir Çalışma Paketi")
    p(
        "Geçmiş 2022 sonuçlarını gösteren yerel prototip, deneysel model puanını, aynı hücre/ay içindeki inceleme sırasını ve kaynak/kalite bağlamını birlikte sunar. Bunlar yüzde yangın riski olarak gösterilmez. İki değerlendirme takviminde 244 farklı hücre konumu ve 12 açıklayıcı örneğe geçiş bulunur. Mersin il filtresinde görülen 2.038 satır, ayrı Mersin kaynağıyla kurulmuş 2.383 satırlık takvimle aynı örneklem değildir."
    )
    content.append({"type": "table", "name": "delivery"})
    p(
        "Güncel paket 518 dosya ve 42.116.126 baytlık ZIP içerir. Önceki 499 dosya byte olarak korunmuş; yeni birleşik veri ve tam inceleme ekranı bunlara eklenmiştir. Dizin, arşiv CRC/hash ve farklı klasöre çıkarma kontrolleri yapılmıştır. Bu sürümün gerçek tarayıcı görünümü yeniden incelenmiş sayılmaz; dosya ve bağlantı denetimi ile görsel tarayıcı denetimi ayrı kayıt türleridir (Proje yerel kayıtları, 2026a; 2026d)."
    )
    h("Ayrı Yıl Hazırlığı ve Açık Girdi Sorunu")
    p(
        "25 Kasım sınırlı uygulanabilirlik incelemesinde 2024'ten 2.960 katalog tespiti ve 366 günlük meteoroloji geri okuması değerlendirilmiştir. Bunlar gerçek yangın veya yeni kabul edilmiş S sayısı değildir. Ana modelin dört geçmiş NDVI/NDMI girdisi için 2024 üretimi tamamlanmadığı için ayrı yıl model değerlendirmesi yapılmamıştır. Eksik alanlar uydurma değerlerle tamamlanmamıştır (Proje yerel kayıtları, 2026e)."
    )
    p(
        "Yerel Landsat uyumluluk provası önce tek hücrede yürütülmüştür. 7 Aralık dört il örnekleminde Antalya ve İzmir'in dört özet kontrolü tamamlanmış; Mersin yakın kızılötesi isteğine raster yerine HTML yanıt geldiğinde işlem durmuştur. Muğla bu koşuda işlenmemiştir. Dolayısıyla dört il uyumluluğu ve tüm 2024 özellik üretimi tamamlandı sayılmaz. Bu hata mevcut 2018–2022 deneysel tablonun değerlerini değiştirmemiştir."
    )
    h("Sonuçların Yorum Sınırı")
    p(
        "En önemli açık, daha çok satır bulunmasından farklı bir sorundur: modelin kaynak üyeliğini ayırması ile gerçek yeni orman yangınını ayırması aynı iddia değildir. Kaynak seçiminin coğrafya, mevsim, gözlenebilirlik ve raporlama davranışıyla ilişkisi sonuçları etkileyebilir. Aynı hücredeki gün karşılaştırmaları bu etkilerin bir kısmını sınırlar; tümünü ortadan kaldırmaz. Özellikle yakın günlerdeki sınırlı ayrım, güçlü günlük yangın tahmini sonucunun henüz desteklenmediğini gösterir."
    )
    p(
        "Kırmızı, sarı ve yeşil sınıflar, yüzde vermeseler de kullanıcı tarafından risk düzeyi olarak anlaşılabilir. Bu nedenle renkli operasyonel risk sınıfları mevcut yardımcı puanlardan doğrudan türetilmemiştir. Böyle bir ürün kararı, hedefin dayanağı ve eşiklerin ayrı değerlendirmesiyle birlikte ele alınmalıdır."
    )
    h("SONUÇ", 1)
    p(
        "Bu aşamada dört il için izlenebilir bir deneysel veri paketi kurulmuş, mevcut aday/kaynak üyelikleri korunmuş ve günlük sıralama modelleri çalıştırılmıştır. Güncel çalışma kopyası 44.082 hücre–günü, 27 özellik ve toplam 106 sütunda bir araya getirir. Teknik veri hazırlığı, mevcut modellerin aktarımı ve yerel inceleme altyapısı tamamlanmış somut ürünlerdir."
    )
    p(
        "Ölçülen yardımcı sonuçlar dört il genelinde bazı ayrım işaretleri gösterse de ayrı kaynak ve yakın gün kesitleri sınırlamaları ortaya koymaktadır. Bu nedenle sonuçlar gerçek yangın olasılığı veya doğrulanmış AP başarımı olarak sunulmamaktadır. Veri kabul koşullarını korumak, projenin ana 24 saatlik hedefinden vazgeçmek anlamına gelmez; mevcut kanıtın desteklediği sonuç ile araştırma amacını ayrı göstermeyi gerektirir."
    )
    h("Kalan Çalışmalar ve Teslim Kapsamı")
    p(
        "İlk kalan iş, S/U seçim süreci ve olay başlangıç belirsizliklerinin gerçek yangın hedefine aktarımını hangi varsayımların destekleyebileceğini sonuç/tartışma bölümünde açık bir kabul çerçevesine bağlamaktır. Bu dayanak bulunamazsa teslim iddiası koşullu sıralama araştırması düzeyinde tutulmalıdır. Sonraki teknik iş, eksik 2024 bitki örtüsü girdilerinin yerel ve maliyet sınırları içinde uygulanabilirliğini sonuçlandırmak; yalnız uygun girdiler ve yöntem kapsamı netleşirse ayrı yıl sınamasını yürütmektir."
    )
    p(
        "Nihai etiketli eğitim birleştirmesi için meteoroloji, arazi/örtü, bitki örtüsü, gözlem ve hedef parçalarının güncel kimlik/şema/anahtar/zaman/eksiklik kontrolleri ayrı sunulmalı ve rapora bağlı araştırmacı onayı alınmalıdır. Bu taslak veya genel devam talimatı söz konusu onay yerine geçmez. Danışman bilgisi, resmî teslim tarihi ve akademik katkı beyanı son teslimden önce araştırmacı tarafından tamamlanacaktır."
    )
    table_names = {
        "literature": "İncelenen gerçek çalışmaların hedefleri ve bu araştırmadaki rolleri.",
        "dataset": "2018–2022 deneysel veri kapsamı. Sayılar yangın sayısı değildir.",
        "model": "Ana günlük sıralama modelinin sabit ayarları.",
        "cohorts": "Daha önce incelenmiş 2022 değerlendirme takvimleri.",
        "missing": "Birleşik inceleme tablosunda eksiklik aileleri ve örtüşme.",
        "support": "Yıllara göre veri ve modelin ana teknik girdi desteği.",
        "results": "Ortak uygun çiftlerde yardımcı kredi aralıkları. Dokuz ayarın minimum–maksimumu; güven aralığı değildir.",
        "overlap": "Ayrı Mersin kaynağında örtüşme duyarlılığı. Gerçek yangın doğrulaması değildir.",
        "cases": "Yüksek ve düşük sıralanmış açıklayıcı 2022 örnekleri; bağımsız yangın başarımı değildir.",
        "delivery": "7 Aralık 2026 çalışma paketinin bileşenleri.",
    }
    chapter, table_no, figure_no = 0, 0, 0
    for block in content:
        kind = block["type"]
        if kind == "heading":
            level = block["level"]
            if level == 1:
                chapter += 1
                table_no = figure_no = 0
                proto = remove_annotations(deepcopy(original[232]))
            else:
                proto = original[252 if level == 2 else 260]
            pnode = new_paragraph(proto, block["text"], page_break=level == 1 and chapter > 1)
            body.append(pnode)
        elif kind == "p":
            body.append(new_paragraph(original[233], block["text"]))
        elif kind == "table":
            name = block["name"]
            table_no += 1
            body.append(caption(original[277], f"Tablo {chapter}.{table_no}.", table_names[name]))
            item = tables[name]
            body.append(data_table(original[278], item["headers"], item["rows"], item["widths"]))
            body.append(new_paragraph(original[233], ""))
        elif kind == "figure":
            figure_no += 1
            image_doc = Document()
            image_p = image_doc.add_paragraph()
            image_p.add_run().add_picture(str(figure_path), width=Inches(6.0))
            pnode = deepcopy(image_p._p)
            pp = E.SubElement(pnode, W + "pPr")
            pnode.insert(0, pp)
            prop(pp, "jc", val="center")
            prop(pp, "keepNext")
            for blip in pnode.iter(A + "blip"):
                blip.set(R + "embed", "rIdProgressFigure")
            body.append(pnode)
            body.append(
                caption(
                    original[239], f"Şekil {chapter}.{figure_no}.", block["text"], keep_next=False
                )
            )
    body.append(section_end(original[403]))
    body.append(new_paragraph(remove_annotations(deepcopy(original[404])), "KAYNAKLAR"))
    # Author-year, alphabetical records as required by the supplied template.
    references = sorted(old["references"], key=lambda x: x["text"])
    for item in references:
        body.append(new_paragraph(original[405], item["text"] + " " + item["url"]))
        body.append(new_paragraph(original[405], ""))
    local_refs = [
        (
            "a",
            "Birleşik araştırma verisi ve taşınabilir çalışma paketi, 7 Aralık 2026. RESEARCH_DATA_ASSEMBLY_2026-12-07.md; WORKING_RESEARCH_RELEASE_2026-12-07.md.",
        ),
        (
            "b",
            "Sabit ana meteoroloji sıralama sonuçları, 23 Kasım 2026. DATASET_SUPPORT_AND_WEATHER_REVIEW_2026-11-23.md.",
        ),
        (
            "c",
            "Kaynak örtüşmesi sınama sonuçları, 24 Kasım 2026. SOURCE_DISJOINT_EVALUATION_RESULTS_2026-11-24.md.",
        ),
        (
            "d",
            "Coğrafi araştırma prototipi ve örnek incelemeleri, 24 Kasım 2026. GEOGRAPHIC_RESEARCH_PROTOTYPE_2026-11-24.md; FROZEN_CASE_REVIEW_2026-11-24.md.",
        ),
        (
            "e",
            "Ayrı yıl uygulanabilirliği ve yerel Landsat sonuçları, 25 Kasım–7 Aralık 2026. 2024_FEASIBILITY_RESULTS_2026-11-25.md; LOCAL_LANDSAT_COMPATIBILITY_RESULTS_2026-11-25.md; 7 Aralık veri birleştirme raporu.",
        ),
    ]
    for suffix, text in local_refs:
        body.append(
            new_paragraph(
                original[405],
                f"Proje yerel kayıtları, 2026{suffix}. {text} Kamuya açık bağımsız yayın değil; yerel denetim ve yazılım kaydı.",
            )
        )
        body.append(new_paragraph(original[405], ""))
    body.append(section_end(original[460]))
    body.append(new_paragraph(original[461], "EKLER"))
    body.append(new_paragraph(original[252], "Ek A. Özellik Sözlüğü"))
    pnode = body[-1]
    for x in pnode.findall("./" + W + "pPr/" + W + "numPr"):
        x.getparent().remove(x)
    dictionary = load(RELEASE / "package/historical/data/feature_dictionary.json")
    rows = [
        [str(i + 1), item["name"], item["meaning_tr"] + " (" + item["unit"] + ")"]
        for i, item in enumerate(dictionary)
    ]
    body.append(
        data_table(original[278], ["No", "Alan", "Anlam ve birim"], rows, [0.07, 0.47, 0.46])
    )
    body.append(
        new_paragraph(
            original[233],
            "Sözlükteki bütün alanlar aday özelliklerdir; ana sıralama modeli yalnız 11 meteoroloji ve dört bitki örtüsü alanını kullanır. Eksikler NaN olarak korunur. Bu sözlük her girdinin tahmin anındaki gerçek yayımlanma zamanını doğrulamaz.",
        )
    )
    body.append(new_paragraph(original[233], "Ek B. Yerel kanıtların yeniden bulunması"))
    for label, path in [
        ("Birleşik veri", ASSEMBLY),
        ("Ayrı veri denetimi", BASE / "research_assembly_audit_v1/20261207T172107Z_2925af0f"),
        ("Model devri", BASE / "research_model_handoff_v1/20261207T172704Z_effec3df"),
        ("Ana model ölçüleri", BASE / "primary_weather_rank_run_v1/20261123T143258Z_35678270"),
        (
            "Kaynak örtüşmesi",
            BASE / "source_disjoint_frozen_assessment_v1/20261124T031245Z_91cd329d",
        ),
        ("Çalışma paketi", RELEASE),
    ]:
        # Long machine paths stay in an appendix, with discretionary break positions.
        text = f"{label}: " + str(path).replace("\\", "/").replace("/", "/\u200b").replace(
            "_", "_\u200b"
        )
        pnode = new_paragraph(original[405], text)
        prop(pnode.find(W + "pPr"), "ind", left=0, hanging=0)
        body.append(pnode)
        body.append(new_paragraph(original[405], ""))
    body.append(deepcopy(original[476]))
    if len(list(root.iter(W + "sectPr"))) != 12:
        raise ValueError("Section count changed")
    parts["word/document.xml"] = E.tostring(
        root, xml_declaration=True, encoding="UTF-8", standalone=True
    )
    settings = E.fromstring(parts["word/settings.xml"])
    prop(settings, "updateFields", val="true")
    parts["word/settings.xml"] = E.tostring(
        settings, xml_declaration=True, encoding="UTF-8", standalone=True
    )
    relationships = E.fromstring(parts["word/_rels/document.xml.rels"])
    E.SubElement(
        relationships,
        P + "Relationship",
        Id="rIdProgressFigure",
        Type=R[1:-1] + "/image",
        Target="media/progress_figure.png",
    )
    parts["word/_rels/document.xml.rels"] = E.tostring(
        relationships, xml_declaration=True, encoding="UTF-8", standalone=True
    )
    parts["word/media/progress_figure.png"] = figure_path.read_bytes()
    # png is already declared by the reference; fail rather than silently mislabel.
    types = E.fromstring(parts["[Content_Types].xml"])
    if not any(x.get("Extension") == "png" for x in types):
        E.SubElement(
            types,
            "{http://schemas.openxmlformats.org/package/2006/content-types}Default",
            Extension="png",
            ContentType="image/png",
        )
        parts["[Content_Types].xml"] = E.tostring(
            types, xml_declaration=True, encoding="UTF-8", standalone=True
        )
    core = E.fromstring(parts["docProps/core.xml"])
    for tag, text in [
        ("{http://purl.org/dc/elements/1.1/}title", title),
        ("{http://purl.org/dc/elements/1.1/}creator", author),
        (
            "{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}lastModifiedBy",
            "Research progress draft",
        ),
    ]:
        node = core.find(tag)
        if node is not None:
            node.text = text
    parts["docProps/core.xml"] = E.tostring(
        core, xml_declaration=True, encoding="UTF-8", standalone=True
    )
    target = folder / "authored.docx"
    with ZipFile(target, "w", ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)
    text = plain(root)
    if any(word.lower() in text.lower() for word in ("porfirin", "tiyofen", "2016-YL")):
        # The temporary field placeholder is allowed until Word refresh; chemistry is not.
        raise ValueError("Unexpected sample content")
    manifest = {
        "reference_sha256": REF_HASH,
        "authored_sha256": sha(target.read_bytes()),
        "date": "2026-12-07",
        "stage": "progress_draft_not_final_thesis",
        "source_inputs": {
            str(p): sha(p.read_bytes())
            for p in [
                Path("docs/research/thesis_report_content_2026-11-24.json"),
                OLD / "report_tables.json",
                figure_path,
                RELEASE / "package/historical/data/feature_dictionary.json",
            ]
        },
        "expected_table_count": 11,
        "expected_sections": 12,
        "new_fit": False,
        "new_prediction": False,
        "final_label_merge": False,
        "blocks": content,
        "tables": tables,
    }
    save(folder / "authoring_manifest.json", manifest)
    print("PASS background_authored_template_copy")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--figure", type=Path, required=True)
    args = parser.parse_args()
    build(args.workdir.resolve(), args.profile.resolve(), args.figure.resolve())
