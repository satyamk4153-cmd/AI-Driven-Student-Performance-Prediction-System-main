# EduPredict Security Architecture & Threat Model

## 1. Security Principles & Architecture

EduPredict handles sensitive Family Educational Rights and Privacy Act (FERPA) and institutional academic records. The platform enforces security through defense-in-depth:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        Client Browser Context                          │
│  - No sensitive session tokens in localStorage or sessionStorage      │
│  - HttpOnly Cookie Transmission                                        │
│  - X-CSRF-Token Double Submit Protection                              │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        FastAPI Security Boundary                       │
│  - Rate Limiting (Sliding Window per IP)                               │
│  - Constant-Time Dummy Password Verification (Timing Attack Defense)   │
│  - CSRF Double-Submit Header Verification                              │
│  - Centralized authorize_student_access Guard (IDOR Elimination)       │
│  - Fail-Fast Environment Validation                                    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        Persistence & Audit Ledger                      │
│  - Passwords: bcrypt with cost factor 12                               │
│  - Sessions: SHA-256 hashed token storage in user_sessions             │
│  - Audit: Append-only hash-chained ledger (SHA-256)                    │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Authentication & Session Security

1. **HttpOnly Cookie Storage**:
   - Authentication tokens are generated as 32 cryptographically secure random bytes via `secrets.token_urlsafe(32)`.
   - Transmitted to the browser exclusively via `HttpOnly`, `SameSite=Lax`, and `Secure` (in production) cookies named `edupredict_session`.
   - Browser JavaScript cannot read or steal the session token via XSS.
2. **Server-Side Token Hashing**:
   - Only `SHA256(raw_token)` is persisted in the database table `user_sessions`.
   - Even in the event of an unauthorized database snapshot disclosure, attackers cannot reconstruct valid session cookies.
3. **Session Invalidation**:
   - Logging out immediately marks `revoked_at = now()` in `user_sessions` and clears cookies.
   - Completing a password reset automatically revokes all existing sessions for that user across all devices.
4. **Timing Attack Mitigation**:
   - In `/auth/login`, if a queried username or email does not exist in the database, the server runs `bcrypt.checkpw` against a pre-computed dummy hash before returning 401. This ensures response times are identical whether the user exists or not, preventing account enumeration.

---

## 3. Insecure Direct Object Reference (IDOR) Elimination

All student-scoped access is adjudicated by `authorize_student_access(current_user, student_id, db)`:
- **STUDENT Role**: Can only access student profile matching `current_user.student_profile.id`. Attempting to query or simulate another student returns `403 Forbidden`.
- **FACULTY Role**: Can only access students enrolled in a `class_section` assigned to `current_user.faculty_profile.id`. Attempting to access or simulate unassigned students returns `403 Forbidden`.
- **ADMIN Role**: Possesses institutional oversight privileges.

---

## 4. Cross-Site Request Forgery (CSRF) Protection

For all cookie-authenticated state-changing operations (POST, PUT, DELETE, PATCH):
- The backend sets an accessible cookie `edupredict_csrf`.
- The frontend reads the cookie and attaches `X-CSRF-Token` in the request headers.
- The backend verifies that `header["X-CSRF-Token"] == cookies["edupredict_csrf"]`.

---

## 5. Tamper-Evident Audit Logging

Every critical action (`LOGIN_SUCCESS`, `LOGIN_FAILED`, `LOGOUT`, `PASSWORD_RESET`, `PREDICTION_REFRESHED`, `MODEL_ACTIVATED`) is written to `audit_logs` using SHA-256 hash chaining:
$$\text{Record Hash} = \text{SHA256}(\text{PrevHash} + \text{Actor} + \text{Action} + \text{Resource} + \text{Timestamp} + \text{Metadata})$$
Any retroactive modification, deletion, or insertion breaks the chain signature and is flagged by `/audit/data-quality`.
