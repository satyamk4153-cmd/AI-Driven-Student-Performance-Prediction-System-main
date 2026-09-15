import os
import sys
from datetime import datetime, date, timedelta, timezone
import random
import numpy as np

# Ensure backend and ml directories are on sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
sys.path.insert(0, BASE_DIR)

from app.database import SessionLocal, engine, Base
from app.core.config import settings
from app.core.security import hash_password
from app.models import (
    User, UserRole, UserSession, PasswordResetToken, Department, Program, AcademicTerm,
    Faculty, Student, StudentStatus, Course, ClassSection, Enrollment,
    AttendanceRecord, AttendanceStatus, AssessmentRecord, AssessmentType,
    StudentFeatures, StudentFeatureSnapshot, ModelBundle, ModelVersion, ModelType, ModelStatus,
    Prediction, PredictionExplanation, RiskEvent, RiskLevel, Recommendation,
    RecommendationPriority, Intervention, InterventionType, InterventionStatus,
    InterventionOutcome, AuditLog, Notification, SystemSetting
)
from ml.inference.predictor import predictor, verify_file_checksum
from ml.features.feature_engineering import compute_linear_slope, compute_recent_decline

DEMO_AS_OF_DATE = date(2026, 9, 14) # Authoritative demo as-of date (Requirement 56, 150)

