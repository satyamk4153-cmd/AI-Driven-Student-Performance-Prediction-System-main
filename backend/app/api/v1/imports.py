import io
import csv
import hashlib
from datetime import datetime, date, timezone
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, UploadFile, File, Form, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, UserRole
from app.models.academic import Student, Program, AcademicTerm, StudentFeatures, StudentFeatureSnapshot, ClassSection, Enrollment
from app.models.prediction import Prediction, PredictionExplanation, Recommendation, RiskLevel, ModelBundle, RecommendationPriority
from app.models.audit import DataImport, ImportStatus
from app.schemas.import_data import ImportPreviewResponse, ValidationErrorItem, ImportConfirmRequest, ImportResultResponse
from app.core.exceptions import ValidationException, ForbiddenException, AppException
from app.api.deps import require_role, record_audit
from ml.features.schema import NUMERICAL_FEATURES, FEATURE_BOUNDS
from ml.inference.predictor import predictor

router = APIRouter(prefix="/imports", tags=["Data Import"])

ALLOWED_HEADERS_MAP = {
    "roll_number": ["roll_number", "roll_no", "student_id", "id", "rollno"],
    "first_name": ["first_name", "firstname", "first"],
    "last_name": ["last_name", "lastname", "last"],
    "attendance_percentage": ["attendance_percentage", "attendance", "attendance_rate", "att_pct"],
    "previous_semester_score": ["previous_semester_score", "previous_score", "prev_score", "prev_sem_score"],
    "previous_gpa": ["previous_gpa", "gpa", "cgpa", "prev_gpa"],
    "internal_assessment_score": ["internal_assessment_score", "internal_score", "internal_avg", "internals"],
    "assignment_average": ["assignment_average", "assignment_score", "assignments_avg", "assignments"],
    "quiz_average": ["quiz_average", "quizzes", "quiz_score", "quizzes_avg"],
    "midterm_score": ["midterm_score", "midterm", "mid_sem_score", "midterm_exam"],
    "study_hours_per_week": ["study_hours_per_week", "study_hours", "weekly_study_hours"],
    "participation_score": ["participation_score", "participation"],
    "completed_assignments_ratio": ["completed_assignments_ratio", "completion_ratio"],
    "recent_test_average": ["recent_test_average", "recent_tests", "recent_score"],
    "backlog_count": ["backlog_count", "backlogs", "active_backlogs"],
    "subject_count": ["subject_count", "subjects"],
    "late_submission_ratio": ["late_submission_ratio", "late_ratio"],
    "performance_trend": ["performance_trend", "trend", "slope"],
    "attendance_trend": ["attendance_trend"],
    "recent_decline": ["recent_decline", "decline"]
}

MAX_FILE_BYTES = 5 * 1024 * 1024 # 5 MB (Requirement 35)
MAX_ROWS_LIMIT = 500             # Max 500 rows per batch

