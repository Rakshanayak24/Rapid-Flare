#!/usr/bin/env python3
"""Deterministic, no-LLM PDF datasheet to Excel catalog pipeline."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import fitz
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


HEADER = ["Spec type", "Attribute", "Value"]
REPLACEMENT = "\ufffd"


def clean_text(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def display_value(raw: str, attribute: str) -> str:
    """Repair common missing-font glyphs conservatively for human display."""
    value = clean_text(raw)
    if REPLACEMENT not in value:
        return value
    if attribute.casefold() == "dimensions":
        return value.replace(REPLACEMENT, " × ")
    if re.search(r"\d\s*\ufffd\s*\d", value):
        return value.replace(REPLACEMENT, "–")
    if " over " in value:
        return value.replace(REPLACEMENT, "—")
    return value.replace(REPLACEMENT, "–")


def product_title(doc: fitz.Document, filename: str) -> tuple[str, str]:
    first = [clean_text(line) for line in doc[0].get_text().splitlines()]
    first = [line for line in first if line and not line.lower().startswith("page ")]
    title = first[0] if first else Path(filename).stem.replace("_", " ")
    desc: list[str] = []
    for line in first[1:]:
        if line.casefold() in {"specifications", "specification"}:
            break
        desc.append(line)
    return title, clean_text(" ".join(desc))


def extract_pdf(pdf_path: Path) -> tuple[dict, list[dict], dict]:
    doc = fitz.open(pdf_path)
    title, overview = product_title(doc, pdf_path.name)
    product = {"Product Name": title, "Overview": overview}
    evidence: list[dict] = []
    if pdf_path.name.startswith("NVIDIA_"):
        product["Manufacturer"] = "NVIDIA (inferred from source filename)"
        evidence.append({
            "Product Name": title, "Spec Type": "Source metadata", "Attribute": "Manufacturer",
            "Value": product["Manufacturer"], "Raw Extracted Value": product["Manufacturer"],
            "Source File": pdf_path.name, "Page": 1, "Extraction": "Filename convention; verify",
        })
    if overview:
        evidence.append({
            "Product Name": title, "Spec Type": "Overview", "Attribute": "Overview",
            "Value": overview, "Raw Extracted Value": overview,
            "Source File": pdf_path.name, "Page": 1, "Extraction": "PDF text layer",
        })

    for page_no, page in enumerate(doc, 1):
        try:
            tables = page.find_tables().tables
        except Exception as exc:
            raise RuntimeError(f"Table detection failed: {pdf_path.name}, page {page_no}: {exc}") from exc
        for table in tables:
            rows = table.extract()
            if not rows or [clean_text(x) for x in (rows[0] or [])] != HEADER:
                continue
            for row in rows[1:]:
                if not row or len(row) < 3:
                    continue
                category, attribute, raw = (clean_text(row[i]) for i in range(3))
                if not attribute or not raw:
                    continue
                shown = display_value(raw, attribute)
                record = {
                    "Product Name": title, "Spec Type": category, "Attribute": attribute,
                    "Value": shown, "Raw Extracted Value": clean_text(raw),
                    "Source File": pdf_path.name, "Page": page_no,
                    "Extraction": "PyMuPDF table detection",
                }
                evidence.append(record)
                key = attribute
                if key in product:
                    # Keep all conflicting/repeated values visible in both the
                    # wide view and evidence ledger; never silently overwrite.
                    product[key] = f"{product[key]} | {shown}"
                else:
                    product[key] = shown
    if not any(e["Spec Type"] != "Overview" for e in evidence):
        raise ValueError(f"No structured specification table found in {pdf_path.name}")
    manifest = {"Product Name": title, "Source File": pdf_path.name, "PDF Pages": len(doc),
                "Extracted Values": sum(e["Spec Type"] not in {"Overview", "Source metadata"} for e in evidence)}
    doc.close()
    return product, evidence, manifest


def add_table(ws, name: str) -> None:
    if ws.max_row < 2 or ws.max_column < 1:
        return
    ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
    table = Table(displayName=name, ref=ref)
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False,
                                          showLastColumn=False, showRowStripes=True,
                                          showColumnStripes=False)
    ws.add_table(table)


def format_sheet(ws, widths: dict[str, int] | None = None) -> None:
    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = False
    for cell in ws[1]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = PatternFill("solid", fgColor="12314A")
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 30
    ws.auto_filter.ref = ws.dimensions
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        width = (widths or {}).get(letter, min(max(len(str(ws.cell(1, col).value or "")) + 3, 14), 34))
        ws.column_dimensions[letter].width = width
        for row in range(2, ws.max_row + 1):
            ws.cell(row, col).alignment = Alignment(vertical="top", wrap_text=True)


def build(input_dir: Path, output: Path) -> dict:
    files = sorted(input_dir.glob("*.pdf"), key=lambda p: p.name.casefold())
    if not files:
        raise FileNotFoundError(f"No PDF datasheets found in {input_dir}")
    products: list[dict] = []
    evidence: list[dict] = []
    manifest: list[dict] = []
    seen_titles: set[str] = set()
    for pdf in files:
        product, rows, source = extract_pdf(pdf)
        if product["Product Name"].casefold() in seen_titles:
            raise ValueError(f"Duplicate product title: {product['Product Name']}")
        seen_titles.add(product["Product Name"].casefold())
        products.append(product)
        evidence.extend(rows)
        manifest.append(source)

    fields = sorted({k for p in products for k in p if k not in {"Product Name", "Overview"}},
                    key=str.casefold)
    product_headers = ["Product Name", "Manufacturer", "Device Type", "Compute Platforms",
                       "Compute Module Families", "Lifecycle Status", "Memory", "Max AI Performance (TOPS)",
                       "Max FP4 AI Performance (TFLOPS)", "Power Envelope", "Min Operating Temp (device)",
                       "Max Operating Temp (device)", "Cooling", "Ethernet Ports", "PoE Port Count",
                       "Overview"]
    product_headers.extend(f for f in fields if f not in product_headers)
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append(product_headers)
    for p in products:
        ws.append([p.get(header, "") for header in product_headers])
    add_table(ws, "ProductsTable")
    format_sheet(ws, {"A": 34, "B": 22, "C": 22, "D": 24, "E": 28, "F": 18,
                      "G": 16, "H": 28, "I": 34, "J": 22, "P": 58})

    ev = wb.create_sheet("Evidence")
    ev_headers = ["Product Name", "Spec Type", "Attribute", "Value", "Raw Extracted Value",
                  "Source File", "Page", "Extraction"]
    ev.append(ev_headers)
    for row in evidence:
        ev.append([row.get(h, "") for h in ev_headers])
    add_table(ev, "EvidenceTable")
    format_sheet(ev, {"A": 34, "B": 20, "C": 38, "D": 62, "E": 62, "F": 52, "G": 10, "H": 30})

    mf = wb.create_sheet("Sources")
    mf_headers = ["Product Name", "Source File", "PDF Pages", "Extracted Values"]
    mf.append(mf_headers)
    for row in manifest:
        mf.append([row[h] for h in mf_headers])
    add_table(mf, "SourcesTable")
    format_sheet(mf, {"A": 36, "B": 58, "C": 14, "D": 20})

    notes = wb.create_sheet("Read Me")
    for row in [
        ["Rapidflare | NVIDIA Marketplace demo catalog"],
        ["Generated from local PDF text and detected tables. No LLM or external service is used."],
        ["Products", "One row per datasheet. Blank means not stated in that datasheet; it does not mean No."],
        ["Evidence", "One row per extracted value, including Overview. Use Source File + Page to verify each value."],
        ["Raw Extracted Value", "Original text-layer output. Replacement glyphs are retained here when a PDF font cannot be decoded."],
        ["Value", "Display value. Common undecodable dimension/range symbols may be repaired heuristically; verify against the PDF before making commitments."],
        ["Sources", "Input file manifest and extraction counts."],
        ["Comparisons", "TOPS/TFLOPS claims can use different precisions, sparsity, and operating modes. Compare only like-for-like values."],
        ["Important", "This is a demo catalog, not an engineering qualification or current availability check."],
    ]:
        notes.append(row)
    notes.column_dimensions["A"].width = 28
    notes.column_dimensions["B"].width = 112
    for cell in notes[1]:
        cell.font = Font(size=16, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="12314A")
    for row in notes.iter_rows(min_row=2):
        row[0].font = Font(bold=True, color="12314A")
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    notes.sheet_view.showGridLines = False
    notes.freeze_panes = "A2"
    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)
    return {"products": products, "evidence": evidence, "manifest": manifest,
            "product_headers": product_headers}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("input/datasheets"), help="Directory of PDF datasheets")
    parser.add_argument("--output", type=Path, default=Path("catalog/nvidia_marketplace_catalog.xlsx"))
    parser.add_argument("--json", type=Path, default=None, help="Optional JSON export for the interactive demo")
    parser.add_argument("--evidence-json", type=Path, default=None, help="Optional evidence export for the interactive demo")
    args = parser.parse_args()
    try:
        result = build(args.input, args.output)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result["products"], ensure_ascii=False, indent=2), encoding="utf-8")
    if args.evidence_json:
        args.evidence_json.parent.mkdir(parents=True, exist_ok=True)
        args.evidence_json.write_text(json.dumps(result["evidence"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {args.output}: {len(result['products'])} products, {len(result['evidence'])} evidence rows, {len(result['manifest'])} source PDFs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
