# Input Inventory

**Workspace Root:** `c:\Users\kkumm\OneDrive\Desktop\documentatio`
**Audit Date:** 2026-12-21
**Archive Preservation:** Original `mlprojectzip.zip` and all source files remain untouched.

## 1. Root-Level Files

| File / Folder | Format | Size (Bytes) | Modified | Purpose | Status / Usability |
|---|---|---:|---|---|---|
| `STUDENT DETAILS.txt` | TXT | 266 | 2026-12-21 | Student, guide, HOD, college, department, and academic year metadata | Usable (authoritative personal/institutional metadata) |
| `demo documentation.pdf` | PDF (127 pp.) | 3,911,228 | 2026-12-21 | College report formatting/template sample from Narasaraopeta Engineering College (unrelated Medicinal Plant / Brain Tumor projects) | Usable **strictly for institutional page template & NEC logo**; project content excluded |
| `mlprojectzip.zip` | ZIP (43 files) | 9,411,536 | 2026-12-21 | Compressed archive of the complete Flask web app, datasets, trained artifacts, and IEEE paper draft | Usable (verified byte-for-byte identical to `mlprojectzip/` — 43/43 files match SHA-256) |
| `mlnotebook/carbon_aware_pipeline_REVISED.ipynb` | IPYNB (64 cells) | 2,425,834 | 2026-11-22 | Complete ML research notebook (base pipeline + tuning + reviewer revision cells R1–R9 + camera-ready cells R10–R12) | Usable (identical SHA-256 to `mlprojectzip/carbon_aware_pipeline_1 (2).ipynb`) |
| `research paper/research paper.pdf` | PDF (6 pp.) | 418,375 | 2026-12-19 | Revised IEEE ICICNCT 2026 manuscript: *"The Real-Time Gap: Predicting Grid Carbon Intensity Using Real Generation-Mix and Forecast-Error Data for Carbon-Aware Computing"* | Usable (**authoritative final research paper**; newer build than `ieeetran_package (8).pdf`) |
| `projectphotos/` | Folder (10 PNGs) | 4,072,917 | 2026-12-16 to 2026-12-21 | Application UI screenshots | 8 usable, 1 duplicate, 1 partial/unusable crop (detailed below) |

## 2. Project Source Directory (`mlprojectzip/`)

