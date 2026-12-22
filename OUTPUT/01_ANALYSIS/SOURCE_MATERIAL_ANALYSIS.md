# Source Material Analysis

## 1. Research Paper Analysis (`research paper/research paper.pdf`)

- **Title:** *The Real-Time Gap: Predicting Grid Carbon Intensity Using Real Generation-Mix and Forecast-Error Data for Carbon-Aware Computing*
- **Venue:** *2026 2nd International Conference on Intelligent Communication Networks and Computational Techniques (ICICNCT)* (IEEE copyright notice `979-8-3195-1130-0/26/$31.00 ©2026 IEEE`)
- **Authors:** M. Jhansi Lakshmi, Emmadisetty Kumar Pradeep, Velpula Harish, Dr. Chunduri Madhurya, Geeta Mahadeo Ambildhuke, M. Lavanya, M. Vineela Rani
- **Length:** 6 pages, IEEE double-column format, 29 references, 3 figures, 6 tables, 3 numbered equations.
- **Comparison with Bundled Draft (`mlprojectzip/ieeetran_package (8).pdf`):**
  - `research paper/research paper.pdf` (19 Dec 2026) is the newer, finalized build: refined column layout, separated Eq. (2) (optimal start hour) and Eq. (3) (carbon emitted), cleaner table formatting, and tightened prose in Section IV-F/G.
  - `ieeetran_package (8).pdf` (16 Dec 2026) is an earlier build bundled inside `mlprojectzip/` and served by `app.py` `/about/paper` and `/about/download-paper`.
- **Key Empirical Findings Verified:**
  - **Bottom-up Target (Eq. 1):** Generation-weighted average lifecycle carbon intensity using IPCC AR5 WG3 Annex III median factors (with sensitivity tests: excluding pumped-storage consumption gives Spearman `ρ = 0.998`, 1.9% test label flips; ±20% random perturbation across 50 draws gives mean `ρ = 0.999`, 1.8% flips, boosting saving range `10.7%–11.1%`).
  - **Setting S1 (1-hour-lag nowcast):** Tuned Gradient Boosting RMSE `13.20` (`R² = 0.9549`, gap `0.012`) beats Persistence (`13.45`, `R² = 0.9531`) by only `1.9%` (block-bootstrap `ΔRMSE = −0.25`, 95% CI `[−0.35, −0.15]`, Diebold–Mariano `−4.50`, `p < 0.001`). RF (`+1.12`) and Linear (`+1.73`) are significantly worse than persistence.
  - **Feature Importance & Ablation (S1):** `99.86%` of GB split importance lies in `carbon_lag_1h`; remaining 3 non-zero features are `hour_cos` (0.06%), `wind_forecast_error` (0.05%), and `hour_sin` (0.03%). Removing lag/rolling drops `R²` from `0.955` to `0.075` (`RMSE 59.74`).
  - **Setting S2 (strictly causal `h = 1..24`):** Advantage over persistence grows from `~6%` at `h = 1` (`12.63` vs `13.45` gCO₂/kWh) to `39%` (GB, `36.72`) and `49%` (Ridge, `30.73`) vs `60.39` persistence at `h = 24`. Per-horizon re-tuning lowers GB RMSE to `24.5` at `6 h` and `33.3` at `24 h` (GB beats Ridge at `h = 2–8`, indistinguishable `h = 9–17`, Ridge better `h = 18–24`).
  - **Classification:** Random Forest achieves AUC `0.9906` / Accuracy `95.53%` (CM `[[2280,111],[124,2741]]`), vs Persistence rule AUC `0.9881` / Accuracy `95.30%`.
  - **Scheduling (d = 2 h, 1 kW, w = 24 h):** Run-now emits ~`521 gCO₂`; Oracle saves `14.8%`; GB S2 saves `10.9%` (73.9% of oracle, delay `9.3 h`); Ridge S2 saves `11.5%` (77.8% of oracle, delay `10.7 h`); Horizon-tuned GB saves `12.0%` (81% of oracle); Seasonal naive `3.5%`; Historical 7-day profile `2.7%`; zero deadline violations by construction.

## 2. Jupyter Notebook Analysis (`mlnotebook/carbon_aware_pipeline_REVISED.ipynb`)

