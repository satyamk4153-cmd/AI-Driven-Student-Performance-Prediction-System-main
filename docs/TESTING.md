# EduPredict Automated Verification & Testing Guide

## 1. Test Suite Overview

EduPredict includes a comprehensive automated test suite covering:
- Role-Based Access Control & IDOR Denial Matrix (`tests/backend/test_rbac_idor.py`)
- HttpOnly Cookie Sessions, Invalidation & Password Recovery (`tests/backend/test_session_auth.py`)
- Authentication, Timing Defense & Unauthorized Access (`tests/backend/test_auth.py`)
- Student Scoping & Filtering (`tests/backend/test_students.py`)
- What-If Simulator & Model Lineage (`tests/backend/test_predictions.py`)
- Audit Fixes & Risk Filtering (`tests/backend/test_audit_fixes.py`)
- ML Feature Pipeline & Non-Leakage (`tests/ml/test_features.py`, `tests/ml/test_leakage_and_intervals.py`)
- End-to-End Inference & Conformal Bounds (`tests/ml/test_inference.py`)

---

## 2. Running Automated Tests

### Backend & ML Test Suite
Execute the 28 tests using pytest:

```bash
# Set PYTHONPATH to include workspace root and backend
export PYTHONPATH=".;backend"

# Run all tests with verbose output
pytest tests/ -v
```

**Verification Benchmark**:
- **Total Tests**: 28
- **Passed**: 28 (100%)
- **Failed**: 0
- **Duration**: ~29 seconds

### Frontend Build & Type Validation
Compile the Next.js standalone frontend:

```bash
cd frontend
npm run build
```

**Verification Benchmark**:
- **Routes Compiled**: 21 static and dynamic pages
- **Result**: `✓ Compiled successfully`, exit code 0

---

## 3. Test Coverage Matrix

| Test Module | Test Name | Target Requirement | Status |
| :--- | :--- | :--- | :--- |
| `test_rbac_idor.py` | `test_student_idor_cross_student_access_denied` | Student cross-student IDOR denial (403) | **PASSED** |
| `test_rbac_idor.py` | `test_faculty_caseload_scoping_and_cross_access_denied` | Faculty unassigned student denial (403) | **PASSED** |
| `test_rbac_idor.py` | `test_admin_full_institutional_access` | Admin institution-wide access (200) | **PASSED** |
| `test_session_auth.py` | `test_auth_config_endpoint` | Expose demo mode & set CSRF cookie | **PASSED** |
| `test_session_auth.py` | `test_session_cookie_login_and_database_persistence` | HttpOnly cookie & SHA-256 session row | **PASSED** |
| `test_session_auth.py` | `test_logout_session_revocation` | Session revocation & 401 on replay | **PASSED** |
| `test_session_auth.py` | `test_forgot_and_reset_password_lifecycle` | One-time token single-use & session flush | **PASSED** |
| `test_leakage_and_intervals.py`| `test_active_model_bundle_loaded` | ModelBundle metadata & conformal_q > 0 | **PASSED** |
| `test_leakage_and_intervals.py`| `test_conformal_prediction_intervals` | Conformal interval lower <= score <= upper | **PASSED** |
| `test_leakage_and_intervals.py`| `test_calibrated_classification_probabilities` | Calibrated probabilities & confidence | **PASSED** |
| `test_leakage_and_intervals.py`| `test_feature_pipeline_zero_target_leakage` | Zero target variable leakage in features | **PASSED** |
| `test_predictions.py` | `test_what_if_simulator` | Counterfactual simulation projection | **PASSED** |
| `test_students.py` | `test_faculty_list_students` | Scoped student pagination & sorting | **PASSED** |
| `test_students.py` | `test_student_get_own_profile` | Student self profile retrieval | **PASSED** |
| `test_students.py` | `test_student_cannot_list_all_students` | Student forbidden to list cohorts (403) | **PASSED** |
