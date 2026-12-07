"""Prepare a new progress-copy revision against explicit school-template rules.

The accepted prior draft and scientific artifacts are never changed. Personal
cover metadata is supplied through an output-only JSON profile.
"""

import argparse
import hashlib
import json
import re
import shutil
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree as E
from pypdf import PdfReader

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ROOT = Path(__file__).resolve().parents[2]
PRIOR = ROOT / "outputs/reports/dataset/thesis_template_review_v1/20261207T181334Z_bfa5aa3d"
STEM = "Bitirme_Projesi_Ilerleme_Taslagi_2026-12-07"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text(node):
    return "".join(n.text or "" for n in node.iter(W + "t"))


def prop(parent, tag, **attrs):
    node = parent.find(W + tag)
    if node is None:
        node = E.SubElement(parent, W + tag)
    for k, v in attrs.items():
        node.set(W + k, str(v))
    return node


def replace(node, value):
    nodes = list(node.iter(W + "t"))
    nodes[0].text = value
    for child in nodes[1:]:
        child.text = ""


def title_case(value):
    return re.sub(
        r"[^\W\d_]+",
        lambda m: m[0][0].translate(str.maketrans("iı", "İI")).upper() + m[0][1:],
        value,
        flags=re.UNICODE,
    )


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def prepare(profile_path):
    profile = json.loads(profile_path.read_text(encoding="utf8"))
    name = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8]
    folder = ROOT / "outputs/reports/dataset/thesis_template_review_v2" / name
    folder.mkdir(parents=True)
    for item in (
        "reference.docx",
        "template_inventory.json",
        "authoring_manifest.json",
        "artifact.md",
    ):
        shutil.copyfile(PRIOR / item, folder / item)
    dump(folder / "cover_profile.json", profile)
    with ZipFile(PRIOR / (STEM + ".docx")) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    root = E.fromstring(parts["word/document.xml"])
    body = root.find(W + "body")
    prior_xml = E.fromstring(parts["word/document.xml"])
    prior_tables = [text(x) for x in prior_xml.iter(W + "tbl")]
    changes = []
    callouts = {
        "Tablo 2.1.": "İncelenen çalışmaların karşılaştırması Tablo 2.1'de sunulmuştur.",
        "Tablo 3.1.": "Veri kapsamının özeti Tablo 3.1'de verilmiştir.",
        "Tablo 3.2.": "Sabit model ayarları Tablo 3.2'de gösterilmiştir.",
        "Tablo 3.3.": "İki değerlendirme takviminin kapsamı Tablo 3.3'te özetlenmiştir.",
        "Tablo 4.1.": (
            "Eksiklik aileleri Tablo 4.1'de, yıllık teknik destek Şekil 4.1 ve "
            "Tablo 4.2'de gösterilmiştir."
        ),
        "Tablo 4.3.": "Model karşılaştırmasının sayısal özeti Tablo 4.3'te verilmiştir.",
        "Tablo 4.4.": "Kaynak örtüşmesi kesitleri Tablo 4.4'te gösterilmiştir.",
        "Tablo 4.5.": "Seçili örnek günler Tablo 4.5'te sunulmuştur.",
        "Tablo 4.6.": "Çalışma paketinin bileşenleri Tablo 4.6'da özetlenmiştir.",
    }
    for p in list(body):
        if p.tag != W + "p":
            continue
        value = text(p)
        if value.startswith("En önemli açık, daha çok satır bulunmasından"):
            replace(
                p,
                "Kaynak üyeliğini ayırmak, gerçek yeni yangını ayırmakla eşdeğer değildir. "
                "Coğrafya, mevsim, gözlenebilirlik ve raporlama davranışı sonuçları etkileyebilir. "
                "Aynı hücredeki gün karşılaştırmaları bu etkileri tamamen gidermez. "
                "Yakın günlerdeki sınırlı ayrım, güçlü günlük yangın tahmini iddiasını henüz "
                "desteklememektedir.",
            )
        if value.startswith("Kırmızı, sarı ve yeşil sınıflar,"):
            replace(
                p,
                "Renkli risk sınıfları, yüzde verilmeden de risk düzeyi olarak anlaşılabilir. "
                "Bu nedenle mevcut yardımcı puanlardan operasyonel sınıflar üretilmemiştir. "
                "Böyle bir kullanım, hedefin ve eşiklerin ayrıca değerlendirilmesini gerektirir.",
            )
        if "Danışman bilgisi, resmî teslim tarihi" in value:
            replace(
                p, value.replace("Danışman bilgisi, resmî teslim tarihi", "Resmî teslim tarihi")
            )
        if value.startswith("Proje yerel kayıtları, 2026"):
            replace(
                p,
                value.replace(
                    " Kamuya açık bağımsız yayın değil; yerel denetim ve yazılım kaydı.", ""
                ),
            )
        pp = p.find(W + "pPr")
        if pp is None:
            pp = E.Element(W + "pPr")
            p.insert(0, pp)
        style = pp.find(W + "pStyle")
        style_id = style.get(W + "val") if style is not None else "Normal"
        if value.startswith("Danışman: ["):
            replace(p, "Danışman: " + profile["advisor_tr"])
        elif value.startswith("Supervisor: ["):
            replace(p, "Supervisor: " + profile["advisor_en"])
        if style_id in ("Balk2", "Balk3"):
            new = title_case(value)
            if new != value:
                replace(p, new)
                changes.append({"kind": "heading_case", "before": value, "after": new})
            prop(pp, "spacing", before=240, after=120, line=360, lineRule="auto")
        if value.startswith("Ek B. Yerel kanıtların"):
            prop(pp, "pStyle", val="Balk2")
            prop(pp, "spacing", before=240, after=120, line=360, lineRule="auto")
            replace(p, "Ek B. Yerel Kanıtların Yeniden Bulunması")
            for r in p.findall(W + "r"):
                rp = r.find(W + "rPr")
                if rp is None:
                    rp = E.SubElement(r, W + "rPr")
                prop(rp, "b", val=1)
        if style_id in ("Tablolar", "ekiller"):
            prop(pp, "ind", left=0, right=0, firstLine=0)
            prop(pp, "jc", val="center")
            if style_id == "Tablolar":
                prop(pp, "spacing", before=360, after=120, line=240, lineRule="auto")
            else:
                prop(pp, "spacing", before=120, after=360, line=360, lineRule="auto")
            for prefix, sentence in callouts.items():
                if value.startswith(prefix):
                    index = body.index(p)
                    preceding = next(
                        x
                        for x in reversed(list(body)[:index])
                        if x.tag == W + "p"
                        and text(x).strip()
                        and x.find("./" + W + "pPr/" + W + "pStyle") is None
                    )
                    last = next(x for x in reversed(list(preceding.iter(W + "t"))) if x.text)
                    last.text = last.text.rstrip() + " " + sentence
                    changes.append({"kind": "body_caption_reference", "caption": prefix})
        if p.find(".//" + W + "drawing") is not None and style_id != "Balk1":
            # The cover logo has no table adjacency; only the body plot is changed.
            if body.index(p) > 100:
                index = body.index(p)
                if index and not text(body[index - 1]).strip() and body[index - 1].tag == W + "p":
                    body.remove(body[index - 1])
                prop(pp, "spacing", before=360, after=0, line=360, lineRule="auto")
        if value.startswith(
            (
                "AP:",
                "CSV:",
                "ERA5-Land:",
                "FIRMS:",
                "FWI:",
                "NDMI:",
                "NDVI:",
                "PU:",
                "QA:",
                "S:",
                "U:",
                "UTC:",
                "XGBoost:",
            )
        ):
            short, meaning = value.split(": ", 1)
            for r in p.findall(W + "r"):
                p.remove(r)
            tabs = pp.find(W + "tabs")
            if tabs is None:
                tabs = E.SubElement(pp, W + "tabs")
            else:
                tabs.clear()
            E.SubElement(tabs, W + "tab", {W + "val": "left", W + "pos": "1701"})
            for content, bold in ((short, True), (": " + meaning, False)):
                r = E.SubElement(p, W + "r")
                rp = E.SubElement(r, W + "rPr")
                prop(rp, "b", val=int(bold))
                if not bold:
                    E.SubElement(r, W + "tab")
                E.SubElement(r, W + "t").text = content
            prop(pp, "spacing", before=0, after=0, line=240, lineRule="auto")
            prop(pp, "ind", left=1701, hanging=1701)
        if value.startswith(("Apostolakis,", "Huot,", "Kiryo,", "Kondylatos,")):
            last = next(x for x in reversed(list(p.iter(W + "t"))) if x.text)
            last.text += " Erişim tarihi: 7 Aralık 2026."
    while len(body) > 1 and body[-1].tag == W + "sectPr" and body[-2].tag == W + "p":
        trailing = body[-2]
        if text(trailing).strip() or trailing.find("./" + W + "pPr/" + W + "sectPr") is not None:
            break
        body.remove(trailing)
    prop(body[-2].find(W + "pPr"), "keepNext", val="0")
    if [text(x) for x in root.iter(W + "tbl")] != prior_tables:
        raise ValueError("A scientific table changed")
    parts["word/document.xml"] = E.tostring(
        root, encoding="UTF-8", xml_declaration=True, standalone=True
    )
    settings = E.fromstring(parts["word/settings.xml"])
    prop(settings, "updateFields", val="true")
    parts["word/settings.xml"] = E.tostring(
        settings, encoding="UTF-8", xml_declaration=True, standalone=True
    )
    with ZipFile(folder / "authored.docx", "w", ZIP_DEFLATED) as z:
        for n, b in parts.items():
            z.writestr(n, b)
    dump(
        folder / "format_revision.json",
        {
            "prior_docx_sha256": sha(PRIOR / (STEM + ".docx")),
            "reference_sha256": sha(folder / "reference.docx"),
            "changes": changes,
            "scientific_tables_unchanged": True,
            "new_scientific_work": False,
            "filled_chapters": [1, 2, 3, 4, 5],
            "chapters_4_5_are_current_results_drafts": True,
            "prior_final_artifacts_modified": False,
        },
    )
    print(str(folder.relative_to(ROOT)))


