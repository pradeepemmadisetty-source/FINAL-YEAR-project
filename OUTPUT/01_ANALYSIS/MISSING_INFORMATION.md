# Missing Information & Discrepancy Register

## 1. Missing Personal / Institutional Metadata (Placeholders Used)

From `STUDENT DETAILS.txt` and `demo documentation.pdf`, most required fields are present. The following items are **not explicitly specified** in `STUDENT DETAILS.txt`:

| Field | Status | Handling in Report |
|---|---|---|
| Project Coordinator Name & Designation | Missing in `STUDENT DETAILS.txt` (`demo documentation.pdf` shows Dr. Sireesha Moturi from an unrelated older student's report — NOT copied) | Placeholder: `[PROJECT COORDINATOR NAME, DESIGNATION]` |
| External Examiner Name | Expected blank for evaluation signing | Left blank as signature line |
| Submission Date / Month-Year | Not specified | Placeholder: `[MONTH YEAR]` / Academic Year `2026–2027` |
| Registration / Exam Code | Not specified beyond Roll No. `23471A05BL` | Roll Number `23471A05BL` used verbatim |
| Chairman & Principal Verification | Listed in `demo documentation.pdf` (`Sri M. V. Koteswara Rao, B.Sc.`, `Dr. S. Venkateswarlu, Ph.D.`) | Included **with verification note** referencing `demo documentation.pdf`; user should confirm current officeholders before binding |
| College Name Spelling | `STUDENT DETAILS.txt`: `Narasaraopet Engineering College`; `demo documentation.pdf` official letterhead/logo: `NARASARAOPETA ENGINEERING COLLEGE (AUTONOMOUS)` | Official letterhead/logo spelling used on Cover/Certificate; noted here |
| Student Team vs. Solo | `STUDENT DETAILS.txt` lists 1 student (`EMMADISETTY KUMAR PRADEEP`, `23471A05BL`) | Report written in singular/author-accurate form (not copied plural "team" from demo PDF) |
| Live Google OAuth Credentials | `.env` exists locally (values intentionally uninspected for security) | Documented via `.env.example` variable names only; no secrets disclosed |
| Git Repository / CI / Deployment URL | Absent from workspace | Explicitly stated that system runs locally (`localhost:5000`); no cloud deployment claimed |

## 2. Technical & Documentary Discrepancies Identified

| # | Area | Source A | Source B | Resolution / Authoritative Choice |
|---|---|---|---|---|
| D1 | **Conference Venue Name** | `research paper.pdf` & `ieeetran_package (8).pdf` headers: *2026 2nd International Conference on Intelligent Communication Networks and Computational Techniques (ICICNCT)* | `carbon_aware_pipeline_REVISED.ipynb` Cell 60 markdown: *CAMERA-READY ADDITIONS (FESCIS 2026 review remarks)* | Report cites **ICICNCT 2026** as printed on the authoritative final PDF manuscript and transparently notes the FESCIS 2026 comment in the notebook. |
| D2 | **Two IEEE Paper PDFs** | `research paper/research paper.pdf` (2026-12-19, 418,375 B, Eqs. 1–3 numbered cleanly) | `mlprojectzip/ieeetran_package (8).pdf` (2026-12-16, 422,332 B, Eqs. 1–2 combined, served by `app.py`) | Final manuscript `research paper/research paper.pdf` treated as authoritative; `app.py` serves the slightly older bundled PDF (logged as an improvement item). |
| D3 | **Random Forest Tuned Metrics (S1)** | Notebook Cell 34 output: Train `R²=0.9874` (`RMSE=9.3542`), Val `R²=0.9609` (`RMSE=17.0091`), Test `R²=0.9450` (`RMSE=14.5718`, `MAE=9.0977`), Gap `0.0424` | `model_metrics.json` & Paper Table III: Train `R²=0.9875` (`RMSE=9.3490`), Val `R²=0.9607` (`RMSE=17.0545`), Test `R²=0.9449` (`RMSE=14.5878`, `MAE=9.1112`), Gap `0.0426` (`0.043`) | All other 5 models match identically to 4 decimals. Minor RF variance (~0.016 RMSE) reported honestly as parallel-execution/re-run artifact difference; `model_metrics.json` / Table III used as primary table values with footnote. |
| D4 | **Notebook Revision Cell Outputs** | Cells 01–49 contain saved execution outputs inside `.ipynb` | Cells 51–63 (R1–R12: baselines, DM test, rolling-origin, S2 causal, scheduling, sensitivity, camera-ready figs) have `outputs: []` | Results from R1–R12 are sourced from `research paper.pdf` and `paper_benchmarks.json`, explicitly noting the `.ipynb` cells lack saved inline outputs. |
| D5 | **Interpolation Limit for Load** | Paper Section III-A: *"gaps (at most 8 h, in 36 load values; at most 6 h for generation) are linearly interpolated with forward/backward fill"* | Notebook Cell 08: uses `interpolate(limit=6).ffill().bfill()` on **both** generation and load columns | Both documented accurately; note that `ffill().bfill()` fills any remaining positions beyond index 6. |
| D6 | **Raw Start Date Label** | Paper Table II: *"Raw period (UTC): Dec 2014 – Dec 2018"* | `energy_dataset.csv` first row: `2015-01-01 00:00:00+01:00` (= `2014-12-31 23:00:00+00:00` UTC) | Consistent! Converting CET (`+01:00`) to UTC shifts the first timestamp back 1 hour into 31 Dec 2014. |
| D7 | **Scheduler S1 Demo vs S2 Paper** | Paper Table VI: strictly causal S2 forecasts over 5,233 arrivals (10.9%–11.5% reduction vs run-now) | Web app `/scheduler`: evaluates single S1 `gb_regressor.pkl` over `TEST_SAMPLES.head(24)` and compares best vs. peak window | Clearly distinguished in Chapters 5, 6, 7, and 9 so interactive web calculator is never confused with the S2 research experiment. |
| D8 | **Test Suite Absence** | No `pytest`/`unittest` suite supplied in workspace | Verification performed independently via non-destructive Flask test client & scikit-learn artifact evaluation in scratch copy | Chapter 8 transparently reports **only** tests executed during this QA audit and distinguishes them from absent CI/automated test suites. |
| D9 | **Non-Project Demo PDF Leftovers** | `demo documentation.pdf` has Medicinal Plant Recognition on Cover/Abstract/Ch. 1–2 AND Brain Tumor MRI remnants in List of Figures/CO table | Actual project is Grid Carbon Intensity / Carbon-Aware Computing | Zero unrelated content imported from `demo documentation.pdf`; only NEC institutional template pages (Vision/Mission, PEO/PO/PSO, CO headings) and NEC logo adapted cleanly. |
| D10 | **Missing / Duplicate Screenshot** | `Screenshot 2026-12-21 095739.png` is 1315×67 px (partial header crop); `095256.png` duplicates `095234.png` | Remaining 8 screenshots cleanly cover Home, Google Setup, Dashboard, Predict, Scheduler, Analytics, Models, About | Only the 8 clean, unique screenshots are embedded; `login.html`, `register.html`, `dataset.html`, and `paper.html` have no supplied screenshots (explicitly noted). |
