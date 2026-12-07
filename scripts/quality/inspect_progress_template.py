"""Record a retained, locally supplied thesis template without changing it."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from lxml import etree as E
from pypdf import PdfReader

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", type=Path, required=True)
    args = parser.parse_args()
    folder = args.workdir.resolve()
    ref = folder / "reference.docx"
    if sha(ref.read_bytes()) != "2c55aa78a710c4f7f28b9f479858b58cbefff767ab52cf9bf79951ea05bf91c9":
        raise ValueError("Retained reference changed")
    with ZipFile(ref) as zipped:
        parts = {
            name: {"bytes": len(zipped.read(name)), "sha256": sha(zipped.read(name))}
            for name in zipped.namelist()
        }
        root = E.fromstring(zipped.read("word/document.xml"))
        styles = E.fromstring(zipped.read("word/styles.xml"))
        if any("vbaproject" in name.lower() for name in parts):
            raise ValueError("Macro content is not supported")
        sections = []
        for index, section in enumerate(root.iter(W + "sectPr")):
            sections.append({"ordinal": index + 1, "xml": E.tostring(section, encoding="unicode")})
        inventory = {
            "reference_sha256": sha(ref.read_bytes()),
            "parts": parts,
            "sections": sections,
            "styles": {
                s.get(W + "styleId"): E.tostring(s, encoding="unicode")
                for s in styles.findall(W + "style")
            },
            "field_codes": [n.text for n in root.iter(W + "instrText")],
            "source_pdf_sha256": sha((folder / "reference_word.pdf").read_bytes()),
            "source_page_count": len(PdfReader(folder / "reference_word.pdf").pages),
            "source_page_images": {
                p.name: sha(p.read_bytes())
                for p in sorted((folder / "reference_render").glob("page-*.png"))
            },
        }
    if len(sections) != 12 or inventory["source_page_count"] != 25:
        raise ValueError("Unexpected template section/page structure")
    (folder / "template_inventory.json").write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    contract = """# Template execution contract

Reference: reference.docx in this directory, SHA-256
2c55aa78a710c4f7f28b9f479858b58cbefff767ab52cf9bf79951ea05bf91c9.
The reference remains unchanged. Word exported 25 pages read-only in an isolated,
invisible instance; all 25 rendered page images were inspected by the assistant.
No foreground input was used after the user's background-work request.
The bundled LibreOffice renderer was unavailable; the user enabled editing of
the trusted original before the background Word object-model route was used.

## Page system and recurring structure

Twelve original section-property elements are preserve-only. A4 portrait,
11906 x 16838 twips; left margin 1701 twips (3 cm), other margins 1418
twips (2.5 cm); header/footer around 708 twips. Preserve the actual original
header/footer references, lower-Roman preliminaries and main Arabic restart.
Source section ranges (top-level body children, zero based, inclusive):
0-28 outer cover; 29-60 inner cover; 61-73 acknowledgement; 74-78 contents;
79-102 figures; 103-132 tables; 133-149 abbreviations; 150-191 Turkish
abstract; 192-231 English abstract; 232-403 five main chapters; 404-460
references; 461-476 appendices/final section properties.

## Typography, tables and figures

Preserve original styles/theme/numbering byte-for-byte. Normal is Times New
Roman 12 pt, justified, line=360 (1.5), no extra paragraph-after spacing;
body pattern 233 has first-line indent 709 twips. Heading styles Balk1,
Balk2 and Balk3 come from source; main chapters use numId=5 at levels 0/1/2.
Level 1 is 14 pt bold, before=600/after=240 twips; source subheadings are
12 pt bold. Each main chapter starts a new page as in the reference.
Covers preserve centered paragraph/run patterns, blank-line rhythm and rId8 logo.
Abstract header/body uses original single-spacing patterns and must fit one page.
Bibliography uses source 405 hanging indent 567 twips and single line spacing;
one blank line between references. Use author-year citations (vd. for 3+ authors).
Figure caption style ekiller (display name Şekiller), below the figure; table
caption style Tablolar, above the table. Source data-table style TabloKlavuzu,
bounded to the 8787-twip writing area; repeating header, expanding rows.
Captions preserve bold label and regular description, source spacing and alignment.
Figures fit the same writing area. Lists/heading numbering remain native Word.

## Intended edits and slot map

Cover text locations 6/33 department, 15/44 project title, 19/48 author,
53 advisor, 28/60 preparation year; replace within existing paragraph/run
formatting. Supplied project title and department are authoritative. Unknown
advisor stays an intentional editable placeholder; no jury/acceptance/funding claim.
Replace sample acknowledgements and all chemistry content, examples and captions.
Remove blue instructional text boxes/connectors; preserve image-only cover logo.
Preserve the native contents/control and figure/table index fields; refresh in Word.
Replace abbreviation entries; fill Turkish/English abstract metadata and body;
remove sample dotted padding. Preserve each original section-ending property.
Main body retains five chapter roles: introduction, background, materials/method,
results/discussion, conclusion. Use cloned heading/body/table/caption patterns.
References and appendices use their source patterns. New content may expand
the corresponding source blocks; cover spacing and one-page abstracts remain gates.

## Package fidelity and correctness gates

template_inventory.json records all parts, field codes, styles and section XML.
Authoring patches only document.xml, settings.xml, document relationships and
core properties, plus new research images/content-type declarations if needed.
All other original parts (styles, numbering, theme, headers/footers, customXml,
existing media/embeddings) are preserve-only. Remove unused chemistry examples
from the visible body; unreferenced source package assets are retained intact.
After Word field refresh, patch only refreshed document.xml into the authored
package, restore the twelve original section-property elements and confirm all
style/numbering/relationship references resolve against preserved parts.
Render the final patched DOCX through a separate invisible Word instance and
inspect every output page. Verify headings/caption indexes/page fields and no
visible sample chemistry or false completed-result text remains. Deliver as a
dated progress draft, not as final thesis or accepted fire-risk training data.
"""
    (folder / "artifact.md").write_text(contract, encoding="utf-8")
    print("PASS template_structure_and_execution_contract_recorded")


if __name__ == "__main__":
    main()