def audit(folder):
    final = folder / (STEM + ".docx")
    with ZipFile(final) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    with ZipFile(folder / "reference.docx") as z:
        ref = {n: z.read(n) for n in z.namelist()}
    editable = {
        "word/document.xml",
        "word/settings.xml",
        "word/_rels/document.xml.rels",
        "docProps/core.xml",
        "[Content_Types].xml",
    }
    for name in ref.keys() - editable:
        if parts[name] != ref[name]:
            raise ValueError("Preserve-only part changed: " + name)
    r = E.fromstring(parts["word/document.xml"])
    styles_root = E.fromstring(parts["word/styles.xml"])
    styles = {x.get(W + "styleId"): x for x in styles_root.findall(W + "style")}

    def effective_spacing(paragraph, style_id):
        chain = []
        while style_id in styles:
            entry = styles[style_id]
            chain.insert(0, entry)
            base = entry.find(W + "basedOn")
            style_id = base.get(W + "val") if base is not None else None
        result = {}
        for node in chain + [paragraph]:
            spacing = node.find("./" + W + "pPr/" + W + "spacing")
            if spacing is not None:
                result.update(spacing.attrib)
        return result

    prior = E.fromstring(ZipFile(PRIOR / (STEM + ".docx")).read("word/document.xml"))
    ref_root = E.fromstring(ref["word/document.xml"])
    for a, b in zip(ref_root.iter(W + "sectPr"), r.iter(W + "sectPr"), strict=True):
        if E.tostring(a, method="c14n", exclusive=True) != E.tostring(
            b, method="c14n", exclusive=True
        ):
            raise ValueError("Original page setup/section changed")
    if [text(t) for t in r.iter(W + "tbl")] != [text(t) for t in prior.iter(W + "tbl")]:
        raise ValueError("Scientific table text differs")
    headings = []
    captions = []
    body = r.find(W + "body")
    body_text = " ".join(text(p) for p in body if p.tag == W + "p")
    for p in body:
        ps = p.find("./" + W + "pPr/" + W + "pStyle")
        sid = ps.get(W + "val") if ps is not None else "Normal"
        if sid in ("Balk2", "Balk3"):
            if text(p) != title_case(text(p)):
                raise ValueError("Subheading capitalization differs")
            sp = effective_spacing(p, sid)
            if (sp.get(W + "before"), sp.get(W + "after")) != ("240", "120"):
                raise ValueError("Subheading spacing differs")
            headings.append(text(p))
        if sid in ("Tablolar", "ekiller"):
            label = re.match(r"(?:Tablo|Şekil) \d+\.\d+", text(p))[0]
            if body_text.count(label) < 2:
                raise ValueError("No body reference for " + label)
            captions.append(label)
    all_text = text(r)
    if "[Unvan" in all_text or "[Title" in all_text:
        raise ValueError("Unfilled advisor placeholder")
    pdf = PdfReader(final.with_suffix(".pdf"))
    texts = [p.extract_text() or "" for p in pdf.pages]
    chapters = {}
    for i, value in enumerate(texts, 1):
        if i < 10:
            continue
        for number, heading in enumerate(
            (
                "GİRİŞ",
                "GENEL BİLGİLER",
                "MATERYAL VE YÖNTEM",
                "ARAŞTIRMA BULGULARI VE TARTIŞMA",
                "SONUÇ",
            ),
            1,
        ):
            if f"{number}. {heading}" in value:
                chapters[number] = {"heading": heading, "pdf_page": i}
    if len(chapters) != 5:
        raise ValueError("Missing chapter")
    for i in [7, 8]:
        # Preliminaries remain one page each, with their original sections.
        if ("ÖZET" if i == 7 else "ABSTRACT") not in texts[i]:
            raise ValueError("Abstract pagination shifted")
    if sum("Erişim tarihi: 7 Aralık 2026." in t for t in texts) < 1:
        raise ValueError("Reference access dates missing")
    dump(
        folder / "format_readback.json",
        {
            "status": "passed_template_rules_pending_final_page_image_review",
            "pages": len(pdf.pages),
            "sections": len(list(r.iter(W + "sectPr"))),
            "preserved_parts": len(ref.keys() - editable),
            "headings_checked": headings,
            "caption_references_checked": captions,
            "chapter_starts": chapters,
            "scientific_tables_unchanged": True,
            "new_scientific_work": False,
            "docx_sha256": sha(final),
            "pdf_sha256": sha(final.with_suffix(".pdf")),
            "producer_sha256": sha(Path(__file__)),
        },
    )
    print("PASS template_format_review", len(pdf.pages), "pages", chapters)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    if args.audit:
        audit(args.audit.resolve())
    else:
        prepare(args.profile.resolve())
