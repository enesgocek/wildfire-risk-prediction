"""Keep Word-refreshed native fields while restoring preserve-only template parts."""

import argparse
import hashlib
import json
import posixpath
from collections import Counter
from copy import deepcopy
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree as E
from pypdf import PdfReader

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def package(path):
    with ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError("Broken ZIP")
        return {name: z.read(name) for name in z.namelist()}


def rel_key(rel, parts):
    target = rel.get("Target")
    mode = rel.get("TargetMode", "Internal")
    if mode != "External":
        path = posixpath.normpath(str(PurePosixPath("word") / target))
        if path not in parts:
            raise ValueError("Missing relationship target")
        target = sha(parts[path])
    return rel.get("Type"), mode, target


def finalize(folder):
    authored = package(folder / "authored.docx")
    refreshed = package(folder / "refreshed.docx")
    root = E.fromstring(refreshed["word/document.xml"])
    old_root = E.fromstring(authored["word/document.xml"])
    source_sections = list(old_root.iter(W + "sectPr"))
    refreshed_sections = list(root.iter(W + "sectPr"))
    if len(source_sections) != 12 or len(refreshed_sections) != 12:
        raise ValueError("Sections changed in Word")
    authored_rels = E.fromstring(authored["word/_rels/document.xml.rels"])
    refreshed_rels = E.fromstring(refreshed["word/_rels/document.xml.rels"])
    lookup = {rel_key(r, authored): r.get("Id") for r in authored_rels}
    remap = {}
    for rel in refreshed_rels:
        key = rel_key(rel, refreshed)
        if key in lookup:
            remap[rel.get("Id")] = lookup[key]
    for element in root.iter():
        if element.tag in (W + "footerReference", W + "headerReference"):
            # These references are restored with the original section below.
            continue
        for name, value in list(element.attrib.items()):
            if name.startswith(R):
                if value not in remap:
                    raise ValueError("Unmapped used relationship")
                element.set(name, remap[value])
    for old, fresh in zip(source_sections, refreshed_sections, strict=True):
        fresh.getparent().replace(fresh, deepcopy(old))
    styles = E.fromstring(authored["word/styles.xml"])
    # Word retained source tab stops in a few generated contents entries. A
    # single separator must lead to the right page-number tab, not a short tab.
    known_tab_positions = {
        node.get(W + "pos")
        for node in styles.iter(W + "tab")
        if node.get(W + "pos") and int(node.get(W + "pos")) < 8787
    }
    for control in root.iter(W + "sdtContent"):
        for paragraph in control.iter(W + "p"):
            separators = paragraph.findall(".//" + W + "r/" + W + "tab")
            if not separators:
                continue
            if len(separators) == 1:
                # Margin-relative tabs avoid the retained template's short-tab
                # fallback in unnumbered TOC entries (abstract and appendices).
                separator = separators[0]
                replacement = E.Element(
                    W + "ptab",
                    {W + "alignment": "right", W + "relativeTo": "margin", W + "leader": "dot"},
                )
                separator.getparent().replace(separator, replacement)
            pp = paragraph.find(W + "pPr")
            if pp is None:
                pp = E.Element(W + "pPr")
                paragraph.insert(0, pp)
            tabs = pp.find(W + "tabs")
            if tabs is None:
                tabs = E.SubElement(pp, W + "tabs")
            else:
                tabs.clear()
            for pos in sorted(known_tab_positions, key=int):
                E.SubElement(tabs, W + "tab", {W + "val": "clear", W + "pos": pos})
            if len(separators) > 1:
                style = pp.find(W + "pStyle")
                level = {"T1": 0, "T2": 1, "T3": 2}.get(
                    style.get(W + "val") if style is not None else "T1", 0
                )
                E.SubElement(
                    tabs, W + "tab", {W + "val": "left", W + "pos": str(567 + 283 * level)}
                )
            E.SubElement(
                tabs, W + "tab", {W + "val": "right", W + "pos": "8787", W + "leader": "dot"}
            )
            # The schema places tabs before paragraph spacing, indent and run props.
            pp.remove(tabs)
            later = {W + x for x in ("spacing", "ind", "contextualSpacing", "rPr", "sectPr")}
            position = next((i for i, x in enumerate(pp) if x.tag in later), len(pp))
            pp.insert(position, tabs)
    allowed_styles = {s.get(W + "styleId") for s in styles.findall(W + "style")}
    used_styles = {s.get(W + "val") for s in root.iter(W + "pStyle")}
    if not used_styles <= allowed_styles:
        raise ValueError("Word introduced a missing paragraph style")
    for node in root.iter(W + "numId"):
        if node.get(W + "val") != "5":
            raise ValueError("Heading numbering changed")
    authored["word/document.xml"] = E.tostring(
        root, encoding="UTF-8", xml_declaration=True, standalone=True
    )
    settings = E.fromstring(authored["word/settings.xml"])
    update_fields = settings.find(W + "updateFields")
    if update_fields is not None:
        update_fields.set(W + "val", "false")
    authored["word/settings.xml"] = E.tostring(
        settings, encoding="UTF-8", xml_declaration=True, standalone=True
    )
    final = folder / "Bitirme_Projesi_Ilerleme_Taslagi_2026-12-07.docx"
    with ZipFile(final, "w", ZIP_DEFLATED) as z:
        for name, data in authored.items():
            z.writestr(name, data)
    print("PASS refreshed_fields_with_original_package_fidelity")


