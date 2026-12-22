"""Carbon-Aware Intelligence Platform — fully wired Flask application with auth."""

from __future__ import annotations

import json
import math
import os
import re
import secrets
import urllib.parse
import warnings
from datetime import datetime, timezone
from pathlib import Path

# Silence known third-party deprecation warnings (e.g. Flask-Login 0.6.3 calling datetime.utcnow())
warnings.filterwarnings("ignore", category=DeprecationWarning, module="flask_login")

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass

import io
import joblib
import numpy as np
import pandas as pd
import requests
from flask import (Flask, flash, jsonify, redirect, render_template,
                   request, send_file, session, url_for)
try:
    from flask_cors import CORS
except ImportError:
    CORS = None
from flask_login import (LoginManager, UserMixin, current_user,
                         login_required, login_user, logout_user)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.pool import NullPool
from werkzeug.security import check_password_hash, generate_password_hash

# ── Paths ───────────────────────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).parent
ARTIFACTS = BASE_DIR / "model_artifacts" / "model_artifacts"

# ── Load ML artefacts once at startup ──────────────────────────────────────────
gb_regressor  = joblib.load(ARTIFACTS / "gb_regressor.pkl")
rf_classifier = joblib.load(ARTIFACTS / "rf_classifier.pkl")
scaler        = joblib.load(ARTIFACTS / "scaler.pkl")

with open(ARTIFACTS / "feature_list.json")            as f: FEATURES           = json.load(f)
with open(ARTIFACTS / "model_metrics.json")           as f: MODEL_METRICS      = json.load(f)
with open(ARTIFACTS / "feature_importance.json")      as f: FEATURE_IMPORTANCE = json.load(f)
with open(ARTIFACTS / "ablation_results.json")        as f: ABLATION_RESULTS   = json.load(f)
with open(ARTIFACTS / "confusion_matrix.json")        as f: CONFUSION_MATRIX   = json.load(f)
with open(ARTIFACTS / "roc_data.json")                as f: ROC_DATA           = json.load(f)
with open(ARTIFACTS / "median_carbon_intensity.json") as f: MEDIAN_CI          = json.load(f)["median_ci"]
with open(ARTIFACTS / "paper_benchmarks.json")        as f: PAPER_BENCHMARKS   = json.load(f)

TEST_SAMPLES = pd.read_csv(ARTIFACTS / "test_samples.csv")
_sample      = TEST_SAMPLES[FEATURES].iloc[0].to_dict()

# Representative low-carbon and high-carbon preset samples for quick interactive testing
def _pick_preset_sample(low: bool) -> dict:
    if "predicted_ci" in TEST_SAMPLES.columns:
        mask = TEST_SAMPLES["predicted_ci"] < MEDIAN_CI if low else TEST_SAMPLES["predicted_ci"] >= MEDIAN_CI
        subset = TEST_SAMPLES.loc[mask]
        if not subset.empty:
            idx = len(subset) // 3
            return subset[FEATURES].iloc[idx].to_dict()
    return dict(_sample)

_low_sample  = _pick_preset_sample(low=True)
_high_sample = _pick_preset_sample(low=False)


def _sanitize_json_records(records: list[dict]) -> list[dict]:
    """Convert non-finite floats (NaN/Inf) and NumPy scalars to JSON-safe values."""
    cleaned = []
    for row in records:
        safe_row = {}
        for k, v in row.items():
            if isinstance(v, (np.integer,)):
                safe_row[k] = int(v)
            elif isinstance(v, (float, np.floating)):
                fv = float(v)
                safe_row[k] = fv if math.isfinite(fv) else None
            elif pd.isna(v):
                safe_row[k] = None
            else:
                safe_row[k] = v
        cleaned.append(safe_row)
    return cleaned

# ── Evaluated dataset in-memory cache ──────────────────────────────────────────
EVAL_CACHE: dict[str, dict] = {}


