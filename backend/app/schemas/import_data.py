from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

class ValidationErrorItem(BaseModel):
    row_number: int
    column_name: str
    invalid_value: Any
    reason: str

class ImportPreviewResponse(BaseModel):
    total_rows_detected: int
    detected_headers: List[str]
    column_mapping: Dict[str, str]
    preview_rows: List[Dict[str, Any]]
    validation_issues: List[ValidationErrorItem]
    valid_rows_count: int
    can_proceed: bool
    file_checksum: Optional[str] = None

class ImportConfirmRequest(BaseModel):
    confirmed_rows: List[Dict[str, Any]]
    filename: str
    target_class_id: Optional[str] = None
    file_checksum: Optional[str] = None
    allow_duplicate: bool = False

class ImportResultResponse(BaseModel):
    import_id: str
    filename: str
    rows_processed: int
    records_created: int
    records_updated: int
    errors_count: int
    status: str
    imported_at: datetime
    error_summary: Optional[List[Dict[str, Any]]] = None