def audit(folder):
    ref = package(folder / "reference.docx")
    path = folder / "Bitirme_Projesi_Ilerleme_Taslagi_2026-12-07.docx"
    final = package(path)
    root = E.fromstring(final["word/document.xml"])
    reference_root = E.fromstring(ref["word/document.xml"])
    editable = {
        "word/document.xml",
        "word/settings.xml",
        "word/_rels/document.xml.rels",
        "docProps/core.xml",
        "[Content_Types].xml",
    }
    unchanged = []
    for name, data in ref.items():
        if name not in editable:
            if final.get(name) != data:
                raise ValueError("Preserve-only package part differs: " + name)
            unchanged.append(name)
    for a, b in zip(reference_root.iter(W + "sectPr"), root.iter(W + "sectPr"), strict=True):
        # Compare section geometry and references independently of namespace declarations.
        if E.tostring(a, method="c14n", exclusive=True) != E.tostring(
            b, method="c14n", exclusive=True
        ):
            raise ValueError("Original section properties differ")
    text = " ".join(t.text or "" for t in root.iter(W + "t"))
    for forbidden in ("porfirin", "tiyofen", "2016-YL", "Dizin hazırlanıyor", "Error!", "Hata!"):
        if forbidden.lower() in text.lower():
            raise ValueError("Stale visible sample/field error: " + forbidden)
    tables = list(root.iter(W + "tbl"))
    expected = json.loads((folder / "authoring_manifest.json").read_text(encoding="utf8"))
    # Count the native data tables after Word has refreshed the contents control.
    if len(tables) != expected["expected_table_count"]:
        raise ValueError("Wrong native data-table count")
    table_text = []
    for table in tables:
        table_text.append(
            [
                [
                    "".join(t.text or "" for t in cell.iter(W + "t"))
                    for cell in row.findall(W + "tc")
                ]
                for row in table.findall(W + "tr")
            ]
        )
    checked_cells = 0
    for item in expected["tables"].values():
        rows = [item["headers"]] + item["rows"]
        if rows not in table_text:
            raise ValueError("A native table differs from evidence content")
        checked_cells += sum(len(row) for row in rows)
    dictionary_path = next(
        Path(path) for path in expected["source_inputs"] if path.endswith("feature_dictionary.json")
    )
    dictionary = json.loads(dictionary_path.read_text(encoding="utf8"))
    dictionary_rows = [["No", "Alan", "Anlam ve birim"]] + [
        [str(i + 1), item["name"], item["meaning_tr"] + " (" + item["unit"] + ")"]
        for i, item in enumerate(dictionary)
    ]
    if dictionary_rows not in table_text:
        raise ValueError("Feature dictionary differs")
    checked_cells += sum(len(row) for row in dictionary_rows)
    pdf_path = path.with_suffix(".pdf")
    pdf = PdfReader(pdf_path)
    all_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    pages = []
    for i, page in enumerate(pdf.pages, 1):
        t = page.extract_text() or ""
        if len(t.strip()) < 30:
            raise ValueError("Unexpected blank PDF page")
        pages.append({"page": i, "characters": len(t), "sha256": sha(t.encode("utf8"))})
    for term in ("44.082", "34.365", "106", "rank:pairwise", "0,567280", "0,528110"):
        if term not in all_text:
            raise ValueError("A key actual research result is missing: " + term)
    toc = pdf.pages[3].extract_text()
    if "GENEL BİLGİLER" not in toc or "MATERYAL VE YÖNTEM" not in toc:
        raise ValueError("Native contents were not refreshed")
    if "Şekil 4.1." not in pdf.pages[18].extract_text():
        raise ValueError("Figure caption is detached from its figure")
    for image in root.iter(
        "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr"
    ):
        if image.get("id") == "0":
            raise ValueError("Invalid drawing identifier")
    report = {
        "status": "passed_native_structure_numerical_cells_and_pdf_text",
        "docx_sha256": sha(path.read_bytes()),
        "pdf_sha256": sha(pdf_path.read_bytes()),
        "reference_sha256": sha((folder / "reference.docx").read_bytes()),
        "preserved_package_parts": unchanged,
        "original_sections": 12,
        "native_tables": len(tables),
        "checked_table_cells": checked_cells,
        "pages": pages,
        "page_count": len(pages),
        "render_visual_review": "required_separately",
        "scientific_values_unchanged": True,
        "new_fit": False,
        "new_prediction": False,
        "final_label_merge": False,
        "intentional_missing_metadata": ["advisor_name_and_title"],
        "producer_sha256": {
            str(path): sha(path.read_bytes())
            for path in (
                Path(__file__).resolve(),
                Path("scripts/quality/build_template_progress_draft.py"),
                Path("scripts/quality/inspect_progress_template.py"),
                Path("scripts/quality/export_progress_word_background.ps1"),
                Path("scripts/quality/audit_progress_draft_evidence.py"),
            )
        },
        "field_codes": [n.text for n in root.iter(W + "instrText")],
        "styles_used": dict(Counter(n.get(W + "val") for n in root.iter(W + "pStyle"))),
    }
    (folder / "readback.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print("PASS final_docx_pdf_readback", len(pages), "pages", checked_cells, "table cells")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if args.audit:
        audit(args.workdir.resolve())
    else:
        finalize(args.workdir.resolve())
