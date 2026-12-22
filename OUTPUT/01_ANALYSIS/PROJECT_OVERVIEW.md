# Project Overview

## 1. Project Identification

- **Full Academic Title:** *The Real-Time Gap: Predicting Grid Carbon Intensity Using Real Generation-Mix and Forecast-Error Data for Carbon-Aware Computing*
- **Deployed Platform Name:** Carbon-Aware Intelligence Platform (CAIP)
- **Domain:** Sustainable Computing / Green IT, Applied Machine Learning, Time-Series Forecasting, Smart Grid Analytics, Full-Stack Web Engineering
- **Student:** Emmadisetty Kumar Pradeep (Roll No.: `23471A05BL`)
- **Project Guide:** Miriyala Lavanya, M.Tech., Assistant Professor, Dept. of CSE
- **Head of Department:** Dr. S. N. Tirumala Rao, M.Tech., Ph.D., Professor & HOD, Dept. of CSE
- **Institution:** Narasaraopeta Engineering College (Autonomous), Narasaraopet, Andhra Pradesh — 522601
- **Academic Year:** 2026–2027
- **Associated Publication:** *2026 2nd International Conference on Intelligent Communication Networks and Computational Techniques (ICICNCT)* (note: notebook cell 60 references FESCIS 2026 review remarks; discrepancy logged in `MISSING_INFORMATION.md`)

## 2. Problem Statement

Cloud and data-center workloads consume substantial electrical energy whose carbon footprint fluctuates hourly as the electricity generation mix shifts between low-carbon renewables/nuclear and carbon-intensive fossil fuels (hard coal, gas, lignite, oil). Carbon-aware computing reduces emissions without hardware replacement by shifting flexible batch workloads to cleaner hours. However, two critical gaps—termed **the real-time gap**—exist in prior work:

1. **Lack of rigorous baseline-controlled forecasting evaluation:** Many published carbon-intensity forecasters report error metrics without benchmarking against trivial autoregressive baselines (such as hourly persistence, `c[t-1]`), nor separating one-hour-lag nowcasting from strictly causal multi-horizon forecasting (`h = 1..24`).
2. **Disconnect between forecast accuracy and operational scheduling value:** Prior forecasting studies rarely carry predictions through to feasible deadline-constrained workload scheduling decisions quantified in avoided `gCO₂`, share of oracle savings captured, delay cost, and deadline violations on a single reproducible public dataset.

## 3. Objectives

1. Construct a reproducible, bottom-up hourly grid carbon-intensity target (`gCO₂/kWh`) from real Spanish ENTSO-E/REE generation-mix data using IPCC AR5 WG3 Annex III lifecycle emission factors, complete with data-quality auditing and emission-factor sensitivity analysis.
2. Engineer 19 operational, forecast-error, cyclical calendar, autoregressive lag/rolling, and national-proxy weather features for Setting **S1** (1-hour-lag nowcast), plus strictly causal multi-horizon feature matrices for Setting **S2** (`h = 1..24` h).
3. Benchmark six regression algorithms (Linear, Ridge, Lasso, Decision Tree, Random Forest, Gradient Boosting) against three baselines (Persistence, Seasonal Naive, 24 h Moving Average) using chronological 70/15/15 splits, `TimeSeriesSplit` hyperparameter tuning, rolling-origin validation, block-bootstrap confidence intervals, and Diebold–Mariano tests.
4. Perform controlled feature-group ablation studies to determine which input groups drive predictive performance.
5. Frame low- vs. high-carbon execution-window detection as binary classification (thresholded at training median `276.43 gCO₂/kWh`) and evaluate four classifiers against a persistence rule via ROC/AUC and confusion matrix analysis.
6. Quantify end-to-end temporal workload shifting across durations `d ∈ {1, 2, 4} h` and deadline windows `w ∈ {6, 12, 24} h`, comparing run-now, oracle, causal ML (GB & Ridge), seasonal-naive, and 7-day historical profile policies.
7. Operationalize the trained S1 regression (`gb_regressor.pkl`) and classification (`rf_classifier.pkl`) artifacts inside an authenticated full-stack **Flask** web platform supporting live telemetry prediction, batch CSV evaluation, interactive 24-hour workload scheduling estimation, research analytics, dataset exploration, and embedded IEEE paper access.

## 4. Scope & Distinction Between Research Study and Deployed App

| Aspect | Research Study (`research paper.pdf` & Notebook) | Deployed Web Application (`app.py`) |
|---|---|---|
| **Dataset Coverage** | Full 2015–2018 Spanish ENTSO-E/REE + OpenWeather (`35,064` raw → `35,040` feature rows) | Serves held-out `test_samples.csv` (`5,256` rows) + accepts arbitrary CSV uploads + 500-row raw samples |
| **Forecasting Settings** | Both **S1** (1-h-lag nowcast) and **S2** (strictly causal `h = 1..24` separate per-horizon models) | Live inference executes **S1** serialized artifacts (`gb_regressor.pkl`, `rf_classifier.pkl`, `scaler.pkl`) |
| **Scheduler Module** | Evaluates **S2** causal forecasts across `5,233`–`5,251` test arrivals (`d ∈ {1,2,4}`, `w ∈ {6,12,24}`) | Displays **Table VI** S2 benchmark + runs interactive contiguous-window solver on **S1** predictions over first 24 test rows |
| **Authentication** | Not applicable (research notebook) | Local username/email + password (`werkzeug` hashing) + optional Google OAuth 2.0 + Demo Google profile |
| **Deployment Status** | Reproducible Python/Colab research pipeline | Local Flask development server (`app.py`, port 5000); `gunicorn` listed in `requirements.txt` for WSGI deployment; no cloud deployment verified |
