import enum
import hashlib
import json
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Enum, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class ImportStatus(str, enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    PARTIAL = "PARTIAL"

class AuditLog(BaseModel):
    """
    Append-only application audit log with cryptographic hash-chaining (Requirements 32, 33).
    Ensures that modification or deletion of audit logs can be cryptographically detected.
    """
    __tablename__ = "audit_logs"

    actor_user_id = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String(100), index=True, nullable=False) # e.g. "LOGIN_SUCCESS", "PREDICTION_GENERATED"
    resource = Column(String(100), nullable=False)          # e.g. "User", "Prediction", "ModelBundle"
    resource_id = Column(String(100), nullable=True)
    ip_address = Column(String(45), nullable=True)
    metadata_json = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True, nullable=False)

    # Hash-chain integrity fields
    previous_record_hash = Column(String(64), nullable=True)
    current_record_hash = Column(String(64), nullable=True, index=True)

    actor = relationship("User", back_populates="audit_logs")

    @staticmethod
    def compute_record_hash(
        prev_hash: str,
        actor_id: str,
        action: str,
        resource: str,
        resource_id: str,
        timestamp_iso: str,
        metadata: dict
    ) -> str:
        """Compute deterministic SHA-256 hash chaining previous record hash with current record content."""
        payload = f"{prev_hash or 'GENESIS'}:{actor_id or 'SYSTEM'}:{action}:{resource}:{resource_id or ''}:{timestamp_iso}:{json.dumps(metadata or {}, sort_keys=True)}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

class DataImport(BaseModel):
    __tablename__ = "data_imports"

    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), default="CSV", nullable=False)
    file_checksum = Column(String(64), index=True, nullable=True) # SHA-256 idempotency check (Requirement 39)
    target_class_id = Column(String(36), ForeignKey("classes.id"), nullable=True)
    row_count = Column(Integer, default=0, nullable=False)
    imported_count = Column(Integer, default=0, nullable=False)
    error_count = Column(Integer, default=0, nullable=False)
    error_log_json = Column(JSON, nullable=True)
    status = Column(Enum(ImportStatus), default=ImportStatus.PENDING, index=True, nullable=False)
    imported_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

class Notification(BaseModel):
    __tablename__ = "notifications"

    user_id = Column(String(36), ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(50), default="ACADEMIC_ALERT", nullable=False)
    is_read = Column(Boolean, default=False, index=True, nullable=False)
    link = Column(String(255), nullable=True)

    user = relationship("User", back_populates="notifications")

class SystemSetting(BaseModel):
    __tablename__ = "system_settings"

    key = Column(String(100), unique=True, index=True, nullable=False)
    value_json = Column(JSON, nullable=False)
    description = Column(String(255), nullable=True)
