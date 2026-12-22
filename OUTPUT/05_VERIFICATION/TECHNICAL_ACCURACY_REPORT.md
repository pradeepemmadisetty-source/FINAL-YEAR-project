# Technical Accuracy Report

**Audit Method:** Direct cross-verification against `app.py`, `caip.db`, `requirements.txt`, `energy_dataset.csv`, `weather_features.csv`, `test_samples.csv`, serialized `.pkl` models, 8 JSON artifacts, `carbon_aware_pipeline_REVISED.ipynb`, and `research paper/research paper.pdf`.

## 1. Machine Learning & Experimental Verification

| Metric / Claim | Reported Value | Independently Verified Value | Match? |
|---|---|---|---|
| `gb_regressor.pkl` Test RMSE / MAE / R² (n=5,256) | `13.20 / 7.42 / 0.9549` | `13.1960 / 7.4162 / 0.9549` | **EXACT** |
| `rf_classifier.pkl` Accuracy / Prec / Rec / F1 / AUC | `95.53% / 96.11% / 95.67% / 0.959 / 0.9906` | `95.53% / 96.11% / 95.67% / 0.9589 / 0.9906` | **EXACT** |
| RF Confusion Matrix | `[[2280, 111], [124, 2741]]` | `[[2280, 111], [124, 2741]]` | **EXACT** |
| Persistence Baseline (`c[t-1]`) RMSE / R² | `13.45 / 0.9531` | `13.4519 / 0.9531` | **EXACT** |
| Seasonal Naive Baseline (`c[t-24]`) RMSE / R² | `60.39 / 0.0552` | `60.3858 / 0.0552` | **EXACT** |
| 24 h Moving Avg Baseline RMSE / R² | `39.07 / 0.6045` | `39.0682 / 0.6045` | **EXACT** |
| Training Median Split Threshold | `276.43 gCO₂/kWh` | `276.4312131130331` | **EXACT** |
| GB Single Inference CPU Latency | `0.15 ms` (Colab paper) | `0.188 ms` (local Windows CPU) | **CONSISTENT** |
| `POST /api/predict` on row 0 vs UI screenshot | `336.2 gCO₂eq/kWh, 6.7%, High-carbon` | `336.19, 6.7%, High-carbon` | **EXACT** |
| Energy Dataset Raw Dimensions & Nulls | `35,064 × 29`, load `0.103%` | `35,064 × 29`, load 36 nulls (`0.103%`) | **EXACT** |
| Weather Dataset Dimensions & Dups | `178,396`, `3,076` dups | `178,396 × 17`, `3,076` dups | **EXACT** |

## 2. Software Architecture & Integrity Checks

- **Archive Integrity:** `mlprojectzip.zip` matches `mlprojectzip/` byte-for-byte (**43/43 files**, 0 diffs).
- **Registered Flask Routes:** **35** routes enumerated dynamically via `url_map.iter_rules()` and documented in Appendix C.
- **Database Schema:** `caip.db` inspected read-only (`users` table, 11 columns, 7 rows: 1 local, 1 google, 5 NULL `auth_provider`); zero credentials/hashes printed.
- **Secrets Check:** `.env` never read or exposed; `.env.example` contains only placeholder empty keys (`GOOGLE_CLIENT_ID=`, `GOOGLE_CLIENT_SECRET=`).
- **Original Files Preserved:** All live Flask & sklearn checks executed on a temporary scratch copy.

## 3. Documented Discrepancies (Transparently Disclosed in Report)

1. Tuned Random Forest S1 metrics differ slightly between notebook Cell 34 (`Test RMSE 14.5718, R² 0.9450`) and `model_metrics.json` (`14.5878, 0.9449`).
2. Notebook Cells 51–63 (R1–R12) contain no saved inline execution outputs; S2/scheduling values sourced from `research paper.pdf` and `paper_benchmarks.json`.
3. `app.py` serves `ieeetran_package (8).pdf` (16-Dec-2026) instead of `research paper/research paper.pdf` (19-Dec-2026).
4. Notebook Cell 60 mentions `FESCIS 2026` whereas both IEEE PDFs cite `ICICNCT 2026`.
5. Deployed `/scheduler` previews **S1** on `TEST_SAMPLES.head(24)`, clearly distinguished from the paper's offline **S2** causal scheduling study.
6. Notebook Cell 08 uses `interpolate(limit=6)` for both generation and load (vs. paper text stating 8 h for load).
