# EduPredict REST API Documentation (v1)

All endpoints are prefixed with `/api/v1`. Authentication is conducted via secure `HttpOnly` session cookies (`edupredict_session`) or Bearer tokens in `Authorization` headers for API/test automation.

---

## 1. Authentication Endpoints (`/auth`)

### `GET /auth/config`
- **Access**: Public
- **Description**: Exposes system operational metadata and ensures a CSRF cookie is set on the browser client.
- **Response**:
  ```json
  {
    "demo_mode": true,
    "app_env": "development",
    "app_name": "EduPredict"
  }
  ```

### `POST /auth/login`
- **Access**: Public (Rate-limited: 10 req/min per IP)
- **Request**:
  ```json
  {
    "username_or_email": "faculty@edupredict.edu",
    "password": "FacultyPass123!"
  }
  ```
- **Response**: Sets `edupredict_session` (HttpOnly) and `edupredict_csrf` cookies. Returns `TokenResponse` with user role and profile IDs.

### `GET /auth/me`
- **Access**: Authenticated
- **Response**: Returns authenticated user profile, permissions, and linked profile IDs.

### `POST /auth/logout`
- **Access**: Authenticated
- **Description**: Revokes the active session server-side in `user_sessions` and clears authentication cookies.

### `POST /auth/forgot-password`
- **Access**: Public (Rate-limited: 5 req/min per IP)
- **Request**:
  ```json
  {
    "email": "student@edupredict.edu"
  }
  ```
- **Description**: Dispatches recovery token. In `DEMO_MODE=true`, returns `reset_token` for testing.

### `POST /auth/reset-password`
- **Access**: Public (Rate-limited: 5 req/min per IP)
- **Request**:
  ```json
  {
    "token": "32_byte_random_token",
    "new_password": "NewSecurePassword123!"
  }
  ```
- **Description**: Validates one-time token, updates password hash, and invalidates all existing active sessions.

---

## 2. Student Analytics & Rosters (`/students`)

### `GET /students`
- **Access**: Faculty, Admin
- **Query Parameters**: `page` (int), `page_size` (int), `search` (str), `program_id` (str), `risk_level` (LOW, MEDIUM, HIGH), `sort_by` (predicted_score, attendance), `sort_desc` (bool).
- **Faculty Scoping**: Faculty queries are automatically filtered to students enrolled in courses taught by the faculty member.

### `GET /students/me`
- **Access**: Student
- **Description**: Retrieves current student's full academic profile, current prediction, conformal interval, and historical assessment breakdown.

### `GET /students/{id}`
- **Access**: Centralized Guard (`authorize_student_access`)
- **Description**: Returns detailed student record. Students cannot access other students (403 Forbidden). Faculty cannot access students outside assigned classes (403 Forbidden).

---

## 3. Predictions & Model Lineage (`/predictions`)

### `GET /predictions/{student_id}`
- **Access**: Centralized Guard (`authorize_student_access`)
- **Description**: Returns current prediction, conformal intervals (`predicted_score_lower`, `predicted_score_upper`), coverage target (0.90), SHAP factors, and recommendations.

### `GET /predictions/{student_id}/history`
- **Access**: Centralized Guard (`authorize_student_access`)
- **Description**: Returns chronological prediction lineage for longitudinal tracking.

### `POST /predictions/refresh/{student_id}`
- **Access**: Faculty, Admin
- **Description**: Computes fresh feature vector, archives immutable `student_feature_snapshots` record, executes inference, and updates current prediction.

---

## 4. What-If Counterfactual Simulator (`/simulator`)

### `POST /simulator/simulate`
- **Access**: Authenticated
- **Query Parameter**: `student_id` (optional for students, required for faculty/admin).
- **Security Rule**: Students attempting to simulate another student's ID receive `403 Forbidden`.
- **Request**:
  ```json
  {
    "attendance_percentage": 85.0,
    "study_hours_per_week": 16.0,
    "completed_assignments_ratio": 0.95
  }
  ```
- **Response**: Returns `baseline_score`, `projected_score`, `score_difference`, `projected_lower`, `projected_upper`, and projected top positive/negative factors.

---

## 5. Model Management (`/models`)

### `GET /models`
- **Access**: Admin
- **Description**: Lists registered model bundles with training dataset version, algorithm, metrics, and active flag.

### `POST /models/{id}/activate`
- **Access**: Admin
- **Description**: Executes pre-activation dry-run validation gate. If validation passes, sets bundle as active and invalidates predictor runtime cache.

---

## 6. Interventions (`/interventions`)

### `GET /interventions`
- **Access**: Authenticated (scoped to assigned caseload or student's own)
- **Description**: Lists scheduled, in-progress, and completed interventions.

### `POST /interventions`
- **Access**: Faculty, Admin
- **Description**: Creates intervention record, automatically capturing baseline snapshot of student's current predicted score and risk level.

### `POST /interventions/{id}/outcome`
- **Access**: Faculty, Admin
- **Description**: Records actual student outcome, computes score delta against baseline snapshot, and records boolean `risk_reduced`.
