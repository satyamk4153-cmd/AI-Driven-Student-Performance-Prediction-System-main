import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple, Optional
from ml.features.schema import NUMERICAL_FEATURES, FEATURE_DISPLAY_NAMES

class ExplainabilityEngine:
    def __init__(
        self,
        explainer_path: str = "ml/artifacts/regression/v1/explainer.joblib",
        model_path: str = "ml/artifacts/regression/v1/model.joblib",
        scaler_path: Optional[str] = None
    ):
        self.explainer = None
        self.model = None
        self.scaler = None
        if os.path.exists(explainer_path):
            try:
                self.explainer = joblib.load(explainer_path)
            except Exception as e:
                print(f"[WARN] Failed to load SHAP explainer: {e}")
        if os.path.exists(model_path):
            try:
                self.model = joblib.load(model_path)
            except Exception as e:
                print(f"[WARN] Failed to load regression model for fallback explainer: {e}")
        if scaler_path and os.path.exists(scaler_path):
            try:
                self.scaler = joblib.load(scaler_path)
            except Exception as e:
                print(f"[WARN] Failed to load scaler for explainer: {e}")

    def compute_local_attribution(self, feature_dict: Dict[str, float]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, float]]:
        """
        Compute local feature attribution for a single student profile.
        Returns:
            top_positive: List of factors supporting performance
            top_negative: List of factors lowering performance
            all_impacts: Dictionary of all feature SHAP impact values
        """
        row_df = pd.DataFrame([feature_dict])[NUMERICAL_FEATURES]
        shap_values = None

        if self.explainer is not None:
            try:
                explainer_cls = self.explainer.__class__.__name__
                if "Linear" in explainer_cls and self.scaler is not None:
                    scaled_df = self.scaler.transform(row_df)
                    raw_shap = self.explainer(scaled_df)
                else:
                    raw_shap = self.explainer(row_df)

                if hasattr(raw_shap, "values"):
                    vals = raw_shap.values
                    if len(vals.shape) == 2:
                        shap_values = vals[0]
                    elif len(vals.shape) == 1:
                        shap_values = vals
            except Exception as e:
                print(f"[WARN] SHAP execution encountered exception, using heuristic fallback: {e}")

        # Fallback to feature importance / relative divergence if SHAP explainer is unavailable
        if shap_values is None:
            shap_values = []
            # Reference baseline medians
            reference_medians = {
                "attendance_percentage": 75.0,
                "previous_semester_score": 70.0,
                "previous_gpa": 7.0,
                "internal_assessment_score": 70.0,
                "assignment_average": 72.0,
                "quiz_average": 68.0,
                "midterm_score": 68.0,
                "study_hours_per_week": 12.0,
                "participation_score": 70.0,
                "completed_assignments_ratio": 0.85,
                "recent_test_average": 68.0,
                "backlog_count": 0.0,
                "subject_count": 5.0,
                "late_submission_ratio": 0.15,
                "performance_trend": 0.0,
                "attendance_trend": 0.0,
                "recent_decline": 0.0
            }
            for feat in NUMERICAL_FEATURES:
                val = feature_dict.get(feat, reference_medians.get(feat, 0.0))
                ref = reference_medians.get(feat, 0.0)
                diff = val - ref
                # Positive delta is bad for backlogs, late submissions
                if feat in ["backlog_count", "late_submission_ratio"]:
                    impact = -diff * 3.0
                else:
                    impact = diff * 0.15
                shap_values.append(impact)
            shap_values = np.array(shap_values)

        all_impacts = {}
        factors = []

        for feat, impact in zip(NUMERICAL_FEATURES, shap_values):
            imp_float = float(np.round(impact, 2))
            all_impacts[feat] = imp_float
            factors.append({
                "feature": feat,
                "display_name": FEATURE_DISPLAY_NAMES.get(feat, feat),
                "value": float(np.round(feature_dict.get(feat, 0.0), 2)),
                "impact": imp_float
            })

        # Separate positive (protective) and negative (risk) factors
        positive_factors = [f for f in factors if f["impact"] > 0]
        negative_factors = [f for f in factors if f["impact"] < 0]

        positive_factors.sort(key=lambda x: abs(x["impact"]), reverse=True)
        negative_factors.sort(key=lambda x: abs(x["impact"]), reverse=True)

        return positive_factors[:4], negative_factors[:4], all_impacts