- **Total Cells:** 64 (code + markdown), identical SHA-256 to `mlprojectzip/carbon_aware_pipeline_1 (2).ipynb`.
- **Cells 00–31 (Base Pipeline):** Colab mount, dataset load, EDA, missing-value chart, preprocessing, bottom-up CI formula, 19-feature engineering, chronological 70/15/15 split (`24,528 / 5,256 / 5,256`), correlation heatmap, quick RF feature selection, untuned 6-model benchmark (RF best untuned: RMSE `13.308`, R² `0.954`), RF ablation study, ROC/AUC & confusion matrix for 4 classifiers.
- **Cells 32–49 (Hyperparameter Tuning & Stability):** `RandomizedSearchCV` with 3-fold `TimeSeriesSplit` on training split only. Tuned GB (`n_estimators=100, max_depth=2, learning_rate=0.05, subsample=1.0`) achieved best Test RMSE `13.1960` and lowest Train–Test R² gap (`0.0121`), while tuned RF overfit (`Train R²=0.9874, Test R²=0.9450, gap=0.0424`). Also includes residual correlation heatmap, GB feature importance, reduced 4-feature ablation (identical `13.1960 / 0.9549`), and 5-fold expanding-window CV (`RMSE 15.0028 ± 1.0648, R² 0.9635 ± 0.0082`).
- **Cells 50–63 (Reviewer Revisions R1–R12):** Data audit, baselines + block bootstrap + Diebold–Mariano, 5-block rolling-origin validation, strictly causal `h = 1..24` forecasting, scheduling simulator, persistence classifier rule, emission-factor sensitivity, tuned GB ablation, export scripts, leakage audit + per-source (`HistGradientBoostingRegressor`) baseline, and camera-ready figure scripts. **Important note:** Cells 51–63 have no saved inline execution outputs in the `.ipynb` file; their published outcomes are documented via `research paper.pdf` and `paper_benchmarks.json`.

## 3. Web Application Source Analysis (`mlprojectzip/app.py` & Templates)

- **Architecture:** Single-file Flask application factory (`create_app()`, 975 lines) loading ML artifacts once at module import time (`gb_regressor.pkl`, `rf_classifier.pkl`, `scaler.pkl`, plus 8 JSON files and `test_samples.csv`).
- **Database Layer:** Flask-SQLAlchemy ORM with SQLite (`caip.db`), single `users` table (`11` columns, `7` rows), `NullPool` connection policy, safe runtime `ALTER TABLE` migration for Google OAuth columns (`google_id`, `avatar_url`, `auth_provider`).
- **Security Controls:** Password hashing (`werkzeug.security`), Flask-Login session auth, `login_required` decorators on protected pages & APIs, JSON `401` unauthorized handler for `/api/*`, OAuth `state` CSRF token verification, open-redirect check (`startswith("/") and not startswith("//")`), finite-float validation on numeric inputs, NaN/Inf JSON sanitization (`_sanitize_json_records`).
- **Key Routes & Modules:**
  - Public: `/` & `/home` (landing page), `/login`, `/register`, `/login/google`, `/login/google/callback`, `/login/google/demo`, `/paper`, `/about/paper`, `/about/download-paper`.
  - Authenticated UI: `/dashboard`, `/predict`, `/scheduler`, `/analytics`, `/models`, `/dataset`, `/about`, `/logout`.
  - Authenticated REST & CSV APIs: `POST /api/predict`, `POST /api/predict_batch`, `GET /api/metrics`, `GET /api/feature-importance`, `GET /api/ablation`, `GET /api/confusion-matrix`, `GET /api/roc`, `GET /api/benchmarks`, `POST /api/dataset/evaluate`, `GET /api/dataset/sample/<sample_type>`, `GET /api/dataset/download/<eval_id>`, `GET /api/dataset/template`, `GET /api/auth/me`, `POST /api/auth/logout`.
  - Public Auth JSON APIs: `POST /api/auth/register`, `POST /api/auth/login`.
- **Note on Legacy / Unused Files:** `templates/page_shell.html` is unreferenced in `app.py`; `instance/test_np.db` is a 0-byte leftover file.

## 4. Institutional Template Analysis (`demo documentation.pdf`)

- **Source Institution:** Narasaraopeta Engineering College (Autonomous), Narasaraopet — Dept. of Computer Science and Engineering.
- **Usable Structural Elements:** Cover Page layout, Certificate layout, Declaration, Acknowledgement, Institute Vision & Mission, Department Vision & Mission, Program Specific Outcomes (PSOs 1–3), Program Educational Objectives (PEOs 1–4), Program Outcomes (POs 1–12), Course Outcomes (CO421.1–CO421.6), CO–PO Mapping structure, Abstract, Index / TOC, List of Figures, List of Tables, Chapter organization (1–12 including Output Screens, Result Analysis, Testing).
- **Extracted Visual Asset:** High-resolution official NEC banner logo (`1805 × 307` px) from page 5 for Cover/Certificate/Institutional pages.
- **Excluded Content:** All text/figures/tables relating to "Venation-Aware Multi-Modal Deep Learning for Medicinal Plant Species Recognition" and "Brain Tumor in MRI Scans".
