# Loom recording scripts

These are paced outlines for the two requested ~5-minute videos. Keep the generated catalog open in Excel and `demo/index.html` open in a browser. Mention that the browser demo is a deterministic prototype and show the cited workbook evidence; do not imply a hosted LLM or external system was connected.

## Loom 1 — internal solution walkthrough (~5 min)

**0:00–0:30 | Goal**  
“I built a repeatable path from the 20 supplied PDFs to a catalog an agent can answer from. The pipeline has no LLM calls. The goal was not just to extract values, but to keep each value verifiable back to a PDF page.”

**0:30–1:25 | Pipeline**  
Show `pipeline.py` and README workflow. Explain PyMuPDF detects the repeated `Spec type / Attribute / Value` tables; openpyxl writes Excel. It captures the overview and tags NVIDIA manufacturer based on filename convention, explicitly marked as inferred. Show command to rerun.

**1:25–2:20 | Catalog structure**  
Open Products and Evidence. Explain one product per wide row for filtering, one evidence row per value with source file and page for grounding, plus Sources/Read Me. Show a value and its source. There are 20 product rows and 501 evidence rows, including 15 manufacturer values inferred from NVIDIA-branded filenames and labeled as such.

**2:20–3:10 | Demo behavior**  
Open the product finder. Search a product and compare candidates. Then show `agent_prompt.md`: citations, explicit unknowns, product type, units/mode discipline, and no claim that blank equals no.

**3:10–4:10 | What fell short**  
“This batch is unusually consistent and text-based. The table parser will miss scans, changed headers, merged layouts, or specs embedded only in images/prose. Some symbols are not mapped in the PDF text layer, so I preserve the raw string beside a cautious display repair. Some performance figures and lifecycle details are incomplete or not comparable.”

**4:10–5:00 | What to automate next**  
“For a production flow, fingerprint layouts, route documents to deterministic adapters, OCR scanned pages, retain cell coordinates/page crops, validate schema and units, and queue low-confidence changes for human approval. Use a model only to suggest mappings or summarize exceptions; keep accepted values and their evidence auditable.”

## Loom 2 — simulated prospect demo (~5 min)

**0:00–0:35 | Opening**  
“You mentioned your applications engineers answer the same fit and spec questions repeatedly, while customers email instead of choosing online. I’ll show how a product finder can answer from your own product documents and show where each answer came from.”

**0:35–1:20 | Find a spec**  
Ask the 64GB Orin memory-bandwidth question. Show the answer and cite the PDF page. Explain that citation helps a customer or engineer verify the source quickly.

**1:20–2:15 | Compare variants**  
Compare AGX Orin 32GB vs 64GB. Point out memory, power, mode, form factor. Explicitly call out that sparse INT8 and Super-mode figures need like-for-like interpretation.

**2:15–3:05 | Narrow a fit**  
Use the 64GB / 240 TOPS filter. Show the standard and industrial AGX Orin options, thermal and power differences, and ask which deployment conditions matter.

**3:05–4:00 | Partner system use case**  
Use the railway camera question. Surface Vecow EAC-2100's four GMSL2 inputs, four Ethernet ports, two PoE ports, fanless design, and cite pp. 1–2. Mention its stated lifecycle and ask them to confirm current configuration availability.

**4:00–4:35 | Show honest boundary**  
Ask price/lead time/warranty. The assistant says the datasheets do not contain those details and routes the question to Sales. “That keeps the support answer useful without making up a commercial promise.”

**4:35–5:00 | Close**  
“This is the experience on the product data you supplied. The next step is to tune it with real distributor questions, decide what should be self-serve versus handed to an engineer, and confirm what non-datasheet systems you want connected.”
