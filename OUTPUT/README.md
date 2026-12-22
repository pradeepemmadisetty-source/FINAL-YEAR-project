# Academic Project Documentation Package (`OUTPUT/`)

## 1. Project Identification
- **Project Title:** *The Real-Time Gap: Predicting Grid Carbon Intensity Using Real Generation-Mix and Forecast-Error Data for Carbon-Aware Computing*
- **Domain:** Machine Learning, Time-Series Forecasting, and Sustainable / Carbon-Aware Cloud Computing
- **Student:** EMMADISETTY KUMAR PRADEEP (`23471A05BL`)
- **Department & Institution:** Department of Computer Science and Engineering, Narasaraopeta Engineering College (Autonomous), Narasaraopet
- **Guide:** Miriyala Lavanya, M.Tech. (Assistant Professor)
- **Head of Department:** Dr. S. N. Tirumala Rao, M.Tech., Ph.D.
- **Academic Year:** 2026–2027
- **Final Status:** **COMPLETED WITH LIMITATIONS**

---

## 2. Detected Technology Stack
- **Machine Learning & Data Science:** Python 3.11, `scikit-learn` (`GradientBoostingRegressor`, `HistGradientBoostingRegressor`, `RandomForestRegressor`, `RandomForestClassifier`, `Ridge`, `Lasso`, `LinearRegression`, `DecisionTreeRegressor`), `numpy`, `pandas`, `scipy`, `joblib`
- **Web Application & Backend:** Flask, Authlib (Google OAuth 2.0), Werkzeug password hashing, Gunicorn (`wsgi.py`), SQLite (`caip.db`)
- **Frontend:** Jinja2 templates (`templates/`), HTML5, CSS3, JavaScript, interactive Chart.js / SVG visualizations

---

## 3. Input Resources Inspected
- `STUDENT DETAILS.txt`
- `mlprojectzip/` & `mlprojectzip.zip` (43/43 files verified byte-for-byte identical, including `app.py`, `caip.db`, `model_artifacts/`, `templates/`, `data/`)
- `mlnotebook/carbon_aware_pipeline_REVISED.ipynb` (verified identical SHA-256 to `mlprojectzip/carbon_aware_pipeline_1 (2).ipynb`)
- `research paper/research paper.pdf` (ICICNCT 2026, 19-Dec-2026, 6 pages, 29 IEEE references) & `mlprojectzip/ieeetran_package (8).pdf` (16-Dec-2026)
- `screenshots/` (8 unique clean screenshots selected; 1 duplicate and 1 partial crop excluded)
- `demo documentation.pdf` (Narasaraopeta Engineering College Autonomous thesis format reference)

---

## 4. Primary Deliverables & Counts
- **Final Word Document:** [`OUTPUT/03_DOCUMENT/Final_Project_Documentation.docx`](03_DOCUMENT/Final_Project_Documentation.docx) (`9,242,838` bytes)
- **Final PDF Document:** [`OUTPUT/03_DOCUMENT/Final_Project_Documentation.pdf`](03_DOCUMENT/Final_Project_Documentation.pdf) (`4,256,942` bytes)
- **Actual Page Count:** **130 pages** (`17` unnumbered preliminary pages + `113` numbered body, reference, and appendix pages `18–130`; `0` blank pages)
- **Index Entries:** `55` entries in `INDEX`
- **Numbered Figures:** `34` (`FIG 1.1` – `FIG 9.8`)
- **Numbered Tables:** `28` (`Table-1.1` – `Table-B.5`)
- **Custom Technical Diagrams:** `10` (`OUTPUT/02_ASSETS/DIAGRAMS/diag_01`–`diag_10`)
- **Empirical Charts:** `14` (`OUTPUT/02_ASSETS/CHARTS/chart_01`–`chart_14`)
- **Application Screenshots:** `8` (`OUTPUT/02_ASSETS/SCREENSHOTS/ss_01`–`ss_08`)
- **Verified IEEE References:** `29` (`OUTPUT/04_REFERENCES/REFERENCES.md`)

---

## 5. Verification Results & Limitations
- **Live ML & Flask Verification:** Executed via scratch-copy harness (`verify_live.py` -> `verified_metrics.json`):
  - `gb_regressor.pkl`: Test `RMSE=13.196`, `MAE=7.4162`, `R²=0.9549`; single inference `0.188 ms`, batch (`n=5,256`) `4.07 ms`.
  - `rf_classifier.pkl`: Accuracy `95.53%`, Precision `96.11%`, Recall `95.67%`, F1 `0.9589`, ROC-AUC `0.9906`, Confusion Matrix `[[2280, 111], [124, 2741]]`.
  - Flask endpoints verified across 35 registered routes (unauthenticated redirects/401s, authenticated `/api/predict`, `/api/predict_batch`, `/api/metrics`, `/api/ablation`, `/api/confusion-matrix`).
- **Remaining Limitations / Missing Information:**
  - `[PROJECT COORDINATOR NAME]` and `[DESIGNATION]` remain placeholders on the Certificate page because they were not provided in `STUDENT DETAILS.txt`.
  - 4 minor routes (`/login`, `/register`, `/paper`, `/profile`) had no supplied screenshots and are documented textually without fabricated images.
  - No pre-existing `pytest` suite existed in the workspace; all test cases reflect the executed scratch-copy verification harness.
  - Minor date/version differences between `research paper/research paper.pdf` and `mlprojectzip/ieeetran_package (8).pdf` are recorded in [`OUTPUT/01_ANALYSIS/MISSING_INFORMATION.md`](01_ANALYSIS/MISSING_INFORMATION.md).
