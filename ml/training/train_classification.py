import os
import json
import time
import hashlib
import joblib
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    brier_score_loss
)

from ml.features.schema import (
    NUMERICAL_FEATURES,
    CLASSIFICATION_TARGET,
    FEATURE_SCHEMA_VERSION,
    RISK_LEVEL_MAP,
    RISK_LEVEL_REVERSE_MAP
)

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def train_classification_models(
    data_path: str = "ml/data/training_data.csv",
    output_dir: str = "ml/artifacts/bundles/v1.0.0",
    dataset_version: str = "ds_v1.0.0_synthetic",
    seed: int = 42
):
    """
    Train and calibrate candidate risk classification models (Requirements 48, 51, 52).
    Uses StratifiedKFold cross-validation for model selection, applies probability calibration,
    and measures Brier score and HIGH-risk sensitivity on untouched held-out test set.
    """
    print(f"[CLASSIFICATION] Loading dataset from {data_path} (Version: {dataset_version}, Seed: {seed})...")
    df = pd.read_csv(data_path)

    X = df[NUMERICAL_FEATURES]
    y_raw = df[CLASSIFICATION_TARGET]

    # Map string labels to numeric integers if necessary
    if y_raw.dtype == object or isinstance(y_raw.iloc[0], str):
        y = y_raw.map(RISK_LEVEL_REVERSE_MAP)
    else:
        y = y_raw

    # 1. Stratified Zero-Leakage Split (80% Train, 20% Held-Out Test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=seed, stratify=y
    )

    # 2. Scaler fitted strictly on training data
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 3. Candidate Classifiers
    candidates = {
        "LogisticRegression": LogisticRegression(max_iter=1000, random_state=seed),
        "RandomForestClassifier": RandomForestClassifier(n_estimators=120, max_depth=8, min_samples_leaf=3, random_state=seed, n_jobs=-1),
        "GradientBoostingClassifier": GradientBoostingClassifier(n_estimators=120, max_depth=4, learning_rate=0.08, min_samples_leaf=3, random_state=seed)
    }

    # 4. Stratified 5-Fold Cross-Validation on TRAIN Fold Only (Model Selection - Requirement 48)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    cv_scores = {}

    print("\n--- 5-Fold Stratified Cross-Validation on Training Fold ---")
    for name, model in candidates.items():
        fold_f1s = []
        for train_idx, val_idx in skf.split(X_train, y_train):
            X_tr, X_val = X_train.iloc[train_idx], X_train.iloc[val_idx]
            y_tr, y_val = y_train.iloc[train_idx], y_train.iloc[val_idx]

            if "Logistic" in name:
                f_scaler = StandardScaler()
                X_tr_s = f_scaler.fit_transform(X_tr)
                X_val_s = f_scaler.transform(X_val)
                model.fit(X_tr_s, y_tr)
                preds = model.predict(X_val_s)
            else:
                model.fit(X_tr, y_tr)
                preds = model.predict(X_val)

            fold_f1s.append(f1_score(y_val, preds, average="macro"))

        mean_cv_f1 = float(np.mean(fold_f1s))
        cv_scores[name] = mean_cv_f1
        print(f"[{name}] 5-Fold CV Macro F1: {mean_cv_f1:.3f}")

    # Select champion based strictly on internal CV score
    best_candidate_name = max(cv_scores, key=cv_scores.get)
    print(f"\n[SELECTION] Champion selected via internal CV: {best_candidate_name} (CV Macro F1: {cv_scores[best_candidate_name]:.3f})")

    base_champion = candidates[best_candidate_name]

    # 5. Probability Calibration using CalibratedClassifierCV (Requirement 52)
    print(f"[CALIBRATION] Calibrating class probabilities using isotonic calibration on {best_candidate_name}...")
    start_fit = time.time()
    if "Logistic" in best_candidate_name:
        calibrated_model = CalibratedClassifierCV(estimator=base_champion, method="sigmoid", cv=3)
        calibrated_model.fit(X_train_scaled, y_train)
        test_preds = calibrated_model.predict(X_test_scaled)
        test_probs = calibrated_model.predict_proba(X_test_scaled)
    else:
        calibrated_model = CalibratedClassifierCV(estimator=base_champion, method="isotonic", cv=3)
        calibrated_model.fit(X_train, y_train)
        test_preds = calibrated_model.predict(X_test)
        test_probs = calibrated_model.predict_proba(X_test)
    fit_duration = round(time.time() - start_fit, 3)

    # 6. Final Evaluation on Untouched Held-Out Test Set (Requirement 51)
    acc = float(accuracy_score(y_test, test_preds))
    macro_p = float(precision_score(y_test, test_preds, average="macro", zero_division=0))
    macro_r = float(recall_score(y_test, test_preds, average="macro", zero_division=0))
    macro_f1 = float(f1_score(y_test, test_preds, average="macro", zero_division=0))
    weighted_f1 = float(f1_score(y_test, test_preds, average="weighted", zero_division=0))

    # HIGH-Risk (Class 2) Specific Recall and Precision (Requirement 51)
    high_risk_idx = 2
    high_risk_mask = (y_test == high_risk_idx)
    high_risk_recall = float(np.sum((test_preds == high_risk_idx) & high_risk_mask) / max(np.sum(high_risk_mask), 1))
    high_risk_pred_mask = (test_preds == high_risk_idx)
    high_risk_precision = float(np.sum((test_preds == high_risk_idx) & high_risk_mask) / max(np.sum(high_risk_pred_mask), 1))

    cm = confusion_matrix(y_test, test_preds).tolist()

    # Brier Score Calibration Quality Measure (Requirement 52)
    # Multiclass Brier score: mean squared difference across all one-hot encoded classes
    y_test_onehot = np.zeros((len(y_test), 3))
    for i, val in enumerate(y_test):
        y_test_onehot[i, int(val)] = 1.0
    multiclass_brier = float(np.mean(np.sum((test_probs - y_test_onehot) ** 2, axis=1)))

    print(f"\n--- Final Held-Out Test Set Evaluation (N={len(y_test)}) ---")
    print(f"Accuracy: {acc:.3f} | Macro F1: {macro_f1:.3f} | Weighted F1: {weighted_f1:.3f}")
    print(f"HIGH-Risk Recall: {high_risk_recall:.3f} | HIGH-Risk Precision: {high_risk_precision:.3f}")
    print(f"Multiclass Brier Score: {multiclass_brier:.4f} (lower is better calibrated)")

    # 7. Export Artifacts
    os.makedirs(output_dir, exist_ok=True)
    clf_model_file = os.path.join(output_dir, "classification_model.joblib")
    metrics_file = os.path.join(output_dir, "classification_metrics.json")

    joblib.dump(calibrated_model, clf_model_file)

    metrics_payload = {
        "model_name": best_candidate_name,
        "is_calibrated": True,
        "calibration_method": "isotonic" if "Logistic" not in best_candidate_name else "sigmoid",
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "dataset_version": dataset_version,
        "seed": seed,
        "cv_metric": "Macro F1",
        "cv_macro_f1": round(cv_scores[best_candidate_name], 3),
        "cv_scores_all_candidates": {k: round(v, 3) for k, v in cv_scores.items()},
        "test_accuracy": round(acc, 3),
        "test_macro_precision": round(macro_p, 3),
        "test_macro_recall": round(macro_r, 3),
        "test_macro_f1": round(macro_f1, 3),
        "test_weighted_f1": round(weighted_f1, 3),
        "high_risk_recall": round(high_risk_recall, 3),
        "high_risk_precision": round(high_risk_precision, 3),
        "multiclass_brier_score": round(multiclass_brier, 4),
        "confusion_matrix": cm,
        "training_time_seconds": fit_duration,
        "artifact_checksum": compute_sha256(clf_model_file),
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    with open(metrics_file, "w") as f:
        json.dump(metrics_payload, f, indent=2)

    print(f"\n[SUCCESS] Classification bundle artifacts written to {output_dir}")
    return metrics_payload

if __name__ == "__main__":
    train_classification_models()
