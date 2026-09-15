# EduPredict Database Schema & Lineage Architecture

The EduPredict database is managed via **SQLAlchemy 2.0 ORM** and **Alembic** migrations (`backend/alembic/versions/615f5cbe530c_initial_schema.py`). In production, the system targets **PostgreSQL 16**; SQLite is supported strictly in local development environments.

---

## 1. Schema Design Principles

1. **Timezone Awareness**: All timestamp fields use `DateTime(timezone=True)` to prevent naive vs aware comparison bugs.
2. **Deterministic Evidence Lineage**: Predictions are permanently linked to the exact input feature snapshot and model bundle used at inference time.
3. **Server-Side Session State**: Sessions and recovery tokens are stored as deterministic SHA-256 hashes, with explicit revocation columns.
4. **Append-Only Tamper-Evident Logs**: Audit log entries form a cryptographic hash chain.

---

## 2. Core Entity Tables

### 2.1 Security & Session Management
- **`users`**: Core identity table storing username, email, `hashed_password` (bcrypt 12 rounds), `role` (STUDENT, FACULTY, ADMIN), `is_active`, `mfa_enabled`, `mfa_secret`, and `last_login_at`.
- **`user_sessions`**: Active browser sessions.
  - `session_token_hash` (VARCHAR 64, indexed, unique)
  - `ip_address`, `user_agent`
  - `expires_at`, `revoked_at`, `last_seen_at`
- **`password_reset_tokens`**: One-time credential recovery records.
  - `token_hash` (VARCHAR 64, unique)
  - `expires_at` (15 minutes), `used_at`

### 2.2 Academic Organization & Records
- **`departments`**, **`programs`**, **`courses`**, **`terms`**: University organizational structure.
- **`students`**: Student demographic identity, roll number, admission year, status.
- **`faculty`**: Faculty academic appointments.
- **`classes`** & **`enrollments`**: Course section offerings and student enrollments.
- **`assessment_records`**: Granular scores for quizzes, assignments, internals, and midterms.
- **`attendance_records`**: Daily/session attendance statuses (PRESENT, ABSENT, LATE, EXCUSED).

### 2.3 Feature Snapshots & Lineage
- **`student_features`**: Current rolling computed feature vectors for students.
- **`student_feature_snapshots`**: **Immutable historical evidence**. Captured at the exact millisecond of every prediction run.
  - Stores all 17 normalized numerical features as JSON and explicit columns.
  - Referenced by `predictions.input_snapshot_id`.

### 2.4 Model Bundles & Predictions
- **`model_bundles`**: Unified ML deployment units.
  - `version_tag` (e.g. `bundle_v1.0.0`)
  - `regression_algorithm`, `classification_algorithm`
  - `status` (`ACTIVE`, `CANDIDATE`, `ARCHIVED`)
  - `metrics_json` (RMSE, MAE, R2, Conformal Quantile, Macro-F1, Brier Score)
  - `checksum_sha256`
- **`predictions`**: Generated predictions.
  - `student_id`, `term_id`
  - `input_snapshot_id` -> `student_feature_snapshots.id`
  - `model_bundle_id` -> `model_bundles.id`
  - `predicted_score` ($0-100$)
  - `predicted_score_lower`, `predicted_score_upper` (Conformal residual quantile bounds)
  - `conformal_coverage` ($0.90$)
  - `ml_risk_level`, `rule_risk_level`, `final_risk_level`
  - `is_current` (Boolean index for active term)
- **`prediction_explanations`**: SHAP factor attributions and narrative explanation.
- **`recommendations`**: Evidence-based actionable advisor interventions.

### 2.5 Interventions & Audit
- **`interventions`**: Advisor-managed student support interventions.
  - `baseline_predicted_score`, `baseline_risk_level` (Captured at scheduling time)
  - `actual_post_score`, `risk_reduced` (Boolean)
  - `status` (`SCHEDULED`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`)
- **`audit_logs`**: Append-only tamper-evident audit ledger.
  - `previous_record_hash`, `current_record_hash` (SHA-256 chained)
  - `actor_user_id`, `action`, `resource`, `resource_id`, `ip_address`, `metadata_json`

---

## 3. Migration Verification

Alembic migration revision `615f5cbe530c_initial_schema.py` contains the complete declarative DDL for all 27 tables.
Verification command:
```bash
alembic downgrade base && alembic upgrade head
```
Cycles cleanly with zero errors.
