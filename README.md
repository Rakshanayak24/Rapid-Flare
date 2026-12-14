# NVIDIA Marketplace pre-sales demo

A small, reviewable PDF-to-catalog pipeline and a prospect-facing product finder built from the 20 datasheets supplied with the take-home. The catalog is deterministic: there are no model calls, hidden enrichment calls, or network dependencies in ingestion.

## Run it

Python 3.10+ is recommended. From the repository root:

```powershell
py -m pip install -r requirements.txt
# Unzip fde-datasheets.zip so the PDFs are in input/datasheets/
py pipeline.py --input input/datasheets --output catalog/nvidia_marketplace_catalog.xlsx --json demo/products.json
py -m http.server 8000
```

Open `http://localhost:8000/demo/`. The workbook is also committed at [catalog/nvidia_marketplace_catalog.xlsx](catalog/nvidia_marketplace_catalog.xlsx). The source PDFs are not included; the input directory is ignored by Git. Supply any directory of PDFs with the same three-column text-table structure to rerun ingestion.

## Workflow

```mermaid
flowchart LR
  A[20 source PDFs] --> B[PyMuPDF text and table extraction]
  B --> C[Deterministic cleanup and filename metadata]
  C --> D[Evidence ledger: value + source file + page]
  C --> E[Products: one wide row per product]
  D --> F[Excel workbook]
  E --> F
  E --> G[JSON export]
  G --> H[Local product finder and comparison demo]
  F --> I[Attach Products + Evidence to the agent]
```

## Catalog design

The workbook has four sheets:

* **Products**: one product per row; frequently used fit/compare fields are promoted near the front, followed by the other attributes found in the source set. Missing values are blank and mean “not stated in this source,” never “No.” Values stay as readable strings with their original units and qualifiers.
* **Evidence**: one value per row, with the product, spec type, attribute, display value, raw text-layer value, source PDF, page, and extraction method. This long form is the provenance and audit layer; use it to ground every answer.
* **Sources**: input manifest, page count, and extracted value count per PDF.
* **Read Me**: interpretation and known caveats.

The wide sheet is convenient for filtering and side-by-side review; the long sheet handles sparse and evolving attributes without making a single enormous, mostly empty catalog the only representation. There is no forced conversion of units or performance units. The manufacturer on NVIDIA-branded PDFs is inferred from the filename convention and explicitly labeled as inferred in the workbook. Product specs themselves are extracted from tables.

## Extraction method and limits

`pipeline.py` uses PyMuPDF table detection and accepts only tables headed `Spec type | Attribute | Value`; openpyxl writes the workbook. It does not call an LLM. A conservative display cleanup repairs common undecodable range and dimension glyphs, while the Evidence sheet retains the raw extracted string beside the cleaned value. Review the original PDF before using repaired values in an engineering decision.

The supplied set has consistently tagged, text-based tables. A different layout could break table detection or the strict header check; scanned pages, merged cells, rotated tables, columns laid out as prose, changed header labels, and multi-SKU comparison tables need OCR or a layout-specific parser. A production pipeline should report per-file/page extraction coverage, flag low-confidence or unparsed content for human review, and never silently treat missing fields as negative claims. The current run fails if a PDF has no recognized specification table.

An LLM could help propose field mappings and summarize unstructured prose, but it should produce candidates for review rather than becoming the source of truth. Keep extracted evidence, normalized values, confidence, and human corrections separately auditable. For scale: identify document templates, route by layout, parse common templates with deterministic adapters, use OCR for image PDFs, use model-assisted mapping only on exceptions, and gate catalog publication on schema validation and review of low-confidence deltas.

## Review findings

* The catalog contains 20 products and 501 value/provenance rows, including 15 explicitly labeled filename-derived NVIDIA manufacturer records. Many attributes are genuinely sparse because SoMs, kits, and complete partner systems have different specs.
* Several products state multiple operating modes in separate attributes. Preserve those separately; a single “max” field can hide the baseline mode.
* AI performance values are not directly comparable unless precision, sparsity, and mode match. TOPS and FP4 TFLOPS are deliberately kept separate.
* Module and system temperatures describe different products and conditions; do not assume ambient operating range equals module junction/thermal-throttle temperature.
* The corpus mixes active and EOL labels, and lifecycle coverage is incomplete. Confirm current availability with Sales/manufacturer before recommending a purchase.
* The raw PDF text layer contains replacement glyphs for some symbols. The cleaned display field repairs common ranges/dimensions heuristically; its raw counterpart is retained for review. A stronger production version would preserve cell coordinates and a rendered page crop for each extracted value.

## Demo assets

* `demo/demo_pack.md` — prospect context, five evidence-backed demo questions, answers, assumptions, and Sales discovery questions.
* `demo/agent_prompt.md` — ready-to-paste behavior instructions for a platform agent; attach the workbook, especially Products and Evidence.
* `demo/index.html` — local, no-backend product finder with filtering, compare, and question-led presentation.
* `demo/loom_scripts.md` — timed outlines and narration for the two requested recordings.

The browser experience is a deterministic product discovery prototype, not a generative model. The agent prompt and evidence ledger show how to connect a hosted assistant while preserving citations and unit-aware behavior. No hosted agent or Loom recording can be created without the relevant service access; the assets are ready for the Sales dry run.