| Relative Path | Format | Size (Bytes) | Purpose | Usability / Notes |
|---|---|---:|---|---|
| `app.py` | Python (975 lines) | 42,263 | Main Flask application factory (`create_app()`), routes, Auth, OAuth, ML inference, CSV evaluator, REST APIs | Usable (primary backend source) |
| `requirements.txt` | TXT | 203 | Python dependency specification (Flask, scikit-learn==1.8.0, pandas, numpy, joblib, gunicorn, etc.) | Usable |
| `.env` | ENV | 353 | Local environment configuration file | **Present — NOT read/exposed** per security/integrity rules |
| `.env.example` | ENV | 347 | Template environment variable names (`SECRET_KEY`, `PORT`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`) | Usable (safe template) |
| `caip.db` | SQLite 3 | 16,384 | Active application SQLite database (`users` table, 7 rows) | Usable (schema & row count inspected; credentials/PII not dumped) |
| `instance/test_np.db` | SQLite 3 | 0 | Empty leftover test database file | Obsolete / empty (0 bytes) |
| `carbon_aware_pipeline_1 (2).ipynb` | IPYNB | 2,425,834 | Duplicate copy of `mlnotebook/carbon_aware_pipeline_REVISED.ipynb` | Duplicate (identical SHA-256 `DAF6F286...06D892`) |
| `ieeetran_package (8).pdf` | PDF (6 pp.) | 422,332 | Slightly older IEEE manuscript build (2026-12-16) served directly by `app.py` `/about/paper` & `/about/download-paper` | Older version (SHA-256 `9DE392C6...7DA93` vs final `6AECF986...79B`) |
| `energy_dataset.csv` | CSV (35,064 × 29) | 6,273,009 | ENTSO-E / REE hourly Spanish electricity generation, load, day-ahead forecasts & prices (2015–2018) | Usable |
| `weather_features.csv` | CSV (178,396 × 17) | 19,918,887 | OpenWeather hourly meteorological observations across 5 Spanish cities (2015–2018) | Usable |
| `model_artifacts/model_artifacts/gb_regressor.pkl` | Joblib PKL | 85,430 | Serialized tuned `GradientBoostingRegressor` (100 trees, depth 2, lr 0.05) | Usable (verified live) |
| `model_artifacts/model_artifacts/rf_classifier.pkl` | Joblib PKL | 9,540,169 | Serialized `RandomForestClassifier` (200 trees, depth 10, min_leaf 5, sqrt) | Usable (verified live) |
| `model_artifacts/model_artifacts/scaler.pkl` | Joblib PKL | 1,583 | Serialized `StandardScaler` fit on 19 training features | Usable (verified live) |
| `model_artifacts/model_artifacts/feature_list.json` | JSON | 333 | Ordered list of 19 S1 model input features | Usable |
| `model_artifacts/model_artifacts/feature_importance.json` | JSON | 440 | Gradient Boosting feature split importances (S1) | Usable |
| `model_artifacts/model_artifacts/model_metrics.json` | JSON | 1,274 | Train/Val/Test RMSE, MAE, R² for 6 tuned regressors (S1) | Usable (minor RF rounding/seed diff vs NB noted) |
| `model_artifacts/model_artifacts/ablation_results.json` | JSON | 526 | S1 tuned GB ablation metrics (6 configurations) | Usable |
| `model_artifacts/model_artifacts/confusion_matrix.json` | JSON | 79 | Random Forest test confusion matrix (`[[2280,111],[124,2741]]`) | Usable |
| `model_artifacts/model_artifacts/roc_data.json` | JSON | 63,134 | ROC FPR/TPR/AUC curves for 4 classifiers + Persistence rule | Usable |
| `model_artifacts/model_artifacts/median_carbon_intensity.json` | JSON | 32 | Training median threshold (`276.4312131130331` gCO₂/kWh) | Usable |
| `model_artifacts/model_artifacts/paper_benchmarks.json` | JSON | 8,619 | Structured metadata, dataset audit, baselines, DM tests, S2 horizons (h=1..24), scheduling table, classification summary | Usable |
| `model_artifacts/model_artifacts/test_samples.csv` | CSV (5,256 × 22) | 1,297,924 | Held-out test partition with 19 features, `time`, `actual_ci`, `predicted_ci` | Usable |
| `static/css/style.css` | CSS | 36,079 | Authenticated application shell, panels, tables, responsive styles | Usable |
| `static/css/home.css` | CSS | 14,434 | Public landing page styling | Usable |
| `static/css/auth.css` | CSS | 15,037 | Sign-in / registration / Google setup styling | Usable |
| `templates/base.html` | HTML/Jinja2 (190 L) | 10,286 | Main authenticated shell with collapsible sidebar and topbar | Usable |
| `templates/auth_base.html` | HTML/Jinja2 (122 L) | 5,496 | Authentication pages base layout | Usable |
| `templates/home.html` | HTML/Jinja2 (351 L) | 16,742 | Public landing page with hero, forecast preview, KPI strip, modules, architecture, benchmarks | Usable |
| `templates/login.html` | HTML/Jinja2 (136 L) | 6,907 | Local + Google OAuth sign-in page | Usable |
| `templates/register.html` | HTML/Jinja2 (189 L) | 10,190 | User registration page | Usable |
| `templates/google_setup.html` | HTML/Jinja2 (55 L) | 3,227 | Google OAuth 2.0 setup instructions & Demo Google User entry | Usable |
| `templates/dashboard.html` | HTML/Jinja2 (407 L) | 18,179 | KPI cards, Live CSV Evaluator, CI distribution histogram, Low/High donut chart | Usable |
| `templates/predict.html` | HTML/Jinja2 (193 L) | 8,344 | 19-feature real-time prediction form with Low/High presets & result gauge | Usable |
| `templates/scheduler.html` | HTML/Jinja2 (390 L) | 16,465 | 24 h execution window forecast, contiguous-window Carbon Savings Calculator, Table VI benchmark | Usable |
| `templates/analytics.html` | HTML/Jinja2 (203 L) | 8,783 | Feature importance, ablation study, S2 horizon RMSE & research analytics | Usable |
| `templates/models.html` | HTML/Jinja2 (220 L) | 9,378 | 6-regressor comparison, RF confusion matrix, multi-model ROC curves | Usable |
| `templates/dataset.html` | HTML/Jinja2 (317 L) | 13,401 | Paginated test dataset explorer (20 rows/page) + CSV upload/evaluation | Usable |
| `templates/paper.html` | HTML/Jinja2 (91 L) | 5,568 | Dedicated embedded IEEE research paper reader | Usable |
| `templates/about.html` | HTML/Jinja2 (159 L) | 9,385 | Research methodology summary + embedded PDF viewer | Usable |
| `templates/404.html` | HTML/Jinja2 (9 L) | 472 | Custom 404/500 error page | Usable |
| `templates/page_shell.html` | HTML/Jinja2 (88 L) | 3,706 | Legacy prototype template (unreferenced by `app.py`) | Obsolete / unused |
| `__pycache__/` | PYC (2 files) | 121,546 | Compiled Python bytecode caches (3.11 and 3.14) | Generated cache |

## 3. Application Screenshots (`projectphotos/`)

| Filename | Resolution | Bytes | Mapped Page / Content | Status |
|---|---|---:|---|---|
| `Screenshot 2026-12-16 213822.png` | 712 × 850 | 121,737 | `/login/google` → `google_setup.html` (Google OAuth 2.0 setup screen) | **Usable** |
| `Screenshot 2026-12-21 095234.png` | 1861 × 820 | 808,498 | `/` → `home.html` (Public landing page hero & 24-h preview) | **Usable** (preferred) |
| `Screenshot 2026-12-21 095256.png` | 1792 × 811 | 745,346 | `/` → `home.html` (Near-duplicate capture of Home hero) | Duplicate (excluded) |
| `Screenshot 2026-12-21 095739.png` | 1315 × 67 | 11,769 | Partial topbar crop showing only "Dashboard" | **Unusable / accidental crop** (excluded) |
| `Screenshot 2026-12-21 095755.png` | 1806 × 823 | 412,819 | `/dashboard` → `dashboard.html` (KPI strip, CSV Evaluator, CI distribution, donut chart) | **Usable** |
| `Screenshot 2026-12-21 095836.png` | 1852 × 811 | 340,644 | `/predict` → `predict.html` (19-feature form & live inference result 336.2 gCO₂eq/kWh) | **Usable** |
| `Screenshot 2026-12-21 095933.png` | 1818 × 813 | 428,420 | `/scheduler` → `scheduler.html` (24-h execution window trend chart) | **Usable** |
| `Screenshot 2026-12-21 100021.png` | 1882 × 793 | 351,575 | `/analytics` → `analytics.html` (Top 10 feature importance & Table V ablation study) | **Usable** |
| `Screenshot 2026-12-21 100115.png` | 1870 × 789 | 345,953 | `/models` → `models.html` (RF confusion matrix & multi-model ROC curves) | **Usable** |
| `Screenshot 2026-12-21 100234.png` | 1816 × 790 | 506,156 | `/about` → `about.html` (Research methodology summary & IEEE paper card) | **Usable** |
