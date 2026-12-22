# Technology Stack

All technologies below were verified directly from `requirements.txt`, `app.py`, `templates/`, `static/css/`, `carbon_aware_pipeline_REVISED.ipynb`, and serialized model artifacts.

## 1. Backend & Web Framework

| Layer | Technology | Version / Spec | Evidence |
|---|---|---|---|
| Language | Python | 3.11 (verified runtime; `.pyc` also compiled under 3.14) | `app.py`, `__pycache__/` |
| Web Framework | Flask | `>=3.0,<4.0` (verified `3.0.3` locally) | `requirements.txt`, `app.py` |
| CORS Support | Flask-CORS | `>=4.0,<6.0` (with manual header fallback in `app.py`) | `requirements.txt`, `app.py` L30-33, L228-236 |
| ORM / DB Layer | Flask-SQLAlchemy / SQLAlchemy | `>=3.1,<4.0` (`NullPool` engine option) | `requirements.txt`, `app.py` L36-38, L226 |
| Authentication | Flask-Login + Werkzeug Security | `>=0.6,<1.0` (`generate_password_hash` / `check_password_hash`) | `requirements.txt`, `app.py` L34-39, L199-206 |
| External OAuth | Google OAuth 2.0 (via `requests` HTTP calls) | OpenID Connect (`openid email profile`) | `app.py` L328-460 |
| Config Management | python-dotenv | `>=1.0,<2.0` | `requirements.txt`, `app.py` L19-22 |
| WSGI Server (configured) | Gunicorn | `>=21.2,<24.0` (listed, no verified prod deployment) | `requirements.txt` |

## 2. Machine Learning, Data Science & Statistics

| Component | Technology | Version / Spec | Purpose |
|---|---|---|---|
| ML Library | scikit-learn | `==1.8.0` (pinned exact) | Regressors, classifiers, `StandardScaler`, `TimeSeriesSplit`, `RandomizedSearchCV`, metrics |
| Model Serialization | joblib | `>=1.3,<2.0` | Loading/saving `gb_regressor.pkl`, `rf_classifier.pkl`, `scaler.pkl` |
| Numerical Computing | NumPy | `>=1.24,<3.0` (verified `2.4.6`) | Vectorized math, cumulative-sum scheduling, bootstrap resampling |
| Tabular Data | pandas | `>=2.0,<3.0` (verified `3.0.2`) | CSV I/O, datetime parsing, interpolation, groupby, feature engineering |
| Statistical Tests | SciPy (`scipy.stats`) | Verified `1.17.1` in runtime | Spearman rank correlation, normal CDF for Diebold–Mariano p-values |
| Research Plotting | Matplotlib & Seaborn | Verified `3.10.9` / `0.13.2` | Notebook EDA, ROC, residual, ablation, and paper camera-ready figures |
| Notebook Environment | Jupyter / Google Colab | Python 3 kernel | `carbon_aware_pipeline_REVISED.ipynb` (references `/content/drive/MyDrive/mlproject1/`) |

## 3. Frontend & Visualization

| Layer | Technology | Evidence |
|---|---|---|
| Templating | Jinja2 (server-side HTML templates) | 15 active templates in `templates/` |
| Styling | Custom Vanilla CSS (CSS variables, Grid/Flexbox, responsive media queries) | `static/css/style.css`, `home.css`, `auth.css` |
| Client-Side Charting | Chart.js (loaded in browser templates) | `home.html` (1), `dashboard.html` (2), `scheduler.html` (1), `analytics.html` (3), `models.html` (1) |
| Typography | Google Fonts (`Inter`, `JetBrains Mono`, `Plus Jakarta Sans`) | `templates/base.html`, `home.html` |
| Client Interactivity | Vanilla ES6 JavaScript (Fetch API, drag-and-drop CSV upload, sidebar persistence via `localStorage`) | `templates/base.html`, `dashboard.html`, `predict.html`, `scheduler.html`, `dataset.html` |
| Inline Icons | Custom inline SVG icons | `templates/base.html`, `home.html`, `scheduler.html` |

## 4. Database & Data Storage

| Storage Type | Technology | Location | Purpose |
|---|---|---|---|
| Relational DB | SQLite 3 | `mlprojectzip/caip.db` | User accounts table (`users`, 11 columns, 7 rows) |
| Model Registry | Flat-file Joblib pickles + JSON artifacts | `mlprojectzip/model_artifacts/model_artifacts/` | 3 `.pkl` binaries, 8 `.json` metric/benchmark files, 1 `.csv` test set |
| Ephemeral Cache | Python dict (`EVAL_CACHE`, max 10 entries) | In-memory inside `app.py` | Stores evaluated CSV upload DataFrames for download |
| Raw Datasets | Flat CSV files | `energy_dataset.csv` (6.3 MB), `weather_features.csv` (19.9 MB) | Source ENTSO-E/REE & OpenWeather telemetry |

## 5. Notable Missing / Absent Technologies

- No `package.json`, Node.js, React, Angular, or Vue frontend framework (pure Jinja2 + Vanilla JS + CSS).
- No Docker, Kubernetes, CI/CD workflow files, or cloud deployment manifests.
- No automated unit/integration test suite directory (`tests/` or `pytest` files absent).
