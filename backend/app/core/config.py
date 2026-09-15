import os
import sys
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, model_validator

class Settings(BaseSettings):
    # Application identity and environment
    APP_NAME: str = "EduPredict"
    APP_ENV: str = "development" # "development", "test", "staging", "production"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Session & Authentication Security
    SESSION_SECRET: str = "dev_session_secret_replace_with_32char_minimum_random_key_for_production"
    SESSION_COOKIE_NAME: str = "edupredict_session"
    SESSION_EXPIRE_MINUTES: int = 480 # 8 hours
    SESSION_COOKIE_SECURE: bool = False
    SESSION_COOKIE_SAMESITE: str = "lax"
    CSRF_COOKIE_NAME: str = "edupredict_csrf"

    # Database Configuration & Connection Pooling
    DATABASE_URL: str = "sqlite:///./edupredict.db"
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800

    # CORS & Public URLs
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"
    FRONTEND_PUBLIC_URL: str = "http://localhost:3000"
    API_PUBLIC_URL: Optional[str] = "http://localhost:8000/api/v1"

    # Machine Learning Pipeline
    MODEL_ARTIFACTS_DIR: str = "ml/artifacts"

    # Institutional Defaults
    INSTITUTION_NAME: str = "National Metropolitan University"
    ACADEMIC_YEAR: str = "2026-2027"
    DEFAULT_ATTENDANCE_THRESHOLD: float = 75.0
    DEFAULT_HIGH_RISK_THRESHOLD: float = 50.0
    DEFAULT_MEDIUM_RISK_THRESHOLD: float = 65.0

    # Demo & Seeding Configuration
    DEMO_MODE: bool = True
    DEMO_AS_OF_DATE: str = "2026-09-14"

    # Logging & Telemetry
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "text" # "text" or "json"
    SENTRY_DSN: Optional[str] = None

    # Rate Limiting & Distributed Infrastructure
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60
    REDIS_URL: Optional[str] = None

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    @model_validator(mode="after")
    def validate_production_safeguards(self) -> "Settings":
        """
        Fail-fast validation for production deployments (Requirements 4, 5).
        Prevents dangerous, insecure, or misconfigured startup when APP_ENV=production.
        """
        if self.APP_ENV.lower() == "production":
            errors = []

            # 1. DEBUG must not be True
            if self.DEBUG:
                errors.append("DEBUG must be set to False in production.")

            # 2. Session secret must not be default, empty, or too short
            default_secrets = [
                "dev_session_secret_replace_with_32char_minimum_random_key_for_production",
                "super_secure_edupredict_secret_key_development_only_2026_xYz",
                "secret", "changeme", "password", "123456"
            ]
            if not self.SESSION_SECRET or self.SESSION_SECRET in default_secrets:
                errors.append("Insecure or default SESSION_SECRET detected in production. You must configure a high-entropy secret.")
            elif len(self.SESSION_SECRET) < 32:
                errors.append(f"SESSION_SECRET is too short ({len(self.SESSION_SECRET)} characters). Minimum 32 characters required in production.")

            # 3. Production must use PostgreSQL, not SQLite
            if self.DATABASE_URL.startswith("sqlite"):
                errors.append("SQLite is not permitted in production. A production PostgreSQL DATABASE_URL is required.")

            # 4. Wildcard CORS is prohibited
            if "*" in self.cors_origin_list:
                errors.append("Wildcard '*' CORS origin is strictly forbidden in production when credentials are used.")

            # 5. Required production URLs
            if not self.FRONTEND_PUBLIC_URL or "localhost" in self.FRONTEND_PUBLIC_URL:
                errors.append("A valid production FRONTEND_PUBLIC_URL is required (localhost is not permitted).")

            # 6. DEMO_MODE must not be enabled
            if self.DEMO_MODE:
                errors.append("DEMO_MODE must be False in production. Demo credentials and synthetic seeding are not permitted.")

            # 7. Model artifacts directory must exist
            if not os.path.exists(self.MODEL_ARTIFACTS_DIR):
                errors.append(f"Configured MODEL_ARTIFACTS_DIR '{self.MODEL_ARTIFACTS_DIR}' does not exist on filesystem.")

            if errors:
                error_msg = "\n".join([f"  - {err}" for err in errors])
                raise ValueError(
                    f"\n[FATAL CONFIGURATION ERROR] Production startup validation failed with {len(errors)} issue(s):\n{error_msg}\n"
                    "Execution halted to protect system security and integrity."
                )

        return self

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "case_sensitive": False
    }

settings = Settings()
