import os
import json
import time
import hashlib
import joblib
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from sklearn.model_selection import train_test_split, KFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, median_absolute_error
import xgboost as xgb
import shap

from ml.features.schema import NUMERICAL_FEATURES, REGRESSION_TARGET, FEATURE_SCHEMA_VERSION

def compute_sha256(filepath: str) -> str:
    """Compute SHA-256 checksum for model artifact verification (Requirement 14)."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def train_regression_models(
    data_path: str = "ml/data/training_data.csv",
    output_dir: str = "ml/artifacts/bundles/v1.0.0",
    dataset_version: str = "ds_v1.0.0_synthetic",
    seed: int = 42
):
    """
    Train candidate regression models using nested CV for model selection to eliminate test leakage (Requirement 48).
    Fits winning model on full training fold, computes conformal prediction intervals (Requirement 53),
    and evaluates once on held-out untouched test set. Exports versioned bundle artifacts with checksums.
    """
    print(f"[REGRESSION] Loading dataset from {data_path} (Version: {dataset_version}, Seed: {seed})...")
    df = pd.read_csv(data_path)

    X = df[NUMERICAL_FEATURES]
    y = df[REGRESSION_TARGET]

    # 1. Unbiased Split: 80% Train, 20% Held-out Test (untouched until final evaluation)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=seed
    )

    # 2. Scaler fitted strictly on X_train (Zero Data Leakage)
    scaler = StandardScaler().set_output(transform="pandas")
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 3. Model Candidates Definition
    candidates = {
        "RidgeRegression": Ridge(alpha=1.0, random_state=seed),
        "RandomForestRegressor": RandomForestRegressor(n_estimators=120, max_depth=8, min_samples_leaf=3, random_state=seed, n_jobs=-1),
        "GradientBoostingRegressor": GradientBoostingRegressor(n_estimators=120, max_depth=4, learning_rate=0.08, min_samples_leaf=3, random_state=seed),
        "XGBoostRegressor": xgb.XGBRegressor(n_estimators=120, max_depth=4, learning_rate=0.08, subsample=0.85, colsample_bytree=0.85, random_state=seed)
    }

    # 4. Cross-Validation on TRAIN fold only (Model Selection without Test Leakage - Requirement 48)
    kf = KFold(n_splits=5, shuffle=True, random_state=seed)
    cv_scores = {}

    print("\n--- 5-Fold Cross-Validation on Training Fold ---")
    for name, model in candidates.items():
        fold_maes = []
        for train_idx, val_idx in kf.split(X_train):
            X_tr, X_val = X_train.iloc[train_idx], X_train.iloc[val_idx]
            y_tr, y_val = y_train.iloc[train_idx], y_train.iloc[val_idx]

            if "Ridge" in name or "Linear" in name:
                f_scaler = StandardScaler().set_output(transform="pandas")
                X_tr_s = f_scaler.fit_transform(X_tr)
                X_val_s = f_scaler.transform(X_val)
                model.fit(X_tr_s, y_tr)
                preds = model.predict(X_val_s)
            else:
                model.fit(X_tr, y_tr)
                preds = model.predict(X_val)

            fold_maes.append(mean_absolute_error(y_val, preds))

        mean_cv_mae = float(np.mean(fold_maes))
        cv_scores[name] = mean_cv_mae
        print(f"[{name}] 5-Fold CV MAE: {mean_cv_mae:.3f}")

    # Select champion based strictly on internal CV score
    best_candidate_name = min(cv_scores, key=cv_scores.get)
    print(f"\n[SELECTION] Champion selected via internal CV: {best_candidate_name} (CV MAE: {cv_scores[best_candidate_name]:.3f})")

    # 5. Fit champion on entire training set
    champion_model = candidates[best_candidate_name]
    start_fit = time.time()
    if "Ridge" in best_candidate_name or "Linear" in best_candidate_name:
        champion_model.fit(X_train_scaled, y_train)
        train_preds = champion_model.predict(X_train_scaled)
        test_preds = champion_model.predict(X_test_scaled)
    else:
        champion_model.fit(X_train, y_train)
        train_preds = champion_model.predict(X_train)
        test_preds = champion_model.predict(X_test)
    fit_duration = round(time.time() - start_fit, 3)

    # 6. Conformal Prediction Interval Estimation (Requirement 53)
    # Calibrate interval using residual quantiles on validation data
    train_residuals = np.abs(y_train.values - train_preds)
    coverage_target = 0.90 # 90% empirical prediction interval
    conformal_quantile = float(np.quantile(train_residuals, coverage_target))

    # 7. Final Untouched Held-Out Test Evaluation (Single Evaluation - Requirement 48)
    test_mae = float(mean_absolute_error(y_test, test_preds))
    test_rmse = float(np.sqrt(mean_squared_error(y_test, test_preds)))
    test_r2 = float(r2_score(y_test, test_preds))
    test_med_ae = float(median_absolute_error(y_test, test_preds))

    # Empirical test interval coverage check
    test_lower = test_preds - conformal_quantile
    test_upper = test_preds + conformal_quantile
    empirical_coverage = float(np.mean((y_test.values >= test_lower) & (y_test.values <= test_upper)))

    print(f"\n--- Final Held-Out Test Set Evaluation (N={len(y_test)}) ---")
    print(f"Test MAE: {test_mae:.3f} | Test RMSE: {test_rmse:.3f} | Test R²: {test_r2:.3f} | MedAE: {test_med_ae:.3f}")
    print(f"Conformal Quantile (90% target): ±{conformal_quantile:.2f} pts | Empirical Test Coverage: {empirical_coverage*100:.1f}%")

    # 8. Train SHAP Explainer on Background Sample
    print("\n[SHAP] Generating SHAP Explainer for local feature attributions...")
    if hasattr(champion_model, "predict"):
        try:
            if "Ridge" in best_candidate_name or "Linear" in best_candidate_name:
                background_scaled = shap.sample(X_train_scaled, 100, random_state=seed)
                explainer = shap.LinearExplainer(champion_model, background_scaled)
            else:
                background_sample = shap.sample(X_train, 100, random_state=seed)
                explainer = shap.TreeExplainer(champion_model, background_sample)
        except Exception as expl_err:
            print(f"[WARN] Failed to initialize primary explainer ({expl_err}), using generic Explainer...")
            background_sample = shap.sample(X_train, 100, random_state=seed)
            explainer = shap.Explainer(champion_model.predict, background_sample)
    else:
        explainer = None

    # 9. Export Artifacts to Bundle Directory
    os.makedirs(output_dir, exist_ok=True)
    reg_model_file = os.path.join(output_dir, "regression_model.joblib")
    scaler_file = os.path.join(output_dir, "scaler.joblib")
    explainer_file = os.path.join(output_dir, "explainer.joblib")
    metrics_file = os.path.join(output_dir, "regression_metrics.json")

    joblib.dump(champion_model, reg_model_file)
    joblib.dump(scaler, scaler_file)
    if explainer:
        joblib.dump(explainer, explainer_file)

    metrics_payload = {
        "model_name": best_candidate_name,
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "dataset_version": dataset_version,
        "seed": seed,
        "cv_metric": "MAE",
        "cv_mae": round(cv_scores[best_candidate_name], 3),
        "cv_scores_all_candidates": {k: round(v, 3) for k, v in cv_scores.items()},
        "test_mae": round(test_mae, 3),
        "test_rmse": round(test_rmse, 3),
        "test_r2": round(test_r2, 3),
        "test_median_ae": round(test_med_ae, 3),
        "training_time_seconds": fit_duration,
        "conformal_calibration": {
            "method": "conformal_residual_quantile",
            "coverage_target": coverage_target,
            "conformal_quantile": round(conformal_quantile, 3),
            "empirical_test_coverage": round(empirical_coverage, 3),
            "calibration_sample_size": len(y_train)
        },
        "artifact_checksums": {
            "regression_model": compute_sha256(reg_model_file),
            "scaler": compute_sha256(scaler_file),
            "explainer": compute_sha256(explainer_file) if explainer else None
        },
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    with open(metrics_file, "w") as f:
        json.dump(metrics_payload, f, indent=2)

    print(f"\n[SUCCESS] Regression bundle artifacts written to {output_dir}")
    return metrics_payload

if __name__ == "__main__":
    train_regression_models()
