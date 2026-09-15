from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

class LoginRequest(BaseModel):
    username_or_email: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=1, max_length=255)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
    email: str
    role: str
    student_id: Optional[str] = None
    faculty_id: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    role: str
    is_active: bool
    mfa_enabled: bool = False
    last_login_at: Optional[datetime] = None
    student_id: Optional[str] = None
    faculty_id: Optional[str] = None

class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=8, max_length=128)

class ForgotPasswordResponse(BaseModel):
    message: str
    reset_token: Optional[str] = None

class AuthConfigResponse(BaseModel):
    demo_mode: bool
    app_env: str
    app_name: str

class MfaSetupResponse(BaseModel):
    mfa_secret: str
    otp_auth_url: str

class MfaVerifyRequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=6)

