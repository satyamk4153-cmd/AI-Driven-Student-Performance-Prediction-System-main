# EduPredict Architecture & System Design

## 1. Executive Summary

**EduPredict** is an institutional-grade academic decision-support platform engineered to identify student risk trajectories early, provide local attribution explainability, recommend actionable evidence-based interventions, and track longitudinal outcome improvements.

The platform is designed around the core principle: **AI is an advisory instrument for educators, never an autonomous judge.** Every risk projection, prediction interval, and recommendation is subject to human review, server-side authorization boundaries, and tamper-evident audit logging.

---

## 2. High-Level System Architecture

The system operates as a decoupled, multi-tier architecture with strict boundary isolation:

```
                      +------------------------------------------+
                      |         Institutional Users              |
                      |   (Students, Faculty, Academic Admins)   |
                      +------------------------------------------+
                                           |
                                      HTTPS (TLS)
                                           v
                      +------------------------------------------+
                      |       Next.js 14 Standalone Frontend     |
                      |  - HttpOnly Cookie Transmission          |
                      |  - X-CSRF-Token Double Submit Header     |
                      |  - No sensitive tokens in localStorage   |
                      +------------------------------------------+
                                           |
                                      REST / JSON
                                           v
+-----------------------------------------------------------------------------------------+
|                               FastAPI Backend Application Layer                         |
|                                                                                         |
|  +-----------------------------------------------------------------------------------+  |
|  |                  Security, Session & Governance Middleware                        |  |
|  |  - Server-Side Opaque Session Tokens (SHA-256 in user_sessions)                   |  |
|  |  - CSRF Double-Submit Protection (edupredict_csrf cookie + header)                |  |
|  |  - Centralized authorize_student_access Guard (Eliminates IDOR)                   |  |
|  |  - Fail-Fast Settings Validation (Blocks SQLite/wildcards in prod)                |  |
|  |  - Tamper-Evident Append-Only Audit Logging with Hash Chaining                   |  |
|  +-----------------------------------------------------------------------------------+  |
|                                           |                                             |
|  +-----------------------------------------------------------------------------------+  |
|  |                             FastAPI API Controllers                               |  |
|  |  /auth, /students, /predictions, /simulator, /interventions, /imports, /analytics  |  |
|  +-----------------------------------------------------------------------------------+  |
|                       |                                       |                         |
|                       v                                       v                         |
|  +-----------------------------------------+  +---------------------------------------+ |
|  |          ML Inference Engine            |  |         Data Persistence Layer        | |
|  |  - Dynamic ModelBundle Manager          |  |  - SQLAlchemy 2.0 Connection Pool     | |
|  |  - Ridge Regression (Nested 5-Fold CV)  |  |  - Alembic Complete Migration Schema  | |
|  |  - Isotonic Calibrated Classifier       |  |  - PostgreSQL 16 (SQLite in dev only) | |
|  |  - Conformal Residual Quantiles (±5.43) |  |  - Immutable Feature Snapshots        | |
|  |  - SHAP Tree/Permutation Explainer      |  +---------------------------------------+ |
|  |  - Rule/ML Hybrid Risk Fusion           |                                            |
|  |  - Pre-Activation Dry-Run Gate          |                                            |
|  +-----------------------------------------+                                            |
+-----------------------------------------------------------------------------------------+
```

---

## 3. Key Subsystems & Design Decisions

### 3.1 Server-Side Session Authentication
- **HttpOnly Cookies**: Raw tokens (32 cryptographically secure random bytes) are transmitted exclusively via `HttpOnly`, `SameSite=Lax` cookies named `edupredict_session`.
- **Database Hashing**: Only the deterministic SHA-256 hash (`session_token_hash`) is stored in `user_sessions`. Token theft from the database cannot yield usable session tokens.
- **Immediate Revocation**: Calling `/auth/logout` or resetting a password sets `revoked_at = now()`, immediately terminating the session.
- **CSRF Protection**: For state-changing operations (POST, PUT, DELETE, PATCH), incoming requests must carry the `X-CSRF-Token` header matching the `edupredict_csrf` cookie.

### 3.2 Centralized Student Access Control (`authorize_student_access`)
All student-scoped access is adjudicated in `app/api/deps.py`:
1. **Admin**: Permitted access across all student records institution-wide.
2. **Faculty**: Permitted access **only** if the target student is enrolled in a class section assigned to the authenticated faculty member.
3. **Student**: Permitted access **only** to their own verified student record (`current_user.student_profile.id == student_id`).
4. **Simulator**: Students specifying another student's ID are rejected with `403 Forbidden`.

### 3.3 Machine Learning Pipeline & Immutable Lineage
- **Model Bundles**: Bundles package regression model, classification model, scaler, explainer, and metadata JSON with SHA-256 artifact checksums.
- **Immutable Evidence Snapshots**: Every inference operation captures input features in `student_feature_snapshots`. Predictions maintain foreign keys:
  `Prediction -> StudentFeatureSnapshot (input_snapshot_id)` and `Prediction -> ModelBundle (model_bundle_id)`.
- **Pre-Activation Dry-Run Gate**: A bundle cannot be activated unless it executes sample predictions and conforms to strict performance thresholds ($R^2 \ge 0.70$, Recall $\ge 0.70$).
- **Fail-Fast Predictor**: If bundle files are missing or uninitialized, the engine raises `503 PREDICTION_SERVICE_UNAVAILABLE` without fabricated fallback numbers.

### 3.4 Tamper-Evident Audit Logging
Every access, login, model activation, and intervention modification appends a record to `audit_logs`:
$$\text{Current Hash} = \text{SHA256}(\text{PrevHash} \parallel \text{ActorID} \parallel \text{Action} \parallel \text{Resource} \parallel \text{ResourceID} \parallel \text{Timestamp} \parallel \text{Metadata})$$
This ensures cryptographic chain continuity and detects unauthorized database tampering.

---

## 4. Container & Deployment Topology
- **Isolated Network Topology**: In production, the PostgreSQL database is attached exclusively to the internal Docker network `edupredict_internal`, with no exposed host ports.
- **Non-Root Execution**: Backend containers execute under non-privileged system user `edupredict` (UID 10001); frontend containers execute under `nextjs` (UID 1001).
- **Standalone Next.js Runner**: Frontend multi-stage build outputs a minimal standalone server without development dependencies.
