# Formatting Verification Report

## 1. Template Conformance (`demo documentation.pdf` — NEC Autonomous Format)

| Formatting Element | Specification | Verified Implementation | Status |
|---|---|---|---|
| **Paper Size** | A4 (`210 mm × 297 mm`) | A4 throughout `Final_Project_Documentation.docx` and `.pdf` | **Passed** |
| **Margins** | Left binding margin `1.25 in`, Top/Bottom/Right `1.0 in` | Applied uniformly across all sections | **Passed** |
| **Body Font** | Times New Roman, `12 pt`, Justified | Applied to all narrative paragraphs; line spacing `1.66` tuned for exact 130-page fit | **Passed** |
| **Code Listings** | Courier New (`9.2 pt`), `1.25` line spacing | Applied to verbatim `carbon_aware_pipeline_REVISED.ipynb`, `app.py`, and template excerpts in Ch. 6 | **Passed** |
| **Preliminary Pages** | Unnumbered (PDF pp. 1–17) | Section 1 (`prelims`) has no page footer; includes Cover, Certificate, Declaration, Acknowledgement, Vision/Mission, PSOs/PEOs/POs, COs, Abstract, INDEX, LIST OF FIGURES, List of Tables | **Passed** |
| **Chapter Page Numbering** | Centered bottom footer starting at `18` | Section 2 (`chapters`) starts numbering at `18` and runs sequentially through `130` | **Passed** |
| **Chapter Breaks** | Clean chapter starts without blank pages | Uses `paragraph_format.page_break_before = True`; `harvest_nec130.py` confirmed `BLANK=[]` (0 blank pages) | **Passed** |
| **Tables** | Classic black-bordered academic tables (`0.5 pt` borders, bold headers) | `28` numbered tables + `INDEX`, `LIST OF FIGURES`, `List of Tables`, CO–PO/PSO mapping tables | **Passed** |
| **Figures & Captions** | Centered images preserving original aspect ratios; numbered captions below | `34` figures (`FIG 1.1` – `FIG 9.8`) using verified diagrams, empirical charts, and clean UI screenshots | **Passed** |
| **Visual Inspection** | Rendered PDF pages checked for clipping, overlaps, and alignment | Inspected `p001.png`, `p002.png`, `p014.png`, `p016.png`, `p019.png`, `p065.png`, `p130.png` — clean typography, borders, and pagination | **Passed** |

---

## 2. Automated Verification Summary

- **PDF Export Method:** Microsoft Word COM (`ExportAsFixedFormat`, `WdExportFormat.wdExportFormatPDF = 17`) via `export_pdf.ps1`.
- **Automated Audit (`harvest_nec130.py`):**
  - `TOTAL=130`
  - `PRELIMS=17`
  - `BLANK=[]`
  - `FIGS=34`
  - `TBLS=28`
  - Exact page numbers synchronized across `INDEX` (`55` entries), `LIST OF FIGURES` (`34` entries), and `List of Tables` (`28` entries) using `nec130_pagemap.json`.
