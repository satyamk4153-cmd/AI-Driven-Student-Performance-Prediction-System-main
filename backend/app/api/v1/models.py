import os
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, UserRole
from app.models.prediction import ModelBundle, ModelVersion, ModelStatus
from app.schemas.admin import ModelBundleResponse, ModelVersionResponse
from app.schemas.common import MessageResponse
from app.core.exceptions import NotFoundException, ValidationException
from app.api.deps import require_role, record_audit
from ml.inference.predictor import predictor, verify_file_checksum
from app.core.config import settings

router = APIRouter(prefix="/models", tags=["Model Administration"])

@router.get("", response_model=List[ModelBundleResponse])
def list_model_bundles(
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    List all registered unified ML model bundles, deployment status, and validation benchmarks (Requirements 11, 110).
    """
    bundles = db.query(ModelBundle).order_by(ModelBundle.trained_at.desc()).all()
    results = []
    for b in bundles:
        results.append(ModelBundleResponse(
            id=b.id,
            version_tag=b.version_tag,
            feature_schema_version=b.feature_schema_version,
            training_dataset_version=b.training_dataset_version,
            dataset_type=b.dataset_type,
            status=b.status.value,
            metrics=b.metrics_json or {},
            calibration_metadata=b.calibration_metadata,
            trained_at=b.trained_at,
            activated_at=b.activated_at,
            training_notes=b.training_notes,
            is_active=(b.status == ModelStatus.ACTIVE)
        ))
    return results

@router.get("/{id}", response_model=ModelBundleResponse)
def get_model_bundle_details(
    id: str = Path(...),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Retrieve detailed validation metrics, calibration parameters, and artifacts for a model bundle."""
    b = db.query(ModelBundle).filter(ModelBundle.id == id).first()
    if not b:
        raise NotFoundException("ModelBundle", id)

    return ModelBundleResponse(
        id=b.id,
        version_tag=b.version_tag,
        feature_schema_version=b.feature_schema_version,
        training_dataset_version=b.training_dataset_version,
        dataset_type=b.dataset_type,
        status=b.status.value,
        metrics=b.metrics_json or {},
        calibration_metadata=b.calibration_metadata,
        trained_at=b.trained_at,
        activated_at=b.activated_at,
        training_notes=b.training_notes,
        is_active=(b.status == ModelStatus.ACTIVE)
    )

@router.post("/{id}/activate", response_model=MessageResponse)
def activate_model_bundle(
    id: str = Path(...),
    allow_synthetic: bool = Query(False),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Model Activation Workflow with Strict Pre-Activation Validation Gate (Requirements 12, 13, 14, 111, 174).
    1. Checks artifact file existence and verifies SHA-256 checksums.
    2. Runs a dry-run inference test with a sample feature vector.
    3. Blocks synthetic demo models in production unless explicitly authorized.
    4. Updates database status and invalidates/reloads the predictor cache.
    """
    bundle = db.query(ModelBundle).filter(ModelBundle.id == id).first()
    if not bundle:
        raise NotFoundException("ModelBundle", id)

    # Production safeguard against accidental synthetic demo model activation (Requirement 174)
    if settings.is_production and bundle.dataset_type == "SYNTHETIC" and not allow_synthetic:
        raise ValidationException(
            "Production Safety Guard: Cannot activate a SYNTHETIC demonstration model in a production environment "
            "without explicit administrative confirmation (allow_synthetic=true)."
        )

    # Artifact integrity verification (Requirements 13, 14)
    reg_path = bundle.regression_model_artifact
    clf_path = bundle.classification_model_artifact

    if not os.path.isabs(reg_path):
        reg_path = os.path.join(os.getcwd(), reg_path)
    if not os.path.isabs(clf_path):
        clf_path = os.path.join(os.getcwd(), clf_path)

    if not os.path.exists(reg_path):
        raise ValidationException(f"Validation Gate Failure: Regression artifact missing at {reg_path}")
    if not os.path.exists(clf_path):
        raise ValidationException(f"Validation Gate Failure: Classification artifact missing at {clf_path}")

    # Checksum integrity
    if bundle.regression_artifact_checksum and not verify_file_checksum(reg_path, bundle.regression_artifact_checksum):
        raise ValidationException("Validation Gate Failure: Regression artifact checksum mismatch. Artifact may be corrupted or modified.")
    if bundle.classification_artifact_checksum and not verify_file_checksum(clf_path, bundle.classification_artifact_checksum):
        raise ValidationException("Validation Gate Failure: Classification artifact checksum mismatch.")

    # Dry-run validation prediction test
    bundle_dir = os.path.dirname(reg_path)
    dry_ok, dry_msg = predictor.validate_bundle_dry_run(bundle_dir)
    if not dry_ok:
        raise ValidationException(f"Validation Gate Failure: Dry-run prediction failed: {dry_msg}")

    # Archive currently active bundles
    now = datetime.now(timezone.utc)
    db.query(ModelBundle).filter(
        ModelBundle.status == ModelStatus.ACTIVE
    ).update({"status": ModelStatus.ARCHIVED})

    # Activate selected bundle
    bundle.status = ModelStatus.ACTIVE
    bundle.activated_at = now
    bundle.activated_by = current_user.id
    db.commit()

    # Invalidate and reload runtime inference cache (Requirement 12)
    reload_success = predictor.reload_active_bundle(bundle_dir)

    record_audit(
        db, action="MODEL_BUNDLE_ACTIVATED", resource="ModelBundle",
        resource_id=bundle.id, actor_id=current_user.id,
        metadata={
            "version_tag": bundle.version_tag,
            "dataset_type": bundle.dataset_type,
            "cache_reloaded": reload_success
        }
    )

    return MessageResponse(
        message=f"Model bundle {bundle.version_tag} successfully validated, activated, and loaded into inference cache."
    )

@router.post("/{id}/rollback", response_model=MessageResponse)
def rollback_model_bundle(
    id: str = Path(...),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Roll back to a previously validated model bundle (Requirements 112, 176).
    """
    target_bundle = db.query(ModelBundle).filter(ModelBundle.id == id).first()
    if not target_bundle:
        raise NotFoundException("ModelBundle", id)

    now = datetime.now(timezone.utc)
    # Archive current
    db.query(ModelBundle).filter(
        ModelBundle.status == ModelStatus.ACTIVE
    ).update({"status": ModelStatus.ARCHIVED})

    target_bundle.status = ModelStatus.ACTIVE
    target_bundle.activated_at = now
    target_bundle.activated_by = current_user.id
    db.commit()

    bundle_dir = os.path.dirname(target_bundle.regression_model_artifact)
    predictor.reload_active_bundle(bundle_dir)

    record_audit(
        db, action="MODEL_BUNDLE_ROLLBACK", resource="ModelBundle",
        resource_id=target_bundle.id, actor_id=current_user.id,
        metadata={"reverted_to": target_bundle.version_tag}
    )

    return MessageResponse(message=f"Successfully rolled back active model to {target_bundle.version_tag}.")