def evaluate_dataset_df(df: pd.DataFrame, filename: str) -> dict:
    """Run model predictions and metrics over any uploaded or sample dataframe."""
    if df.empty:
        raise ValueError("The provided dataset is empty.")

    # Match columns against FEATURES (case-insensitive, handling underscores and spaces)
    normalized_cols = {re.sub(r'[\s_]+', '', str(c)).lower(): c for c in df.columns}

    matched_features = []
    imputed_features = []
    eval_df = pd.DataFrame(index=df.index)

    for f in FEATURES:
        norm_f = re.sub(r'[\s_]+', '', f).lower()
        if norm_f in normalized_cols:
            orig_c = normalized_cols[norm_f]
            col_num = pd.to_numeric(df[orig_c], errors="coerce").replace([np.inf, -np.inf], np.nan)
            eval_df[f] = col_num.fillna(_sample.get(f, 0.0))
            matched_features.append(f)
        else:
            eval_df[f] = _sample.get(f, 0.0)
            imputed_features.append(f)

    # Scale and predict
    scaled = scaler.transform(eval_df[FEATURES])
    preds_ci = gb_regressor.predict(scaled)
    preds_cls = rf_classifier.predict(scaled)
    preds_prob = rf_classifier.predict_proba(scaled)[:, 1]

    # Enrich dataframe with model predictions
    result_df = df.copy()
    result_df["predicted_ci"] = np.round(preds_ci, 2)
    result_df["classification"] = np.where(preds_cls == 1, "Low-carbon", "High-carbon")
    result_df["low_carbon_probability"] = np.round(preds_prob * 100, 1)
    result_df["recommendation"] = np.where(preds_cls == 1, "Optimal workload window", "Consider deferring")

    ci_buckets = [
        int(np.sum(preds_ci < 150)),
        int(np.sum((preds_ci >= 150) & (preds_ci < 200))),
        int(np.sum((preds_ci >= 200) & (preds_ci < 250))),
        int(np.sum((preds_ci >= 250) & (preds_ci < 300))),
        int(np.sum((preds_ci >= 300) & (preds_ci < 350))),
        int(np.sum((preds_ci >= 350) & (preds_ci < 400))),
        int(np.sum(preds_ci >= 400)),
    ]
    total_rows = len(preds_ci)
    low_count  = int(np.sum(preds_cls == 1))
    summary = {
        "total_rows": total_rows,
        "mean_ci": round(float(np.mean(preds_ci)), 1),
        "median_ci": round(float(np.median(preds_ci)), 1),
        "min_ci": round(float(np.min(preds_ci)), 1),
        "max_ci": round(float(np.max(preds_ci)), 1),
        "low_carbon_pct": round(float(low_count / total_rows * 100), 1) if total_rows > 0 else 0,
        "optimal_windows_count": low_count,
        "matched_count": len(matched_features),
        "imputed_count": len(imputed_features),
        "ci_buckets": ci_buckets,
    }

    eval_id = secrets.token_hex(8)
    EVAL_CACHE[eval_id] = {
        "df": result_df,
        "filename": filename,
        "timestamp": datetime.now(timezone.utc).timestamp()
    }

    # Clean old cache entries (keep last 10)
    if len(EVAL_CACHE) > 10:
        oldest_key = min(EVAL_CACHE.keys(), key=lambda k: EVAL_CACHE[k]["timestamp"])
        EVAL_CACHE.pop(oldest_key, None)

    # Top 100 preview (sanitized for strict JSON compliance)
    preview_df = result_df.head(100).round(4)
    preview = _sanitize_json_records(preview_df.replace({np.nan: None}).to_dict("records"))
    columns = list(result_df.columns)

    return {
        "success": True,
        "eval_id": eval_id,
        "filename": filename,
        "summary": summary,
        "matched_features": matched_features,
        "imputed_features": imputed_features,
        "columns": columns,
        "preview": preview,
    }


# ── Flask extensions (created before app) ──────────────────────────────────────
db            = SQLAlchemy()
login_manager = LoginManager()