def seed_database():
    """
    Opt-in demo database seed script (Requirements 7, 56, 149, 150).
    Rejects execution if DEMO_MODE is False or APP_ENV=production.
    Generates zero-future-leakage academic logs strictly up to DEMO_AS_OF_DATE.
    """
    if settings.is_production or not settings.DEMO_MODE:
        raise RuntimeError(
            "[SECURITY VIOLATION] Demo database seeding is prohibited in production or when DEMO_MODE=False."
        )

    print(f"[SEED] Initializing demo data up to DEMO_AS_OF_DATE: {DEMO_AS_OF_DATE}...")
    
    # Safe table recreation in local development / demo mode
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    random.seed(42)
    np.random.seed(42)

    try:
        # Clear existing demo data cleanly in foreign key dependency order
        for tbl in reversed(Base.metadata.sorted_tables):
            db.execute(tbl.delete())
        db.commit()

        # 1. System Settings
        print("[SEED] Creating system settings...")
        settings_rows = [
            SystemSetting(
                key="institution_profile",
                value_json={
                    "name": "National Metropolitan University",
                    "code": "NMU-CAMPUS",
                    "academic_year": "2026-2027",
                    "contact_email": "provost@edupredict.edu"
                },
                description="General institutional identity configuration."
            ),
            SystemSetting(
                key="risk_thresholds",
                value_json={
                    "high_risk_max_score": 50.0,
                    "medium_risk_max_score": 65.0,
                    "attendance_critical_threshold": 65.0,
                    "attendance_warning_threshold": 75.0,
                    "steep_decline_threshold": -8.0
                },
                description="Configurable institutional thresholds for early warning alerts."
            ),
            SystemSetting(
                key="grading_scale",
                value_json={
                    "A+": [90.0, 100.0],
                    "A": [80.0, 89.9],
                    "B": [70.0, 79.9],
                    "C": [60.0, 69.9],
                    "D": [50.0, 59.9],
                    "F": [0.0, 49.9]
                },
                description="Letter grade classification thresholds."
            )
        ]
        db.add_all(settings_rows)

        # 2. Registered Unified ModelBundle (Requirement 11, 14)
        print("[SEED] Registering active ModelBundle in registry...")
        now = datetime.now(timezone.utc)
        model_bundle = ModelBundle(
            version_tag="bundle_v1.0.0",
            feature_schema_version="1.0",
            training_dataset_version="ds_v1.0.0_synthetic",
            preprocessing_version="1.0",
            dataset_type="SYNTHETIC",
            regression_model_artifact="ml/artifacts/bundles/v1.0.0/regression_model.joblib",
            regression_artifact_checksum="e37cad42a086285465e33dba91968a3e2e8ed726ba92dd643c2adcc3e3444fea",
            classification_model_artifact="ml/artifacts/bundles/v1.0.0/classification_model.joblib",
            classification_artifact_checksum="88ecef5487785fb0f713c79a5a460d5c966292b2d5a1770f7fe0cd46b7f7a325",
            explainability_artifact="ml/artifacts/bundles/v1.0.0/explainer.joblib",
            explainability_artifact_checksum="ef92b20a6c43aa9f2b9f227eff365ce94aed90ed3d1a26bdd833e5f7a2dc9a86",
            metrics_json={
                "regression": {"test_mae": 2.791, "test_rmse": 3.484, "test_r2": 0.922, "test_median_ae": 2.303},
                "classification": {"test_accuracy": 0.863, "test_macro_f1": 0.858, "high_risk_recall": 0.760, "high_risk_precision": 0.974}
            },
            calibration_metadata={
                "conformal_calibration": {"method": "conformal_residual_quantile", "coverage_target": 0.90, "conformal_quantile": 5.434},
                "classification_calibration": {"method": "isotonic", "multiclass_brier_score": 0.2231}
            },
            status=ModelStatus.ACTIVE,
            training_notes="Champion bundle: RidgeRegression + Calibrated GBDT Classifier. Zero-leakage CV selection.",
            trained_at=now,
            activated_at=now,
            activated_by="system"
        )
        db.add(model_bundle)
        db.flush()

        # Reload predictor with newly seeded bundle
        predictor.reload_active_bundle("ml/artifacts/bundles/v1.0.0")

        # 3. Academic Departments & Programs
        print("[SEED] Creating departments and degree programs...")
        cs_dept = Department(code="CS", name="Department of Computer Science & Engineering", description="School of Computing")
        ds_dept = Department(code="DS", name="Department of Data Science & Analytics", description="School of Computing")
        ee_dept = Department(code="EE", name="Department of Electrical & Computer Engineering", description="School of Engineering")
        db.add_all([cs_dept, ds_dept, ee_dept])
        db.flush()

        cs_prog = Program(department_id=cs_dept.id, code="BS-CS", name="B.S. in Computer Science", degree_type="Bachelor of Science")
        ds_prog = Program(department_id=ds_dept.id, code="BS-DS", name="B.S. in Data Science", degree_type="Bachelor of Science")
        se_prog = Program(department_id=cs_dept.id, code="BS-SE", name="B.S. in Software Engineering", degree_type="Bachelor of Science")
        db.add_all([cs_prog, ds_prog, se_prog])
        db.flush()

        # 4. Academic Terms
        term_fall = AcademicTerm(
            name="Fall 2026",
            start_date=date(2026, 8, 20),
            end_date=date(2026, 12, 18),
            is_current=True
        )
        term_spring = AcademicTerm(
            name="Spring 2026",
            start_date=date(2026, 1, 15),
            end_date=date(2026, 5, 20),
            is_current=False
        )
        db.add_all([term_fall, term_spring])
        db.flush()

        # 5. User Accounts & Faculty Profiles
        print("[SEED] Creating faculty, admin, and student user accounts...")
        demo_admin_user = User(
            email="admin@edupredict.edu",
            username="demo_admin",
            hashed_password=hash_password("AdminPass123!"),
            role=UserRole.ADMIN,
            is_active=True,
            mfa_enabled=False
        )
        demo_faculty_user = User(
            email="faculty@edupredict.edu",
            username="demo_faculty",
            hashed_password=hash_password("FacultyPass123!"),
            role=UserRole.FACULTY,
            is_active=True
        )
        faculty_user_2 = User(
            email="marcus.vance@edupredict.edu",
            username="prof_vance",
            hashed_password=hash_password("FacultyPass123!"),
            role=UserRole.FACULTY,
            is_active=True
        )
        db.add_all([demo_admin_user, demo_faculty_user, faculty_user_2])
        db.flush()

        demo_faculty = Faculty(
            user_id=demo_faculty_user.id,
            department_id=cs_dept.id,
            employee_code="FAC-CS-101",
            title="Associate Professor",
            first_name="Elena",
            last_name="Rostova",
            office_location="Science & Tech Hall 402"
        )
        faculty_2 = Faculty(
            user_id=faculty_user_2.id,
            department_id=cs_dept.id,
            employee_code="FAC-CS-102",
            title="Assistant Professor",
            first_name="Marcus",
            last_name="Vance",
            office_location="Science & Tech Hall 408"
        )
        db.add_all([demo_faculty, faculty_2])
        db.flush()

        # 6. Courses & Class Sections
        print("[SEED] Creating courses and class sections...")
        course_dsa = Course(department_id=cs_dept.id, code="CS301", name="Data Structures & Algorithms", credits=4)
        course_db = Course(department_id=cs_dept.id, code="CS304", name="Database Management Systems", credits=3)
        course_os = Course(department_id=cs_dept.id, code="CS308", name="Operating Systems & Architecture", credits=4)
        course_stats = Course(department_id=ds_dept.id, code="DS201", name="Probability & Applied Statistics", credits=3)
        db.add_all([course_dsa, course_db, course_os, course_stats])
        db.flush()

        class_dsa_a = ClassSection(course_id=course_dsa.id, term_id=term_fall.id, faculty_id=demo_faculty.id, section_name="Section A")
        class_db_a = ClassSection(course_id=course_db.id, term_id=term_fall.id, faculty_id=demo_faculty.id, section_name="Section A")
        class_os_a = ClassSection(course_id=course_os.id, term_id=term_fall.id, faculty_id=faculty_2.id, section_name="Section A")
        class_stats_a = ClassSection(course_id=course_stats.id, term_id=term_fall.id, faculty_id=demo_faculty.id, section_name="Section A")
        db.add_all([class_dsa_a, class_db_a, class_os_a, class_stats_a])
        db.flush()

        # 7. Demo Student: Sarah Jenkins (Declining Risk Trajectory)
        print("[SEED] Creating primary demo student: Sarah Jenkins...")
        demo_student_user = User(
            email="student@edupredict.edu",
            username="demo_student",
            hashed_password=hash_password("StudentPass123!"),
            role=UserRole.STUDENT,
            is_active=True
        )
        db.add(demo_student_user)
        db.flush()

        sarah_student = Student(
            user_id=demo_student_user.id,
            program_id=cs_prog.id,
            roll_number="CS-2024-001",
            first_name="Sarah",
            last_name="Jenkins",
            admission_year=2024,
            current_semester=5,
            status=StudentStatus.ACTIVE
        )
        db.add(sarah_student)
        db.flush()

        # 8. Seed Student Population (100 Students)
        first_names = ["James", "Liam", "Emma", "Olivia", "Noah", "Ava", "Sophia", "Ethan", "Mason", "Isabella", 
                       "Mia", "Lucas", "Alexander", "Henry", "Evelyn", "Daniel", "Harper", "Matthew", "Amelia", "David",
                       "Aiden", "Ella", "Joseph", "Chloe", "Samuel", "Grace", "Benjamin", "Zoe", "Sebastian", "Natalie"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
                      "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
                      "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson"]

        all_students = [sarah_student]
        for idx in range(2, 101):
            fn = random.choice(first_names)
            ln = random.choice(last_names)
            roll = f"CS-2024-{idx:03d}"
            u = User(
                email=f"student{idx}@edupredict.edu",
                username=f"student_{idx}",
                hashed_password=hash_password("StudentPass123!"),
                role=UserRole.STUDENT,
                is_active=True
            )
            db.add(u)
            db.flush()

            st = Student(
                user_id=u.id,
                program_id=random.choice([cs_prog.id, ds_prog.id, se_prog.id]),
                roll_number=roll,
                first_name=fn,
                last_name=ln,
                admission_year=2024,
                current_semester=5,
                status=StudentStatus.ACTIVE
            )
            db.add(st)
            all_students.append(st)
        db.flush()

        # 9. Enroll Students in Courses
        print("[SEED] Enrolling students in course sections...")
        for st in all_students:
            db.add(Enrollment(student_id=st.id, class_id=class_dsa_a.id, status="ENROLLED"))
            db.add(Enrollment(student_id=st.id, class_id=class_db_a.id, status="ENROLLED"))
            db.add(Enrollment(student_id=st.id, class_id=class_stats_a.id, status="ENROLLED"))
            if random.random() < 0.6:
                db.add(Enrollment(student_id=st.id, class_id=class_os_a.id, status="ENROLLED"))
        db.flush()

        # 10. Generate Attendance & Assessment Logs (Strictly up to DEMO_AS_OF_DATE - Requirement 56)
        print(f"[SEED] Generating academic event logs up to {DEMO_AS_OF_DATE}...")
        start_date = term_fall.start_date # 2026-08-20
        total_days = (DEMO_AS_OF_DATE - start_date).days # 25 calendar days

        # Generate completed assessments
        assessment_plan = [
            {"type": AssessmentType.QUIZ, "title": "Quiz 1: Algorithm Fundamentals", "seq": 1, "date": date(2026, 8, 28), "max": 20.0},
            {"type": AssessmentType.ASSIGNMENT, "title": "Assignment 1: Complexity Analysis", "seq": 2, "date": date(2026, 9, 4), "max": 50.0},
            {"type": AssessmentType.QUIZ, "title": "Quiz 2: Sorting & Divide-and-Conquer", "seq": 3, "date": date(2026, 9, 8), "max": 20.0},
            {"type": AssessmentType.MIDTERM, "title": "Midterm Examination", "seq": 4, "date": date(2026, 9, 12), "max": 100.0}
        ]

        for student_idx, student in enumerate(all_students):
            is_demo = (student.id == sarah_student.id)
            declining_trend = is_demo or (student_idx % 4 == 0)

            # Baseline skill
            if is_demo:
                student_capability = 78.0
            elif declining_trend:
                student_capability = random.uniform(55.0, 68.0)
            else:
                student_capability = random.uniform(68.0, 92.0)

            # Attendance up to DEMO_AS_OF_DATE
            attendance_statuses = []
            cur_date = start_date
            while cur_date <= DEMO_AS_OF_DATE:
                if cur_date.weekday() < 5: # Mon-Fri
                    if is_demo:
                        att_stat = AttendanceStatus.ABSENT if cur_date >= date(2026, 9, 1) and random.random() < 0.45 else AttendanceStatus.PRESENT
                    elif declining_trend:
                        att_stat = AttendanceStatus.ABSENT if random.random() < 0.35 else AttendanceStatus.PRESENT
                    else:
                        att_stat = AttendanceStatus.ABSENT if random.random() < 0.08 else AttendanceStatus.PRESENT

                    attendance_statuses.append(att_stat)
                    db.add(AttendanceRecord(
                        student_id=student.id,
                        class_id=class_dsa_a.id,
                        date=cur_date,
                        status=att_stat
                    ))
                cur_date += timedelta(days=1)

            present_count = sum(1 for a in attendance_statuses if a == AttendanceStatus.PRESENT)
            attendance_rate = (present_count / max(len(attendance_statuses), 1)) * 100.0

            # Assessment scores
            scores_history = []
            for ass_spec in assessment_plan:
                if is_demo:
                    if ass_spec["seq"] == 1:
                        raw_pct = 85.0
                    elif ass_spec["seq"] == 2:
                        raw_pct = 76.0
                    elif ass_spec["seq"] == 3:
                        raw_pct = 65.0
                    else:
                        raw_pct = 54.0 # Midterm sharp drop
                elif declining_trend:
                    drop = (ass_spec["seq"] - 1) * random.uniform(3.0, 6.0)
                    raw_pct = max(38.0, student_capability - drop + random.uniform(-3, 3))
                else:
                    raw_pct = min(100.0, student_capability + random.uniform(-4, 5))

                obt_score = round((raw_pct / 100.0) * ass_spec["max"], 1)
                scores_history.append(raw_pct)

                db.add(AssessmentRecord(
                    student_id=student.id,
                    class_id=class_dsa_a.id,
                    assessment_type=ass_spec["type"],
                    title=ass_spec["title"],
                    sequence_number=ass_spec["seq"],
                    max_score=ass_spec["max"],
                    obtained_score=obt_score,
                    submission_date=ass_spec["date"],
                    is_late=(is_demo and ass_spec["seq"] >= 3)
                ))

            # Future scheduled assessment (Requirement 56: Scheduled event past DEMO_AS_OF_DATE, zero score, excluded from inference)
            db.add(AssessmentRecord(
                student_id=student.id,
                class_id=class_dsa_a.id,
                assessment_type=AssessmentType.FINAL,
                title="Comprehensive Final Examination (Scheduled)",
                sequence_number=5,
                max_score=100.0,
                obtained_score=0.0, # Not completed yet
                submission_date=date(2026, 12, 15),
                is_late=False
            ))

            # 11. Feature Engineering & Historical Snapshots (Requirement 9, 44)
            perf_slope = compute_linear_slope(scores_history) if len(scores_history) >= 2 else 0.0
            rec_decline = compute_recent_decline(scores_history) if len(scores_history) >= 3 else 0.0
            study_hrs = 6.0 if is_demo else (random.uniform(4, 9) if declining_trend else random.uniform(10, 20))
            backlogs = 1 if (is_demo or (declining_trend and random.random() < 0.4)) else 0

            quizzes = [s for i, s in enumerate(scores_history) if assessment_plan[i]["type"] == AssessmentType.QUIZ]
            assignments = [s for i, s in enumerate(scores_history) if assessment_plan[i]["type"] == AssessmentType.ASSIGNMENT]
            midterms = [s for i, s in enumerate(scores_history) if assessment_plan[i]["type"] == AssessmentType.MIDTERM]
            midterm_val = midterms[0] if midterms else 65.0

            feature_dict = {
                "attendance_percentage": round(attendance_rate, 1),
                "previous_semester_score": 79.5 if is_demo else round(random.uniform(62, 88), 1),
                "previous_gpa": 7.8 if is_demo else round(random.uniform(6.5, 9.2), 2),
                "internal_assessment_score": round(float(np.mean(scores_history[:3])), 1),
                "assignment_average": round(float(np.mean(assignments)), 1) if assignments else 70.0,
                "quiz_average": round(float(np.mean(quizzes)), 1) if quizzes else 70.0,
                "midterm_score": round(midterm_val, 1),
                "study_hours_per_week": round(study_hrs, 1),
                "participation_score": round(attendance_rate, 1), # Directly reflects attendance
                "completed_assignments_ratio": 0.75 if declining_trend else 0.95,
                "recent_test_average": round(float(np.mean(scores_history[-2:])), 1),
                "backlog_count": backlogs,
                "subject_count": 4,
                "late_submission_ratio": 0.25 if declining_trend else 0.02,
                "performance_trend": round(perf_slope, 2),
                "attendance_trend": round(-1.5 if declining_trend else 0.5, 2),
                "recent_decline": round(rec_decline, 2)
            }

            # Create immutable evidence snapshot (Requirement 9)
            snapshot = StudentFeatureSnapshot(
                student_id=student.id,
                term_id=term_fall.id,
                as_of_timestamp=datetime(2026, 9, 14, 12, 0, 0, tzinfo=timezone.utc),
                feature_schema_version="1.0",
                features_json=feature_dict
            )
            db.add(snapshot)
            db.flush()

            # Create mutable features
            feat = StudentFeatures(
                student_id=student.id,
                term_id=term_fall.id,
                **feature_dict,
                computed_at=datetime(2026, 9, 14, 12, 0, 0, tzinfo=timezone.utc)
            )
            db.add(feat)

            # Run actual inference through model bundle
            pred_res = predictor.predict(feature_dict)

            # Store official prediction linking snapshot and bundle (Requirements 9, 10, 11)
            pred = Prediction(
                student_id=student.id,
                term_id=term_fall.id,
                model_bundle_id=model_bundle.id,
                input_snapshot_id=snapshot.id,
                data_as_of_date=DEMO_AS_OF_DATE,
                predicted_score=pred_res["predicted_score"],
                predicted_score_lower=pred_res["predicted_score_lower"],
                predicted_score_upper=pred_res["predicted_score_upper"],
                prediction_interval_method=pred_res.get("prediction_interval_method", "conformal_residual_quantile"),
                interval_coverage_target=pred_res.get("interval_coverage_target", 0.90),
                predicted_grade=pred_res["predicted_grade"],
                ml_risk_level=getattr(RiskLevel, pred_res["ml_risk_level"]),
                rule_risk_level=getattr(RiskLevel, pred_res["rule_risk_level"]),
                final_risk_level=getattr(RiskLevel, pred_res["final_risk_level"]),
                confidence_score=0.90,
                is_current=True,
                created_at=datetime(2026, 9, 14, 12, 5, 0, tzinfo=timezone.utc)
            )
            db.add(pred)
            db.flush()

            # Store SHAP explanation
            exp = PredictionExplanation(
                prediction_id=pred.id,
                top_positive_factors=pred_res["top_positive_factors"],
                top_negative_factors=pred_res["top_negative_factors"],
                all_feature_impacts=pred_res["feature_impacts"],
                narrative_explanation=pred_res["narrative_explanation"]
            )
            db.add(exp)

            # Store recommendations
            for r in pred_res["recommendations"]:
                rec = Recommendation(
                    student_id=student.id,
                    prediction_id=pred.id,
                    category=r["category"],
                    title=r["title"],
                    description=r["description"],
                    priority=getattr(RecommendationPriority, r["priority"]),
                    target_metric=r.get("target_metric")
                )
                db.add(rec)

            # Early warning risk event
            if pred_res["final_risk_level"] in ["HIGH", "MEDIUM"]:
                rev = RiskEvent(
                    student_id=student.id,
                    previous_risk_level=RiskLevel.LOW,
                    new_risk_level=getattr(RiskLevel, pred_res["final_risk_level"]),
                    trigger_reason=f"Model detected elevated risk (Score: {pred_res['predicted_score']:.1f}, Trend: {feat.performance_trend:.2f})",
                    severity="CRITICAL" if pred_res["final_risk_level"] == "HIGH" else "WARNING",
                    is_resolved=False,
                    created_at=datetime(2026, 9, 14, 12, 10, 0, tzinfo=timezone.utc)
                )
                db.add(rev)

            # Interventions with baseline snapshots (Requirements 30, 68, 70)
            if is_demo or (student_idx in [7, 14, 21]):
                intervention = Intervention(
                    student_id=student.id,
                    assigned_faculty_id=demo_faculty.id,
                    intervention_type=InterventionType.SUBJECT_TUTORING if is_demo else InterventionType.ATTENDANCE_FOLLOWUP,
                    title="Targeted Diagnostic Tutoring & Recovery Plan" if is_demo else "Attendance Advisory Consultation",
                    description="Weekly structured review sessions focusing on data structures recursion and algorithms complexity." if is_demo else "Advisory meeting to resolve attendance shortfalls.",
                    status=InterventionStatus.IN_PROGRESS if is_demo else InterventionStatus.COMPLETED,
                    start_date=date(2026, 9, 14),
                    target_date=date(2026, 10, 30),
                    notes="Student demonstrated receptive engagement during initial conference.",
                    baseline_prediction_id=pred.id,
                    baseline_predicted_score=pred.predicted_score,
                    baseline_risk_level=pred.final_risk_level,
                    baseline_attendance=feat.attendance_percentage,
                    baseline_timestamp=datetime(2026, 9, 14, 12, 15, 0, tzinfo=timezone.utc)
                )
                db.add(intervention)
                db.flush()

                # For completed intervention (student_idx 7), add outcome with Boolean risk_reduced
                if student_idx == 7:
                    outcome = InterventionOutcome(
                        intervention_id=intervention.id,
                        pre_score=pred.predicted_score,
                        post_score=68.5,
                        pre_attendance=feat.attendance_percentage,
                        post_attendance=82.0,
                        pre_risk=pred.final_risk_level,
                        post_risk=RiskLevel.LOW,
                        score_improvement=round(68.5 - pred.predicted_score, 1),
                        attendance_improvement=round(82.0 - feat.attendance_percentage, 1),
                        risk_reduced=True, # Boolean representation (Requirement 70)
                        faculty_assessment="Significant improvement in assignment discipline and lab attendance.",
                        outcome_notes="Student transitioned from Medium Risk to Low Risk.",
                        recorded_at=datetime(2026, 9, 14, 14, 0, 0, tzinfo=timezone.utc)
                    )
                    db.add(outcome)

        # 12. Initial Hash-Chained Audit Logs & Notifications
        print("[SEED] Creating initial hash-chained audit logs...")
        init_time = datetime(2026, 9, 14, 8, 0, 0, tzinfo=timezone.utc)
        curr_h = AuditLog.compute_record_hash(
            prev_hash="GENESIS_HASH_EDUPREDICT_2026",
            actor_id=demo_admin_user.id,
            action="SYSTEM_INIT",
            resource="SystemSettings",
            resource_id="root",
            timestamp_iso=init_time.isoformat(),
            metadata={"institution": "National Metropolitan University", "term": "Fall 2026"}
        )
        audit = AuditLog(
            actor_user_id=demo_admin_user.id,
            action="SYSTEM_INIT",
            resource="SystemSettings",
            resource_id="root",
            metadata_json={"institution": "National Metropolitan University", "term": "Fall 2026"},
            timestamp=init_time,
            previous_record_hash="GENESIS_HASH_EDUPREDICT_2026",
            current_record_hash=curr_h
        )
        db.add(audit)

        notif1 = Notification(
            user_id=demo_faculty_user.id,
            title="Early Warning Alert: Sarah Jenkins",
            message="Student Sarah Jenkins has transitioned to HIGH risk following Midterm examination score decline.",
            category="EARLY_WARNING",
            link="/faculty/students/" + sarah_student.id
        )
        notif2 = Notification(
            user_id=demo_student_user.id,
            title="Academic Support Recommendation Available",
            message="New personalized study strategies and faculty tutoring options have been generated on your student portal.",
            category="RECOMMENDATION",
            link="/student/dashboard"
        )
        db.add_all([notif1, notif2])

        db.commit()
        print("[SUCCESS] Demo database seeding completed successfully!")
        print(f"Total students: {len(all_students)}")
        print(f"Demo Student: student@edupredict.edu / StudentPass123! (ID: {sarah_student.id})")
        print("Demo Faculty: faculty@edupredict.edu / FacultyPass123!")
        print("Demo Admin:   admin@edupredict.edu / AdminPass123!")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Database seeding failed: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
