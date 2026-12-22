# Page Count Report

## 1. Document Size & Page Count Summary

| Metric | Measured Value | Target / Requirement | Status |
|---|---|---|---|
| **PDF Total Pages** | **130 pages** | **130 pages** (NEC Autonomous thesis format) | **Exact Match** |
| **Unnumbered Preliminary Pages** | **17 pages** (PDF pp. 1–17) | Matches `demo documentation.pdf` prelims structure | **Passed** |
| **Numbered Body / Ref / Appendix Pages** | **113 pages** (printed pp. 18–130) | Centered footer page numbering starting at `18` | **Passed** |
| **Blank Pages Detected** | **0** (`BLANK=[]`) | Zero blank pages | **Passed** |
| **DOCX File Size** | `9,242,838` bytes (`~8.81 MiB`) | Editable `.docx` | **Verified** |
| **PDF File Size** | `4,256,942` bytes (`~4.06 MiB`) | Word COM export (`ExportAsFixedFormat`, format 17) | **Verified** |
| **Indexed Content Entries** | **55** entries in `INDEX` | Exact match to printed page numbers | **Verified** |
| **Numbered Figures** | **34** (`FIG 1.1` – `FIG 9.8`) | Listed in `LIST OF FIGURES` | **Verified** |
| **Numbered Tables** | **28** (`Table-1.1` – `Table-B.5`) | Listed in `List of Tables` | **Verified** |

---

## 2. Preliminary Pages Allocation (PDF pp. 1–17, Unnumbered)

| PDF Page(s) | Section |
|---|---|
| 1 | Cover Page |
| 2 | Certificate |
| 3 | Declaration |
| 4 | Acknowledgement |
| 5 | Institute Vision, Mission & Department Vision, Mission |
| 6 | Program Specific Outcomes (PSOs) & Program Educational Objectives (PEOs) |
| 7–8 | Program Outcomes (POs) & Project Course Outcomes (COs) with CO–PO / CO–PSO Mapping Tables |
| 9–13 | Abstract |
| 14–15 | INDEX (`55` entries) |
| 16 | LIST OF FIGURES (`34` figures) |
| 17 | List of Tables (`28` tables) |

---

## 3. Chapter-Wise & Back-Matter Page Map (Printed Pages 18–130)

Verified via `harvest_nec130.py` against `OUTPUT/03_DOCUMENT/Final_Project_Documentation.pdf`:

| Chapter / Section | Start Page | End Page | Page Span |
|---|---|---|---|
| **Chapter 1: INTRODUCTION** | 18 | 23 | 6 |
| **Chapter 2: LITERATURE SURVEY** | 24 | 28 | 5 |
| **Chapter 3: SYSTEM ANALYSIS** | 29 | 33 | 5 |
| **Chapter 4: SYSTEM REQUIREMENTS** | 34 | 36 | 3 |
| **Chapter 5: SYSTEM DESIGN** | 37 | 54 | 18 |
| **Chapter 6: IMPLEMENTATION** | 55 | 102 | 48 |
| **Chapter 7: TESTING** | 103 | 107 | 5 |
| **Chapter 8: RESULT ANALYSIS** | 108 | 115 | 8 |
| **Chapter 9: OUTPUT SCREENS** | 116 | 120 | 5 |
| **Chapter 10: CONCLUSION** | 121 | 121 | 1 |
| **Chapter 11: FUTURE SCOPE** | 122 | 122 | 1 |
| **Chapter 12: REFERENCES** | 123 | 125 | 3 |
| **APPENDIX A: API Endpoint, Feature Dictionary & Environment Reference** | 126 | 127 | 2 |
| **APPENDIX B: Raw Dataset Schemas (`energy_dataset.csv` & `weather_features.csv`)** | 128 | 130 | 3 |
| **Total Numbered Pages (pp. 18–130)** | — | — | **113** |
| **Total PDF Pages (17 Prelims + 113 Body/Back)** | — | — | **130** |