# ── Database model ──────────────────────────────────────────────────────────────
class User(db.Model, UserMixin):
    """Registered user stored in SQLite."""
    __tablename__ = "users"

    id          = db.Column(db.Integer, primary_key=True)
    username    = db.Column(db.String(80),  unique=True, nullable=False, index=True)
    email       = db.Column(db.String(120), unique=True, nullable=False, index=True)
    full_name   = db.Column(db.String(150), nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at  = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    last_login  = db.Column(db.DateTime, nullable=True)
    login_count = db.Column(db.Integer,  default=0)
    google_id   = db.Column(db.String(100), unique=True, nullable=True, index=True)
    avatar_url  = db.Column(db.String(500), nullable=True)
    auth_provider = db.Column(db.String(20),  default="local")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        if not self.password_hash or not password:
            return False
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"<User {self.username}>"


@login_manager.user_loader
def load_user(user_id: str):
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"]            = os.getenv("SECRET_KEY", "caip-dev-secret-2026")
    app.config["SQLALCHEMY_DATABASE_URI"]       = f"sqlite:///{BASE_DIR / 'caip.db'}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"]     = {"poolclass": NullPool}

    if CORS is not None:
        CORS(app)
    else:
        @app.after_request
        def _add_cors_headers(response):
            if request.path.startswith("/api/"):
                response.headers.setdefault("Access-Control-Allow-Origin", "*")
                response.headers.setdefault("Access-Control-Allow-Headers", "Content-Type, Authorization")
                response.headers.setdefault("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            return response
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view    = "login"
    login_manager.login_message = "Please log in to access the platform."
    login_manager.login_message_category = "info"

    @login_manager.unauthorized_handler
    def unauthorized():
        if request.path.startswith("/api/"):
            return jsonify({"error": "Unauthorized. Please log in."}), 401
        flash("Please log in to access the platform.", "info")
        return redirect(url_for("login", next=request.path))

    with app.app_context():
        db.create_all()
        # Safe schema extension for existing SQLite caip.db databases
        with db.engine.connect() as conn:
            for col_sql in [
                "ALTER TABLE users ADD COLUMN google_id VARCHAR(100)",
                "ALTER TABLE users ADD COLUMN avatar_url VARCHAR(500)",
                "ALTER TABLE users ADD COLUMN auth_provider VARCHAR(20) DEFAULT 'local'",
            ]:
                try:
                    conn.execute(text(col_sql))
                    conn.commit()
                except Exception:
                    pass

    # ── Auth routes ─────────────────────────────────────────────────────────────
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("page_0"))
        error = None
        if request.method == "POST":
            identifier = request.form.get("identifier", "").strip()
            password   = request.form.get("password", "")
            remember   = bool(request.form.get("remember"))
            user = (User.query.filter_by(email=identifier).first()
                    or User.query.filter_by(username=identifier).first())
            if user and user.check_password(password):
                user.last_login  = datetime.now(timezone.utc).replace(tzinfo=None)
                user.login_count = (user.login_count or 0) + 1
                try:
                    db.session.commit()
                except Exception:
                    db.session.rollback()
                login_user(user, remember=remember)
                next_page = request.form.get("next") or request.args.get("next")
                if not next_page or not next_page.startswith("/") or next_page.startswith("//"):
                    next_page = url_for("page_0")
                return redirect(next_page)
            error = "Invalid username / email or password."
        return render_template("login.html", page_title="Sign In", error=error)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("page_0"))
        errors = {}
        form   = {}
        if request.method == "POST":
            form = {k: request.form.get(k, "").strip() for k in
                    ("full_name", "username", "email", "password", "confirm")}
            if not form["full_name"]:
                errors["full_name"] = "Full name is required."
            if not form["username"] or len(form["username"]) < 3:
                errors["username"] = "Username must be at least 3 characters."
            elif User.query.filter_by(username=form["username"]).first():
                errors["username"] = "Username already taken."
            if not form["email"] or "@" not in form["email"]:
                errors["email"] = "Enter a valid email address."
            elif User.query.filter_by(email=form["email"]).first():
                errors["email"] = "Email already registered."
            if len(form["password"]) < 8:
                errors["password"] = "Password must be at least 8 characters."
            elif form["password"] != form["confirm"]:
                errors["confirm"] = "Passwords do not match."
            if not errors:
                user = User(
                    username  = form["username"],
                    email     = form["email"],
                    full_name = form["full_name"],
                )
                user.set_password(form["password"])
                db.session.add(user)
                try:
                    db.session.commit()
                    login_user(user, remember=True)
                    return redirect(url_for("page_0"))
                except Exception:
                    db.session.rollback()
                    errors["general"] = "Database error occurred. Please try again."
        return render_template("register.html", page_title="Create Account",
                               errors=errors, form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))

    # ── Google OAuth 2.0 routes ──────────────────────────────────────────────────
    def _get_google_oauth_creds() -> tuple[str, str]:
        try:
            from dotenv import load_dotenv
            load_dotenv(BASE_DIR / ".env", override=True)
        except ImportError:
            pass
        return (
            (os.getenv("GOOGLE_CLIENT_ID") or "").strip(),
            (os.getenv("GOOGLE_CLIENT_SECRET") or "").strip(),
        )

    @app.route("/login/google")
    def login_google():
        if current_user.is_authenticated:
            return redirect(url_for("page_0"))

        client_id, client_secret = _get_google_oauth_creds()
        redirect_uri = url_for("google_callback", _external=True)

        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            session["next_url"] = next_page

        if not client_id or not client_secret:
            return render_template(
                "google_setup.html",
                page_title="Google Sign-In Setup",
                redirect_uri=redirect_uri
            )

        state = secrets.token_urlsafe(32)
        session["oauth_state"] = state

        params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "online",
            "prompt": "select_account",
        }
        auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urllib.parse.urlencode(params)}"
        return redirect(auth_url)

    @app.route("/login/google/callback")
    def google_callback():
        if current_user.is_authenticated:
            return redirect(url_for("page_0"))

        state = request.args.get("state")
        expected_state = session.pop("oauth_state", None)
        if not state or state != expected_state:
            return render_template("login.html", page_title="Sign In",
                                   error="Authentication failed: invalid session state. Please try again.")

        code = request.args.get("code")
        error = request.args.get("error")
        if error or not code:
            return render_template("login.html", page_title="Sign In",
                                   error=f"Google authentication was cancelled ({error or 'no authorization code received'}).")

        client_id, client_secret = _get_google_oauth_creds()
        redirect_uri = url_for("google_callback", _external=True)

        try:
            token_resp = requests.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "redirect_uri": redirect_uri,
                    "grant_type": "authorization_code",
                },
                headers={"Accept": "application/json"},
                timeout=10,
            )
            token_data = token_resp.json()
            access_token = token_data.get("access_token")
            if not access_token:
                err_msg = token_data.get("error_description", "Unable to retrieve token from Google.")
                return render_template("login.html", page_title="Sign In", error=err_msg)

            userinfo_resp = requests.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=10,
            )
            userinfo = userinfo_resp.json()
            google_id = userinfo.get("sub")
            email = userinfo.get("email")
            full_name = userinfo.get("name") or (email.split("@")[0] if email else "Google User")
            picture = userinfo.get("picture")

            if not email or not google_id:
                return render_template("login.html", page_title="Sign In",
                                       error="Google did not return a verified email address.")

            user = (User.query.filter_by(google_id=google_id).first()
                    or User.query.filter_by(email=email).first())

            if user:
                user.google_id = google_id
                if not user.full_name and full_name:
                    user.full_name = full_name
                if picture:
                    user.avatar_url = picture
                if not user.auth_provider:
                    user.auth_provider = "google"
            else:
                base_username = re.sub(r'[^a-zA-Z0-9_]', '', email.split("@")[0].lower()) or "google_user"
                unique_username = base_username
                counter = 1
                while User.query.filter_by(username=unique_username).first():
                    unique_username = f"{base_username}{counter}"
                    counter += 1

                user = User(
                    username=unique_username,
                    email=email,
                    full_name=full_name,
                    google_id=google_id,
                    avatar_url=picture,
                    auth_provider="google",
                    password_hash=generate_password_hash(secrets.token_urlsafe(32)),
                )
                db.session.add(user)

            user.last_login = datetime.now(timezone.utc).replace(tzinfo=None)
            user.login_count = (user.login_count or 0) + 1
            db.session.commit()

            login_user(user, remember=True)
            next_url = session.pop("next_url", None)
            if not next_url or not next_url.startswith("/"):
                next_url = url_for("page_0")
            return redirect(next_url)

        except Exception as exc:
            db.session.rollback()
            return render_template("login.html", page_title="Sign In",
                                   error=f"Google sign-in error: {str(exc)}")

    @app.route("/login/google/demo")
    def login_google_demo():
        if current_user.is_authenticated:
            return redirect(url_for("page_0"))

        demo_email = "alex.rivera.google@gmail.com"
        demo_name = "Alex Rivera (Google Demo)"
        demo_google_id = "google_demo_1092837482"
        demo_avatar = "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=faces"

        user = (User.query.filter_by(google_id=demo_google_id).first()
                or User.query.filter_by(email=demo_email).first())
        if not user:
            user = User(
                username="alex_rivera",
                email=demo_email,
                full_name=demo_name,
                google_id=demo_google_id,
                avatar_url=demo_avatar,
                auth_provider="google",
                password_hash=generate_password_hash(secrets.token_urlsafe(32)),
            )
            db.session.add(user)
        else:
            user.google_id = demo_google_id
            user.avatar_url = demo_avatar
            user.auth_provider = "google"

        user.last_login = datetime.now(timezone.utc).replace(tzinfo=None)
        user.login_count = (user.login_count or 0) + 1
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()

        login_user(user, remember=True)
        next_url = session.pop("next_url", None)
        if not next_url or not next_url.startswith("/"):
            next_url = url_for("page_0")
        return redirect(next_url)

    # ── JSON Auth API ────────────────────────────────────────────────────────────
    @app.route("/api/auth/register", methods=["POST"])
    def api_register():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}
        errs = {}
        username  = data.get("username", "").strip()
        email     = data.get("email", "").strip()
        password  = data.get("password", "")
        full_name = data.get("full_name", "").strip()
        if len(username) < 3:
            errs["username"] = "Minimum 3 characters."
        elif User.query.filter_by(username=username).first():
            errs["username"] = "Already taken."
        if "@" not in email:
            errs["email"] = "Invalid email."
        elif User.query.filter_by(email=email).first():
            errs["email"] = "Already registered."
        if len(password) < 8:
            errs["password"] = "Minimum 8 characters."
        if errs:
            return jsonify({"success": False, "errors": errs}), 400
        user = User(username=username, email=email, full_name=full_name)
        user.set_password(password)
        db.session.add(user)
        try:
            db.session.commit()
            login_user(user, remember=bool(data.get("remember", False)))
            return jsonify({"success": True, "redirect": url_for("page_0")}), 201
        except Exception:
            db.session.rollback()
            return jsonify({"success": False, "errors": {"general": "Registration failed. User or email may already exist."}}), 400

    @app.route("/api/auth/login", methods=["POST"])
    def api_login():
        data       = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}
        identifier = data.get("identifier", "").strip()
        password   = data.get("password", "")
        user = (User.query.filter_by(email=identifier).first()
                or User.query.filter_by(username=identifier).first())
        if not user or not user.check_password(password):
            return jsonify({"success": False, "error": "Invalid credentials."}), 401
        user.last_login  = datetime.now(timezone.utc).replace(tzinfo=None)
        user.login_count = (user.login_count or 0) + 1
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
        login_user(user, remember=bool(data.get("remember", False)))
        return jsonify({"success": True, "redirect": url_for("page_0"),
                        "user": {"username": user.username, "email": user.email}})

    @app.route("/api/auth/me")
    @login_required
    def api_me():
        return jsonify({
            "id":          current_user.id,
            "username":    current_user.username,
            "email":       current_user.email,
            "full_name":   current_user.full_name,
            "login_count": current_user.login_count,
            "auth_provider": getattr(current_user, "auth_provider", "local"),
            "avatar_url":  getattr(current_user, "avatar_url", None),
            "created_at":  current_user.created_at.isoformat() if current_user.created_at else None,
            "last_login":  current_user.last_login.isoformat()  if current_user.last_login  else None,
        })

    @app.route("/api/auth/logout", methods=["POST"])
    @login_required
    def api_logout():
        logout_user()
        return jsonify({"success": True})

    # ── Public Home Page ────────────────────────────────────────────────────────
    @app.route("/")
    @app.route("/home")
    def home():
        best_model = max(MODEL_METRICS, key=lambda m: m["Test_R2"])
        cm = CONFUSION_MATRIX["matrix"]
        total_cm = sum(sum(row) for row in cm)
        rf_acc = round(((cm[0][0] + cm[1][1]) / total_cm * 100), 2) if total_cm else 0.0
        rf_auc = round(float(ROC_DATA.get("Random Forest", {}).get("auc", 0.0)), 4)

        hours = TEST_SAMPLES.head(24)
        scaled_hours = scaler.transform(hours[FEATURES])
        preview_ci = [round(float(x), 1) for x in gb_regressor.predict(scaled_hours)]
        preview_prob = [round(float(p) * 100, 1) for p in rf_classifier.predict_proba(scaled_hours)[:, 1]]

        stats = {
            "best_model": best_model["Model"],
            "best_r2": round(float(best_model["Test_R2"]), 4),
            "best_r2_pct": round(float(best_model["Test_R2"]) * 100, 2),
            "best_rmse": round(float(best_model["Test_RMSE"]), 2),
            "best_mae": round(float(best_model["Test_MAE"]), 2),
            "rf_auc": rf_auc,
            "rf_acc": rf_acc,
            "median_ci": round(float(MEDIAN_CI), 1),
            "n_samples": len(TEST_SAMPLES),
            "n_features": len(FEATURES),
            "n_models": len(MODEL_METRICS),
            "preview_ci": preview_ci,
            "preview_prob": preview_prob,
        }
        return render_template("home.html", page_title="Home", stats=stats, metrics=MODEL_METRICS,
                               ablation=ABLATION_RESULTS, benchmarks=PAPER_BENCHMARKS)

    # ── Protected page routes ────────────────────────────────────────────────────
    @app.route("/dashboard")
    @login_required
    def page_0():
        scaled_samples = scaler.transform(TEST_SAMPLES[FEATURES])
        preds_ci   = gb_regressor.predict(scaled_samples)
        preds_cls  = rf_classifier.predict(scaled_samples)
        preds_prob = rf_classifier.predict_proba(scaled_samples)[:, 1]
        initial_buckets = [
            int(np.sum(preds_ci < 150)),
            int(np.sum((preds_ci >= 150) & (preds_ci < 200))),
            int(np.sum((preds_ci >= 200) & (preds_ci < 250))),
            int(np.sum((preds_ci >= 250) & (preds_ci < 300))),
            int(np.sum((preds_ci >= 300) & (preds_ci < 350))),
            int(np.sum((preds_ci >= 350) & (preds_ci < 400))),
            int(np.sum(preds_ci >= 400)),
        ]
        summary = {
            "mean_ci":        round(float(np.mean(preds_ci)), 1),
            "median_ci":      round(MEDIAN_CI, 1),
            "low_carbon_pct": round(float(np.mean(preds_cls == 1)) * 100, 1),
            "avg_low_prob":   round(float(np.mean(preds_prob)) * 100, 1),
            "best_model_r2":  round(max(m["Test_R2"] for m in MODEL_METRICS) * 100, 2),
            "n_samples":      len(TEST_SAMPLES),
            "ci_buckets":     initial_buckets,
        }
        return render_template("dashboard.html", page_title="Dashboard", summary=summary)

    @app.route("/predict")
    @login_required
    def page_1():
        return render_template("predict.html", page_title="Carbon Prediction",
                               features=FEATURES, sample=_sample,
                               low_sample=_low_sample, high_sample=_high_sample,
                               median_ci=round(MEDIAN_CI, 1))

    @app.route("/scheduler")
    @login_required
    def page_2():
        hours        = TEST_SAMPLES.head(24).copy()
        scaled_hours = scaler.transform(hours[FEATURES])
        preds_ci     = gb_regressor.predict(scaled_hours)
        preds_prob   = rf_classifier.predict_proba(scaled_hours)[:, 1]
        schedule_data = [
            {"hour": i, "carbon_intensity": round(float(ci), 1),
             "low_carbon_prob": round(float(p) * 100, 1), "recommended": bool(p > 0.5)}
            for i, (ci, p) in enumerate(zip(preds_ci, preds_prob))
        ]
        return render_template("scheduler.html", page_title="Carbon-Aware Scheduler",
                               schedule=schedule_data, benchmarks=PAPER_BENCHMARKS)

    @app.route("/analytics")
    @login_required
    def page_3():
        return render_template("analytics.html", page_title="Research Analytics",
                               feature_importance=FEATURE_IMPORTANCE,
                               ablation=ABLATION_RESULTS,
                               benchmarks=PAPER_BENCHMARKS)

    @app.route("/models")
    @login_required
    def page_4():
        return render_template("models.html", page_title="Model Performance",
                               metrics=MODEL_METRICS, confusion=CONFUSION_MATRIX,
                               roc=ROC_DATA, benchmarks=PAPER_BENCHMARKS)

    @app.route("/dataset")
    @login_required
    def page_5():
        per_page = 20
        total    = len(TEST_SAMPLES)
        pages    = max(1, math.ceil(total / per_page))
        page     = request.args.get("page", 1, type=int)
        if not page or page < 1:
            page = 1
        elif page > pages:
            page = pages
        start    = (page - 1) * per_page
        rows     = TEST_SAMPLES.iloc[start:start + per_page].round(4).to_dict("records")
        cols     = list(TEST_SAMPLES.columns)
        return render_template("dataset.html", page_title="Dataset Explorer",
                               rows=rows, cols=cols, page=page,
                               pages=pages, total=total, per_page=per_page)

    def _send_paper_pdf(as_attachment: bool):
        paper_path = BASE_DIR / "ieeetran_package (8).pdf"
        if not paper_path.exists():
            return jsonify({"error": "Paper PDF not found on server."}), 404
        return send_file(
            io.BytesIO(paper_path.read_bytes()),
            mimetype="application/pdf",
            as_attachment=as_attachment,
            download_name="The_Real_Time_Gap_Carbon_Aware_IEEE_Paper.pdf"
        )

    @app.route("/paper")
    def paper():
        paper_path = BASE_DIR / "ieeetran_package (8).pdf"
        size_kb = round(paper_path.stat().st_size / 1024) if paper_path.exists() else 0
        return render_template("paper.html", page_title="IEEE Research Paper",
                               paper_size_kb=size_kb, benchmarks=PAPER_BENCHMARKS)

    @app.route("/about")
    @login_required
    def page_6():
        paper_path = BASE_DIR / "ieeetran_package (8).pdf"
        size_kb = round(paper_path.stat().st_size / 1024) if paper_path.exists() else 0
        return render_template("about.html", page_title="About Research",
                               paper_size_kb=size_kb, benchmarks=PAPER_BENCHMARKS)

    @app.route("/about/paper")
    def view_paper():
        return _send_paper_pdf(as_attachment=False)

    @app.route("/about/download-paper")
    def download_paper():
        return _send_paper_pdf(as_attachment=True)

    # ── ML API routes (protected) ────────────────────────────────────────────────
    @app.route("/api/predict", methods=["POST"])
    @login_required
    def api_predict():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}
        try:
            row_data = []
            for f in FEATURES:
                val = data.get(f) if data else None
                if val is None or val == "":
                    val = _sample[f]
                num_val = float(val)
                if not math.isfinite(num_val):
                    raise ValueError(f"Feature '{f}' must be a finite number.")
                row_data.append(num_val)
            row_df     = pd.DataFrame([row_data], columns=FEATURES)
            row_scaled = scaler.transform(row_df)
            ci         = float(gb_regressor.predict(row_scaled)[0])
            cls_pred   = int(rf_classifier.predict(row_scaled)[0])
            prob       = float(rf_classifier.predict_proba(row_scaled)[0][1])
            return jsonify({
                "carbon_intensity": round(ci, 2),
                "classification":   "Low-carbon" if cls_pred == 1 else "High-carbon",
                "low_carbon_prob":  round(prob * 100, 1),
                "recommendation":   "Good window to run workloads" if cls_pred == 1
                                    else "Consider deferring high-energy tasks",
                "median_ci":        round(MEDIAN_CI, 1),
            })
        except Exception as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/predict_batch", methods=["POST"])
    @login_required
    def api_predict_batch():
        """Batch prediction endpoint accepting a list of feature dictionaries."""
        data = request.get_json(silent=True)
        if not isinstance(data, list):
            return jsonify({"error": "Expected a list of feature dictionaries"}), 400
        results = []
        for row in data:
            try:
                row_data = []
                for f in FEATURES:
                    val = row.get(f)
                    if val is None or val == "":
                        val = _sample[f]
                    num_val = float(val)
                    if not math.isfinite(num_val):
                        raise ValueError(f"Feature '{f}' must be a finite number.")
                    row_data.append(num_val)
                row_df = pd.DataFrame([row_data], columns=FEATURES)
                row_scaled = scaler.transform(row_df)
                ci = float(gb_regressor.predict(row_scaled)[0])
                cls_pred = int(rf_classifier.predict(row_scaled)[0])
                prob = float(rf_classifier.predict_proba(row_scaled)[0][1])
                results.append({
                    "carbon_intensity": round(ci, 2),
                    "classification": "Low-carbon" if cls_pred == 1 else "High-carbon",
                    "low_carbon_prob": round(prob * 100, 1),
                    "recommendation": "Good window to run workloads" if cls_pred == 1 else "Consider deferring high-energy tasks",
                    "median_ci": round(MEDIAN_CI, 1),
                })
            except Exception as exc:
                results.append({"error": str(exc)})
        return jsonify(results)

    @app.route("/api/metrics")
    @login_required
    def api_metrics():
        return jsonify(MODEL_METRICS)

    @app.route("/api/feature-importance")
    @login_required
    def api_feature_importance():
        return jsonify(FEATURE_IMPORTANCE)

    @app.route("/api/ablation")
    @login_required
    def api_ablation():
        return jsonify(ABLATION_RESULTS)

    @app.route("/api/confusion-matrix")
    @login_required
    def api_confusion():
        return jsonify(CONFUSION_MATRIX)

    @app.route("/api/roc")
    @login_required
    def api_roc():
        return jsonify(ROC_DATA)

    @app.route("/api/benchmarks")
    @login_required
    def api_benchmarks():
        return jsonify(PAPER_BENCHMARKS)

    # ── Dataset Upload & Batch Evaluation APIs ────────────────────────────────────
    @app.route("/api/dataset/evaluate", methods=["POST"])
    @login_required
    def api_dataset_evaluate():
        try:
            if "file" not in request.files:
                return jsonify({"error": "No file uploaded. Please select a CSV file."}), 400
            file = request.files["file"]
            if not file or not file.filename:
                return jsonify({"error": "No file selected."}), 400
            if not file.filename.lower().endswith(".csv"):
                return jsonify({"error": "Invalid format. Please upload a CSV (.csv) file."}), 400

            df = pd.read_csv(file)
            result = evaluate_dataset_df(df, file.filename)
            return jsonify(result)
        except Exception as exc:
            return jsonify({"error": f"Evaluation error: {str(exc)}"}), 400

    @app.route("/api/dataset/sample/<sample_type>")
    @login_required
    def api_dataset_sample(sample_type: str):
        try:
            if sample_type == "test_samples":
                df = TEST_SAMPLES.copy()
                filename = "test_samples.csv"
            elif sample_type == "energy":
                p = BASE_DIR / "energy_dataset.csv"
                if not p.exists():
                    return jsonify({"error": "energy_dataset.csv not found on server."}), 404
                df = pd.read_csv(p, nrows=500)
                filename = "energy_dataset_sample.csv"
            elif sample_type == "weather":
                p = BASE_DIR / "weather_features.csv"
                if not p.exists():
                    return jsonify({"error": "weather_features.csv not found on server."}), 404
                df = pd.read_csv(p, nrows=500)
                filename = "weather_features_sample.csv"
            else:
                return jsonify({"error": "Unknown sample dataset type."}), 400

            result = evaluate_dataset_df(df, filename)
            return jsonify(result)
        except Exception as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/dataset/download/<eval_id>")
    @login_required
    def api_dataset_download(eval_id: str):
        entry = EVAL_CACHE.get(eval_id)
        if not entry:
            return jsonify({"error": "Dataset expired. Please re-run evaluation."}), 404

        df = entry["df"]
        orig_name = entry["filename"]
        base_name = os.path.splitext(orig_name)[0]
        out_filename = f"{base_name}_evaluated_carbon.csv"

        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        csv_bytes = io.BytesIO(csv_buffer.getvalue().encode("utf-8"))
        csv_buffer.close()

        return send_file(
            csv_bytes,
            mimetype="text/csv",
            as_attachment=True,
            download_name=out_filename
        )

    @app.route("/api/dataset/template")
    @login_required
    def api_dataset_template():
        template_df = TEST_SAMPLES.head(10)[FEATURES].copy()
        if "time" in TEST_SAMPLES.columns:
            template_df.insert(0, "time", TEST_SAMPLES.head(10)["time"])

        csv_buffer = io.StringIO()
        template_df.to_csv(csv_buffer, index=False)
        csv_bytes = io.BytesIO(csv_buffer.getvalue().encode("utf-8"))
        csv_buffer.close()

        return send_file(
            csv_bytes,
            mimetype="text/csv",
            as_attachment=True,
            download_name="caip_carbon_evaluation_template.csv"
        )

    @app.errorhandler(404)
    def not_found(_error: object):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Resource not found"}), 404
        return render_template("404.html", page_title="Page not found",
                               error_code="404", error_heading="Page not found",
                               error_message="The requested research interface does not exist."), 404

    @app.errorhandler(500)
    def server_error(_error: object):
        db.session.rollback()
        if request.path.startswith("/api/"):
            return jsonify({"error": "Internal server error"}), 500
        return render_template("404.html", page_title="Server Error",
                               error_code="500", error_heading="Unexpected server error",
                               error_message="An internal error occurred while processing this request."), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)