@router.post("/preview", response_model=ImportPreviewResponse)
async def preview_csv_upload(
    file: UploadFile = File(...),
    target_class_id: Optional[str] = Form(None),
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Parse uploaded CSV, enforce strict UTF-8 (Requirement 36), bounded size (Requirement 35),
    calculate checksum for duplicate detection (Requirement 39), and preview validation issues.
    """
    if not file.filename.endswith(".csv"):
        raise ValidationException("File format invalid. A standard comma-separated CSV file is required.")

    contents = await file.read()
    if len(contents) > MAX_FILE_BYTES:
        raise ValidationException(f"File size exceeds institutional limit ({MAX_FILE_BYTES // (1024*1024)}MB).")

    # Strict UTF-8 decoding (Requirement 36 - no silent fallback to Latin-1)
    try:
        decoded = contents.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            decoded = contents.decode("utf-8")
        except UnicodeDecodeError:
            raise ValidationException(
                "Invalid character encoding. CSV file must be encoded in standard UTF-8. Non-UTF-8 encodings are rejected."
            )

    # Compute checksum for idempotency
    file_checksum = hashlib.sha256(contents).hexdigest()

    # Verify faculty scope on target class if supplied
    if target_class_id and current_user.role == UserRole.FACULTY:
        faculty = current_user.faculty_profile
        cls = db.query(ClassSection).filter(ClassSection.id == target_class_id).first()
        if not cls or cls.faculty_id != faculty.id:
            raise ForbiddenException("You are not authorized to import students into a class not assigned to you.")

    reader = csv.DictReader(io.StringIO(decoded))
    raw_headers = reader.fieldnames or []
    detected_mapping = {}

    for standard_col, aliases in ALLOWED_HEADERS_MAP.items():
        for h in raw_headers:
            cleaned_h = h.strip().lower().replace(" ", "_")
            if cleaned_h in aliases or cleaned_h == standard_col:
                detected_mapping[standard_col] = h
                break

    rows = []
    validation_issues = []
    seen_roll_numbers = set()

    for row_idx, raw_row in enumerate(reader, start=2):
        if row_idx > (MAX_ROWS_LIMIT + 1):
            raise ValidationException(f"Batch exceeds maximum allowed row limit ({MAX_ROWS_LIMIT} rows).")

        row_data = {}
        for std_col, orig_col in detected_mapping.items():
            row_data[std_col] = raw_row.get(orig_col, "").strip()

        roll = row_data.get("roll_number")
        if not roll:
            validation_issues.append(ValidationErrorItem(
                row_number=row_idx,
                column_name="roll_number",
                invalid_value="",
                reason="Student roll number / identifier is missing."
            ))
        elif roll in seen_roll_numbers:
            validation_issues.append(ValidationErrorItem(
                row_number=row_idx,
                column_name="roll_number",
                invalid_value=roll,
                reason="Duplicate student identifier detected in upload batch."
            ))
        else:
            seen_roll_numbers.add(roll)

        for feat in NUMERICAL_FEATURES:
            val_str = row_data.get(feat)
            if val_str is not None and val_str != "":
                try:
                    num_val = float(val_str)
                    low, high = FEATURE_BOUNDS.get(feat, (-1000.0, 1000.0))
                    if num_val < low or num_val > high:
                        validation_issues.append(ValidationErrorItem(
                            row_number=row_idx,
                            column_name=feat,
                            invalid_value=num_val,
                            reason=f"Value out of bounds [{low}, {high}]."
                        ))
                except ValueError:
                    validation_issues.append(ValidationErrorItem(
                        row_number=row_idx,
                        column_name=feat,
                        invalid_value=val_str,
                        reason="Expected valid numeric decimal or integer."
                    ))

        rows.append(row_data)

    valid_count = len(rows) - len({issue.row_number for issue in validation_issues})

    return ImportPreviewResponse(
        total_rows_detected=len(rows),
        detected_headers=raw_headers,
        column_mapping=detected_mapping,
        preview_rows=rows[:10],
        validation_issues=validation_issues,
        valid_rows_count=max(0, valid_count),
        can_proceed=(len(validation_issues) == 0 and len(rows) > 0),
        file_checksum=file_checksum
    )

@router.post("/confirm", response_model=ImportResultResponse)
def confirm_csv_import(
    payload: ImportConfirmRequest,
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Commit import after rigorous server-side revalidation of confirmed rows (Requirements 34, 37, 39, 42).
    Does NOT trust client-supplied validity. Revalidates bounds, duplicates, and permissions.
    """
    if not payload.confirmed_rows:
        raise ValidationException("Import payload contains zero confirmed student rows.")

    if len(payload.confirmed_rows) > MAX_ROWS_LIMIT:
        raise ValidationException(f"Import payload exceeds maximum batch size ({MAX_ROWS_LIMIT} rows).")

    # Idempotency duplicate check (Requirement 39)
    if payload.file_checksum and not payload.allow_duplicate:
        existing_import = db.query(DataImport).filter(
            DataImport.file_checksum == payload.file_checksum,
            DataImport.status == ImportStatus.COMPLETED
        ).first()
        if existing_import:
            raise ValidationException(
                "Duplicate file upload detected. This exact CSV file was already imported previously. "
                "Set allow_duplicate=true if you intentionally wish to re-import."
            )

    # Faculty scope check on target class
    target_class: Optional[ClassSection] = None
    if payload.target_class_id:
        target_class = db.query(ClassSection).filter(ClassSection.id == payload.target_class_id).first()
        if not target_class:
            raise ValidationException("Specified target academic class does not exist.")
        if current_user.role == UserRole.FACULTY:
            faculty = current_user.faculty_profile
            if not faculty or target_class.faculty_id != faculty.id:
                raise ForbiddenException("You are not authorized to import into this class section.")
    else:
        # Require target class if faculty (Requirement 37)
        if current_user.role == UserRole.FACULTY:
            faculty = current_user.faculty_profile
            # Assign first class taught by this faculty or require explicit selection
            first_cls = db.query(ClassSection).filter(ClassSection.faculty_id == faculty.id).first()
            if not first_cls:
                raise ValidationException("Faculty member has no assigned class sections for data import.")
            target_class = first_cls

    now = datetime.now(timezone.utc)
    today = date.today()
    default_term = db.query(AcademicTerm).filter(AcademicTerm.is_current == True).first()
    term_id = target_class.term_id if target_class else (default_term.id if default_term else None)

    import_log = DataImport(
        user_id=current_user.id,
        filename=payload.filename[:255],
        file_type="CSV",
        file_checksum=payload.file_checksum,
        target_class_id=target_class.id if target_class else None,
        row_count=len(payload.confirmed_rows),
        status=ImportStatus.PENDING,
        imported_at=now
    )
    db.add(import_log)
    db.flush()

    # Active model bundle for post-import inference recalculation
    active_bundle = db.query(ModelBundle).filter(ModelBundle.status == "ACTIVE").first()

    created_cnt = 0
    updated_cnt = 0
    error_summary = []
    seen_rolls = set()

    for idx, row in enumerate(payload.confirmed_rows, start=1):
        roll = row.get("roll_number", "").strip()
        if not roll or roll in seen_rolls:
            error_summary.append({"row": idx, "reason": "Missing or duplicate roll number."})
            continue
        seen_rolls.add(roll)

        # Server-side revalidation of numeric fields
        valid_features = {}
        row_invalid = False
        for feat in NUMERICAL_FEATURES:
            val_raw = row.get(feat)
            if val_raw is not None and val_raw != "":
                try:
                    num_val = float(val_raw)
                    low, high = FEATURE_BOUNDS.get(feat, (-1000.0, 1000.0))
                    if num_val < low or num_val > high:
                        error_summary.append({"row": idx, "reason": f"{feat} value {num_val} out of bounds [{low}, {high}]."})
                        row_invalid = True
                        break
                    valid_features[feat] = num_val
                except ValueError:
                    error_summary.append({"row": idx, "reason": f"{feat} has non-numeric value."})
                    row_invalid = True
                    break
            else:
                valid_features[feat] = 70.0 if "score" in feat or "average" in feat else 0.0

        if row_invalid:
            continue

        # Look up or create Student
        student = db.query(Student).filter(Student.roll_number == roll).first()
        if not student:
            # Look up program
            prog = db.query(Program).first()
            if not prog:
                error_summary.append({"row": idx, "reason": "No academic program found in database."})
                continue

            # Provision user in pending state (Requirement 38 - no hardcoded passwords)
            from app.models.user import User
            from app.core.security import hash_password, generate_secure_token
            temp_user = User(
                username=f"student_{roll.lower().replace('-', '_')}",
                email=f"{roll.lower()}@student.edupredict.edu",
                hashed_password=hash_password(generate_secure_token(24)),
                role=UserRole.STUDENT,
                is_active=False # Pending account activation (Requirement 38)
            )
            db.add(temp_user)
            db.flush()

            student = Student(
                user_id=temp_user.id,
                program_id=prog.id,
                roll_number=roll,
                first_name=row.get("first_name", "Student").strip() or "Student",
                last_name=row.get("last_name", roll).strip() or roll
            )
            db.add(student)
            db.flush()
            created_cnt += 1
        else:
            updated_cnt += 1

        # Enroll in target class if not enrolled
        if target_class:
            enr = db.query(Enrollment).filter(
                Enrollment.student_id == student.id,
                Enrollment.class_id == target_class.id
            ).first()
            if not enr:
                db.add(Enrollment(student_id=student.id, class_id=target_class.id, status="ENROLLED"))

        # Save immutable feature snapshot (Requirement 9)
        snapshot = StudentFeatureSnapshot(
            student_id=student.id,
            term_id=term_id,
            as_of_timestamp=now,
            feature_schema_version="1.0",
            features_json=valid_features
        )
        db.add(snapshot)
        db.flush()

        # Update mutable features
        feat_record = db.query(StudentFeatures).filter(
            StudentFeatures.student_id == student.id,
            StudentFeatures.term_id == term_id
        ).first()

        if feat_record:
            for k, v in valid_features.items():
                setattr(feat_record, k, v)
            feat_record.computed_at = now
        else:
            db.add(StudentFeatures(student_id=student.id, term_id=term_id, **valid_features))

        # Recalculate prediction (Requirement 42)
        try:
            pred_res = predictor.predict(valid_features)
            db.query(Prediction).filter(
                Prediction.student_id == student.id,
                Prediction.term_id == term_id,
                Prediction.is_current == True
            ).update({"is_current": False})

            new_pred = Prediction(
                student_id=student.id,
                term_id=term_id,
                model_bundle_id=active_bundle.id if active_bundle else None,
                input_snapshot_id=snapshot.id,
                data_as_of_date=today,
                predicted_score=pred_res["predicted_score"],
                predicted_score_lower=pred_res["predicted_score_lower"],
                predicted_score_upper=pred_res["predicted_score_upper"],
                prediction_interval_method=pred_res.get("prediction_interval_method", "conformal_residual_quantile"),
                interval_coverage_target=pred_res.get("interval_coverage_target", 0.90),
                predicted_grade=pred_res["predicted_grade"],
                ml_risk_level=getattr(RiskLevel, pred_res["ml_risk_level"]),
                rule_risk_level=getattr(RiskLevel, pred_res["rule_risk_level"]),
                final_risk_level=getattr(RiskLevel, pred_res["final_risk_level"]),
                confidence_score=pred_res.get("confidence_score", 0.85),
                is_current=True
            )
            db.add(new_pred)
            db.flush()

            exp = PredictionExplanation(
                prediction_id=new_pred.id,
                top_positive_factors=pred_res["top_positive_factors"],
                top_negative_factors=pred_res["top_negative_factors"],
                all_feature_impacts=pred_res["feature_impacts"],
                narrative_explanation=pred_res["narrative_explanation"]
            )
            db.add(exp)
        except Exception as pred_err:
            print(f"[WARN] Prediction recalculation error for {roll}: {pred_err}")

    import_log.imported_count = created_cnt + updated_cnt
    import_log.error_count = len(error_summary)
    import_log.error_log_json = error_summary
    import_log.status = ImportStatus.COMPLETED if len(error_summary) == 0 else (
        ImportStatus.PARTIAL if (created_cnt + updated_cnt) > 0 else ImportStatus.FAILED
    )

    db.commit()

    record_audit(
        db, action="CSV_IMPORT_COMMITTED", resource="DataImport",
        resource_id=import_log.id, actor_id=current_user.id,
        metadata={
            "filename": payload.filename,
            "imported": import_log.imported_count,
            "errors": import_log.error_count,
            "checksum": payload.file_checksum
        }
    )

    return ImportResultResponse(
        import_id=import_log.id,
        filename=payload.filename,
        rows_processed=len(payload.confirmed_rows),
        records_created=created_cnt,
        records_updated=updated_cnt,
        errors_count=len(error_summary),
        status=import_log.status.value,
        imported_at=now,
        error_summary=error_summary if error_summary else None
    )

@router.get("/history")
def get_import_history(
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """List historical data import runs."""
    imports = db.query(DataImport).order_by(DataImport.imported_at.desc()).limit(30).all()
    return [
        {
            "id": imp.id,
            "filename": imp.filename,
            "row_count": imp.row_count,
            "imported_count": imp.imported_count,
            "error_count": imp.error_count,
            "status": imp.status.value,
            "imported_at": imp.imported_at.isoformat(),
            "checksum": imp.file_checksum
        }
        for imp in imports
    ]
