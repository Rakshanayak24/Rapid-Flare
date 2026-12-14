# NVIDIA Marketplace | Rapidflare pre-sales demo pack

**Audience:** Director of Applications Engineering and two Sales colleagues  
**Demo objective:** Show that product questions can be answered against the prospect's own catalog, with traceable source evidence, and that a customer can narrow products before emailing an applications engineer.

## The catalog

[Download the generated Excel catalog](../catalog/nvidia_marketplace_catalog.xlsx). It contains 20 products from the supplied 20 PDFs. **Products** is the one-row-per-product browse/filter view. **Evidence** provides a source PDF and page for every extracted value. **Sources** is the file manifest. **Read Me** documents caveats. Blank means “not stated,” not “No.”

## Customer workflows to demonstrate

1. Answer a distributor's “where is this spec?” question with a cited value and page.
2. Compare close module variants while keeping operating mode and performance basis visible.
3. Filter to products that meet memory, compute, power, camera, I/O, and environment needs.
4. Recommend a partner system for a concrete deployment and explain its fit and caveats.
5. Handle a question outside the datasheets honestly and route it to the right person.

## Five demo queries and evidence-backed answers

### 1. Direct spec lookup

**Ask:** “How much memory bandwidth does Jetson AGX Orin 64GB have, and what AI performance does its datasheet claim?”

**Answer:** It lists **204.8 GB/s** memory bandwidth and **up to 275 TOPS** AI performance. The overview identifies the AI figure as sparse INT8; the structured performance row says 275 TOPS. Keep the sparsity basis attached to that number. *(NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p. 1; Memory Bandwidth and Max AI Performance rows.)*

### 2. Product comparison

**Ask:** “Compare Jetson AGX Orin 32GB and 64GB for memory, compute, power, and form factor.”

**Answer:**

| | AGX Orin 32GB | AGX Orin 64GB |
|---|---:|---:|
| Memory | 32 GB LPDDR5 | 64 GB LPDDR5 |
| Max AI performance | 200 TOPS, sparse INT8 (overview) | 275 TOPS, sparse INT8 (overview) |
| Power envelope | 15–40 W; Super mode 15–60 W | 15–60 W |
| Form factor | 699-pin B2B (100×87 mm) | 699-pin B2B (100×87 mm) |

Both use Ampere and Jetson AGX Orin family. The 32GB PDF separately lists 200 TOPS in the overview and 241 TOPS in its Super-mode structured row; the 64GB overview says 275 sparse INT8 TOPS. Because modes/bases are not perfectly aligned across all rows, confirm the exact deployed mode and compare like-for-like before sizing. *(NVIDIA_Jetson_AGX_Orin_32GB_datasheet.pdf, p. 1; NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p. 1.)*

### 3. Requirements filter

**Ask:** “I need a Jetson module with at least 64 GB memory and at least 240 TOPS. What should I look at?”

**Answer:** The catalog points to **Jetson AGX Orin 64GB** (64 GB, 275 TOPS) and **Jetson AGX Orin Industrial** (64 GB, 248 TOPS). The industrial module lists an 85 °C module max TTP temperature and a 15–75 W envelope; the 64GB standard module lists 80 °C module max TTP and 15–60 W. These are datasheet maxima, not ambient operating ranges. Performance basis is not equally explicit for both SKUs, so validate workload and mode before making a final selection. *(NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p. 1; NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf, p. 1.)*

### 4. Use-case recommendation

**Ask:** “We need a fanless Jetson system for rail cameras: four GMSL2 inputs, multiple Ethernet ports, and PoE. What fits?”

**Answer:** **Vecow EAC-2100** is the strongest stated match in this set: fanless, four GMSL2 camera inputs, four Ethernet ports, two PoE ports, and the application domain is listed as railway. It uses Jetson Xavier NX and the file says the system is Active, but confirm current availability and lifecycle commitments for the configuration before quoting. Its source gives a 9–50 V input range and –20 to 65 °C device operating range (the latter depends on power mode). *(Vecow_EAC_2100_datasheet.pdf, pp. 1–2.)*

### 5. Out-of-catalog question

**Ask:** “What is the current distributor price, lead time, and warranty for EAC-2100?”

**Answer:** Those commercial terms are not present in the supplied product datasheets, so I can’t verify them from this catalog. I can identify the product specs and route a price, stock, and warranty request to Sales or the manufacturer. *(Not covered by the supplied 20 datasheets.)*

## Questions for Sales before the call

* Which product lines and target applications are most important to the prospect, and should the call focus on Jetson, IGX, partner systems, or all three?
* Are there specific customer questions, competitor objections, or high-volume distributor emails we should use as demo prompts?
* Is the main goal website self-service, internal Sales enablement, or a shared knowledge experience? What handoff should happen when the answer is missing?
* Do they expect only datasheet claims, or also current availability, pricing, lifecycle, compliance and approved configurations?
* Which performance basis and power/thermal assumptions does their Applications team want used when recommending products?
* Who will provide product updates and approve corrections after ingestion?

## Assumptions and demo guardrails

* The 20 files supplied are the intended source snapshot; no additional catalog, pricing, stock, warranty, or configuration database was supplied.
* The audience cares about repeat technical support questions and customer product selection, so the demo prioritizes traceable lookup, comparisons, filters, and a grounded recommendation.
* The Excel workbook is the source of truth. An actual hosted agent should receive both the Products and Evidence sheets, following `agent_prompt.md`.
* Some performance values use different units, precision, sparsity, and modes. The demo calls this out instead of producing an unqualified ranking.
* The PDF parser preserves raw extracted text and adds a readable symbol repair where the text layer substitutes a replacement glyph. Verify those values on the original cited page.
* Lifecycle and environmental fields are sparse. A blank does not establish that a product lacks a capability or is unavailable.

## Suggested live-call close

“What should your customer have been able to self-serve here, and when would you want the assistant to bring an applications engineer in? If you share a handful of real questions and the source documents your team trusts, we can tune the catalog fields and escalation path around how your team actually supports customers.”
