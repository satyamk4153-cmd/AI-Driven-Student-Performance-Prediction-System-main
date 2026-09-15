"""initial_schema

Revision ID: 615f5cbe530c
Revises: 
Create Date: 2026-09-14 19:21:34.936609

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '615f5cbe530c'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. users
    op.create_table(
        'users',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('username', sa.String(length=100), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('role', sa.Enum('STUDENT', 'FACULTY', 'ADMIN', name='userrole'), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('1')),
        sa.Column('last_login_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('mfa_enabled', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.Column('mfa_secret', sa.String(length=100), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_users_id', 'users', ['id'], unique=False)
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_username', 'users', ['username'], unique=True)
    op.create_index('ix_users_role', 'users', ['role'], unique=False)

    # 2. user_sessions
    op.create_table(
        'user_sessions',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('session_token_hash', sa.String(length=64), nullable=False),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.String(length=255), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_seen_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_user_sessions_id', 'user_sessions', ['id'], unique=False)
    op.create_index('ix_user_sessions_user_id', 'user_sessions', ['user_id'], unique=False)
    op.create_index('ix_user_sessions_session_token_hash', 'user_sessions', ['session_token_hash'], unique=True)
    op.create_index('ix_user_sessions_expires_at', 'user_sessions', ['expires_at'], unique=False)
    op.create_index('ix_user_sessions_revoked_at', 'user_sessions', ['revoked_at'], unique=False)

    # 3. password_reset_tokens
    op.create_table(
        'password_reset_tokens',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('token_hash', sa.String(length=64), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_password_reset_tokens_id', 'password_reset_tokens', ['id'], unique=False)
    op.create_index('ix_password_reset_tokens_user_id', 'password_reset_tokens', ['user_id'], unique=False)
    op.create_index('ix_password_reset_tokens_token_hash', 'password_reset_tokens', ['token_hash'], unique=True)
    op.create_index('ix_password_reset_tokens_expires_at', 'password_reset_tokens', ['expires_at'], unique=False)

    # 4. departments
    op.create_table(
        'departments',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('code', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=150), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_departments_id', 'departments', ['id'], unique=False)
    op.create_index('ix_departments_code', 'departments', ['code'], unique=True)

    # 5. programs
    op.create_table(
        'programs',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('department_id', sa.String(length=36), nullable=False),
        sa.Column('code', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=150), nullable=False),
        sa.Column('degree_type', sa.String(length=50), nullable=False, server_default='Bachelor of Science'),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_programs_id', 'programs', ['id'], unique=False)
    op.create_index('ix_programs_code', 'programs', ['code'], unique=True)

    # 6. academic_terms
    op.create_table(
        'academic_terms',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=False),
        sa.Column('is_current', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_index('ix_academic_terms_id', 'academic_terms', ['id'], unique=False)
    op.create_index('ix_academic_terms_is_current', 'academic_terms', ['is_current'], unique=False)

    # 7. faculty
    op.create_table(
        'faculty',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('department_id', sa.String(length=36), nullable=False),
        sa.Column('employee_code', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=100), nullable=False, server_default='Assistant Professor'),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('office_location', sa.String(length=100), nullable=True),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_faculty_id', 'faculty', ['id'], unique=False)
    op.create_index('ix_faculty_employee_code', 'faculty', ['employee_code'], unique=True)

    # 8. students
    op.create_table(
        'students',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('program_id', sa.String(length=36), nullable=False),
        sa.Column('roll_number', sa.String(length=50), nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('admission_year', sa.Integer(), nullable=False, server_default='2024'),
        sa.Column('current_semester', sa.Integer(), nullable=False, server_default='5'),
        sa.Column('status', sa.Enum('ACTIVE', 'PROBATION', 'GRADUATED', 'INACTIVE', name='studentstatus'), nullable=False, server_default='ACTIVE'),
        sa.ForeignKeyConstraint(['program_id'], ['programs.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_students_id', 'students', ['id'], unique=False)
    op.create_index('ix_students_roll_number', 'students', ['roll_number'], unique=True)

    # 9. courses
    op.create_table(
        'courses',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('department_id', sa.String(length=36), nullable=False),
        sa.Column('code', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=150), nullable=False),
        sa.Column('credits', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('syllabus_weightage', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_courses_id', 'courses', ['id'], unique=False)
    op.create_index('ix_courses_code', 'courses', ['code'], unique=True)

    # 10. classes
    op.create_table(
        'classes',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('course_id', sa.String(length=36), nullable=False),
        sa.Column('term_id', sa.String(length=36), nullable=False),
        sa.Column('faculty_id', sa.String(length=36), nullable=False),
        sa.Column('section_name', sa.String(length=20), nullable=False, server_default='Section A'),
        sa.ForeignKeyConstraint(['course_id'], ['courses.id']),
        sa.ForeignKeyConstraint(['faculty_id'], ['faculty.id']),
        sa.ForeignKeyConstraint(['term_id'], ['academic_terms.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_classes_id', 'classes', ['id'], unique=False)

    # 11. enrollments
    op.create_table(
        'enrollments',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('class_id', sa.String(length=36), nullable=False),
        sa.Column('status', sa.String(length=30), nullable=False, server_default='ENROLLED'),
        sa.Column('final_grade', sa.String(length=5), nullable=True),
        sa.Column('final_score', sa.Float(), nullable=True),
        sa.Column('finalized_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['class_id'], ['classes.id']),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('student_id', 'class_id', name='uq_student_class_enrollment')
    )
    op.create_index('ix_enrollments_id', 'enrollments', ['id'], unique=False)
    op.create_index('idx_enrollment_class_student', 'enrollments', ['class_id', 'student_id'], unique=False)

    # 12. attendance_records
    op.create_table(
        'attendance_records',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('class_id', sa.String(length=36), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('status', sa.Enum('PRESENT', 'ABSENT', 'LATE', 'EXCUSED', name='attendancestatus'), nullable=False, server_default='PRESENT'),
        sa.ForeignKeyConstraint(['class_id'], ['classes.id']),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_attendance_records_id', 'attendance_records', ['id'], unique=False)
    op.create_index('idx_attendance_student_date', 'attendance_records', ['student_id', 'date'], unique=False)
    op.create_index('idx_attendance_class_date', 'attendance_records', ['class_id', 'date'], unique=False)

    # 13. assessment_records
    op.create_table(
        'assessment_records',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('class_id', sa.String(length=36), nullable=False),
        sa.Column('assessment_type', sa.Enum('QUIZ', 'ASSIGNMENT', 'MIDTERM', 'INTERNAL', 'LAB', 'FINAL', name='assessmenttype'), nullable=False),
        sa.Column('title', sa.String(length=100), nullable=False),
        sa.Column('sequence_number', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('max_score', sa.Float(), nullable=False, server_default='100.0'),
        sa.Column('obtained_score', sa.Float(), nullable=False),
        sa.Column('submission_date', sa.Date(), nullable=False),
        sa.Column('is_late', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.ForeignKeyConstraint(['class_id'], ['classes.id']),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_assessment_records_id', 'assessment_records', ['id'], unique=False)
    op.create_index('idx_assessment_student_seq', 'assessment_records', ['student_id', 'sequence_number'], unique=False)
    op.create_index('idx_assessment_student_date', 'assessment_records', ['student_id', 'submission_date'], unique=False)

    # 14. student_feature_snapshots
    op.create_table(
        'student_feature_snapshots',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('term_id', sa.String(length=36), nullable=False),
        sa.Column('as_of_timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('feature_schema_version', sa.String(length=20), nullable=False, server_default='1.0'),
        sa.Column('features_json', sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.ForeignKeyConstraint(['term_id'], ['academic_terms.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_student_feature_snapshots_id', 'student_feature_snapshots', ['id'], unique=False)
    op.create_index('idx_snapshot_student_as_of', 'student_feature_snapshots', ['student_id', 'as_of_timestamp'], unique=False)

    # 15. student_features
    op.create_table(
        'student_features',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('term_id', sa.String(length=36), nullable=False),
        sa.Column('attendance_percentage', sa.Float(), nullable=False),
        sa.Column('previous_semester_score', sa.Float(), nullable=False),
        sa.Column('previous_gpa', sa.Float(), nullable=False),
        sa.Column('internal_assessment_score', sa.Float(), nullable=False),
        sa.Column('assignment_average', sa.Float(), nullable=False),
        sa.Column('quiz_average', sa.Float(), nullable=False),
        sa.Column('midterm_score', sa.Float(), nullable=False),
        sa.Column('study_hours_per_week', sa.Float(), nullable=False),
        sa.Column('participation_score', sa.Float(), nullable=False),
        sa.Column('completed_assignments_ratio', sa.Float(), nullable=False),
        sa.Column('recent_test_average', sa.Float(), nullable=False),
        sa.Column('backlog_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('subject_count', sa.Integer(), nullable=False, server_default='5'),
        sa.Column('late_submission_ratio', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('performance_trend', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('attendance_trend', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('recent_decline', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('computed_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.ForeignKeyConstraint(['term_id'], ['academic_terms.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('student_id', 'term_id', name='uq_student_term_features')
    )
    op.create_index('ix_student_features_id', 'student_features', ['id'], unique=False)
    op.create_index('ix_student_features_student_id', 'student_features', ['student_id'], unique=False)
    op.create_index('ix_student_features_term_id', 'student_features', ['term_id'], unique=False)

    # 16. model_bundles
    op.create_table(
        'model_bundles',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('version_tag', sa.String(length=50), nullable=False),
        sa.Column('feature_schema_version', sa.String(length=20), nullable=False, server_default='1.0'),
        sa.Column('training_dataset_version', sa.String(length=50), nullable=False),
        sa.Column('preprocessing_version', sa.String(length=50), nullable=False, server_default='1.0'),
        sa.Column('dataset_type', sa.String(length=20), nullable=False, server_default='SYNTHETIC'),
        sa.Column('regression_model_artifact', sa.String(length=255), nullable=False),
        sa.Column('regression_artifact_checksum', sa.String(length=64), nullable=False),
        sa.Column('classification_model_artifact', sa.String(length=255), nullable=False),
        sa.Column('classification_artifact_checksum', sa.String(length=64), nullable=False),
        sa.Column('explainability_artifact', sa.String(length=255), nullable=True),
        sa.Column('explainability_artifact_checksum', sa.String(length=64), nullable=True),
        sa.Column('metrics_json', sa.JSON(), nullable=False),
        sa.Column('calibration_metadata', sa.JSON(), nullable=True),
        sa.Column('status', sa.Enum('DRAFT', 'VALIDATED', 'ACTIVE', 'ARCHIVED', name='modelstatus'), nullable=False, server_default='DRAFT'),
        sa.Column('training_notes', sa.Text(), nullable=True),
        sa.Column('trained_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('activated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('activated_by', sa.String(length=36), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_model_bundles_id', 'model_bundles', ['id'], unique=False)
    op.create_index('ix_model_bundles_version_tag', 'model_bundles', ['version_tag'], unique=True)
    op.create_index('ix_model_bundles_status', 'model_bundles', ['status'], unique=False)

    # 17. model_versions (legacy compatibility table)
    op.create_table(
        'model_versions',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('version_tag', sa.String(length=50), nullable=False),
        sa.Column('model_type', sa.Enum('REGRESSION', 'CLASSIFICATION', 'BUNDLE', name='modeltype'), nullable=False),
        sa.Column('algorithm', sa.String(length=100), nullable=False),
        sa.Column('feature_schema_version', sa.String(length=20), nullable=False, server_default='1.0'),
        sa.Column('hyperparameters_json', sa.JSON(), nullable=True),
        sa.Column('metrics_json', sa.JSON(), nullable=False),
        sa.Column('status', sa.Enum('DRAFT', 'VALIDATED', 'ACTIVE', 'ARCHIVED', name='modelstatus_legacy', create_constraint=False), nullable=False, server_default='DRAFT'),
        sa.Column('artifact_path', sa.String(length=255), nullable=False),
        sa.Column('dataset_size', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('training_notes', sa.Text(), nullable=True),
        sa.Column('trained_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_model_versions_id', 'model_versions', ['id'], unique=False)
    op.create_index('ix_model_versions_version_tag', 'model_versions', ['version_tag'], unique=True)

    # 18. predictions
    op.create_table(
        'predictions',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('term_id', sa.String(length=36), nullable=False),
        sa.Column('model_bundle_id', sa.String(length=36), nullable=True),
        sa.Column('legacy_model_version_id', sa.String(length=36), nullable=True),
        sa.Column('input_snapshot_id', sa.String(length=36), nullable=True),
        sa.Column('data_as_of_date', sa.Date(), nullable=False),
        sa.Column('predicted_score', sa.Float(), nullable=False),
        sa.Column('predicted_score_lower', sa.Float(), nullable=False),
        sa.Column('predicted_score_upper', sa.Float(), nullable=False),
        sa.Column('prediction_interval_method', sa.String(length=50), nullable=False, server_default='conformal_residual_quantile'),
        sa.Column('interval_coverage_target', sa.Float(), nullable=False, server_default='0.90'),
        sa.Column('predicted_grade', sa.String(length=5), nullable=False),
        sa.Column('ml_risk_level', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='risklevel'), nullable=False),
        sa.Column('rule_risk_level', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='risklevel_rule', create_constraint=False), nullable=False),
        sa.Column('final_risk_level', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='risklevel_final', create_constraint=False), nullable=False),
        sa.Column('confidence_score', sa.Float(), nullable=False, server_default='0.85'),
        sa.Column('is_current', sa.Boolean(), nullable=False, server_default=sa.text('1')),
        sa.ForeignKeyConstraint(['input_snapshot_id'], ['student_feature_snapshots.id']),
        sa.ForeignKeyConstraint(['legacy_model_version_id'], ['model_versions.id']),
        sa.ForeignKeyConstraint(['model_bundle_id'], ['model_bundles.id']),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.ForeignKeyConstraint(['term_id'], ['academic_terms.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_predictions_id', 'predictions', ['id'], unique=False)
    op.create_index('ix_predictions_student_id', 'predictions', ['student_id'], unique=False)
    op.create_index('ix_predictions_term_id', 'predictions', ['term_id'], unique=False)
    op.create_index('ix_predictions_model_bundle_id', 'predictions', ['model_bundle_id'], unique=False)
    op.create_index('ix_predictions_input_snapshot_id', 'predictions', ['input_snapshot_id'], unique=False)
    op.create_index('ix_predictions_is_current', 'predictions', ['is_current'], unique=False)
    op.create_index('idx_prediction_student_term_current', 'predictions', ['student_id', 'term_id', 'is_current'], unique=False)
    op.create_index('idx_prediction_created', 'predictions', ['created_at'], unique=False)

    # 19. prediction_explanations
    op.create_table(
        'prediction_explanations',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('prediction_id', sa.String(length=36), nullable=False),
        sa.Column('top_positive_factors', sa.JSON(), nullable=False),
        sa.Column('top_negative_factors', sa.JSON(), nullable=False),
        sa.Column('all_feature_impacts', sa.JSON(), nullable=True),
        sa.Column('narrative_explanation', sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(['prediction_id'], ['predictions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('prediction_id')
    )
    op.create_index('ix_prediction_explanations_id', 'prediction_explanations', ['id'], unique=False)

    # 20. risk_events
    op.create_table(
        'risk_events',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('previous_risk_level', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='risklevel_prev', create_constraint=False), nullable=True),
        sa.Column('new_risk_level', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='risklevel_new', create_constraint=False), nullable=False),
        sa.Column('trigger_reason', sa.String(length=255), nullable=False),
        sa.Column('severity', sa.String(length=20), nullable=False, server_default='WARNING'),
        sa.Column('is_resolved', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_risk_events_id', 'risk_events', ['id'], unique=False)
    op.create_index('ix_risk_events_student_id', 'risk_events', ['student_id'], unique=False)
    op.create_index('ix_risk_events_is_resolved', 'risk_events', ['is_resolved'], unique=False)

    # 21. recommendations
    op.create_table(
        'recommendations',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('prediction_id', sa.String(length=36), nullable=True),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=150), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('priority', sa.Enum('HIGH', 'MEDIUM', 'LOW', name='recommendationpriority'), nullable=False, server_default='MEDIUM'),
        sa.Column('target_metric', sa.String(length=100), nullable=True),
        sa.Column('is_dismissed', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.ForeignKeyConstraint(['prediction_id'], ['predictions.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_recommendations_id', 'recommendations', ['id'], unique=False)
    op.create_index('ix_recommendations_student_id', 'recommendations', ['student_id'], unique=False)

    # 22. interventions
    op.create_table(
        'interventions',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('student_id', sa.String(length=36), nullable=False),
        sa.Column('assigned_faculty_id', sa.String(length=36), nullable=False),
        sa.Column('intervention_type', sa.Enum('ACADEMIC_COUNSELLING', 'MENTORING', 'ADDITIONAL_PRACTICE', 'ATTENDANCE_FOLLOWUP', 'ASSIGNMENT_SUPPORT', 'SUBJECT_TUTORING', 'STUDY_PLANNING', name='interventiontype'), nullable=False),
        sa.Column('title', sa.String(length=150), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('status', sa.Enum('PLANNED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED', name='interventionstatus'), nullable=False, server_default='PLANNED'),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('target_date', sa.Date(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('baseline_prediction_id', sa.String(length=36), nullable=True),
        sa.Column('baseline_predicted_score', sa.Float(), nullable=True),
        sa.Column('baseline_risk_level', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='risklevel_base', create_constraint=False), nullable=True),
        sa.Column('baseline_attendance', sa.Float(), nullable=True),
        sa.Column('baseline_timestamp', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['assigned_faculty_id'], ['faculty.id']),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_interventions_id', 'interventions', ['id'], unique=False)
    op.create_index('ix_interventions_student_id', 'interventions', ['student_id'], unique=False)
    op.create_index('ix_interventions_assigned_faculty_id', 'interventions', ['assigned_faculty_id'], unique=False)
    op.create_index('ix_interventions_status', 'interventions', ['status'], unique=False)

    # 23. intervention_outcomes
    op.create_table(
        'intervention_outcomes',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('intervention_id', sa.String(length=36), nullable=False),
        sa.Column('pre_score', sa.Float(), nullable=False),
        sa.Column('post_score', sa.Float(), nullable=False),
        sa.Column('pre_attendance', sa.Float(), nullable=False),
        sa.Column('post_attendance', sa.Float(), nullable=False),
        sa.Column('pre_risk', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='risklevel_pre', create_constraint=False), nullable=False),
        sa.Column('post_risk', sa.Enum('LOW', 'MEDIUM', 'HIGH', name='risklevel_post', create_constraint=False), nullable=False),
        sa.Column('score_improvement', sa.Float(), nullable=False),
        sa.Column('attendance_improvement', sa.Float(), nullable=False),
        sa.Column('risk_reduced', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.Column('faculty_assessment', sa.Text(), nullable=False),
        sa.Column('outcome_notes', sa.Text(), nullable=True),
        sa.Column('recorded_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['intervention_id'], ['interventions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('intervention_id')
    )
    op.create_index('ix_intervention_outcomes_id', 'intervention_outcomes', ['id'], unique=False)

    # 24. data_imports
    op.create_table(
        'data_imports',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('filename', sa.String(length=255), nullable=False),
        sa.Column('file_type', sa.String(length=50), nullable=False, server_default='CSV'),
        sa.Column('file_checksum', sa.String(length=64), nullable=True),
        sa.Column('target_class_id', sa.String(length=36), nullable=True),
        sa.Column('row_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('imported_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('error_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('error_log_json', sa.JSON(), nullable=True),
        sa.Column('status', sa.Enum('PENDING', 'COMPLETED', 'FAILED', 'PARTIAL', name='importstatus'), nullable=False, server_default='PENDING'),
        sa.Column('imported_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['target_class_id'], ['classes.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_data_imports_id', 'data_imports', ['id'], unique=False)
    op.create_index('ix_data_imports_status', 'data_imports', ['status'], unique=False)
    op.create_index('ix_data_imports_file_checksum', 'data_imports', ['file_checksum'], unique=False)

    # 25. notifications
    op.create_table(
        'notifications',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('user_id', sa.String(length=36), nullable=False),
        sa.Column('title', sa.String(length=150), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=False, server_default='ACADEMIC_ALERT'),
        sa.Column('is_read', sa.Boolean(), nullable=False, server_default=sa.text('0')),
        sa.Column('link', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_notifications_id', 'notifications', ['id'], unique=False)
    op.create_index('ix_notifications_user_id', 'notifications', ['user_id'], unique=False)
    op.create_index('ix_notifications_is_read', 'notifications', ['is_read'], unique=False)

    # 26. audit_logs
    op.create_table(
        'audit_logs',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('actor_user_id', sa.String(length=36), nullable=True),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('resource', sa.String(length=100), nullable=False),
        sa.Column('resource_id', sa.String(length=100), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('metadata_json', sa.JSON(), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('previous_record_hash', sa.String(length=64), nullable=True),
        sa.Column('current_record_hash', sa.String(length=64), nullable=True),
        sa.ForeignKeyConstraint(['actor_user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audit_logs_id', 'audit_logs', ['id'], unique=False)
    op.create_index('ix_audit_logs_actor_user_id', 'audit_logs', ['actor_user_id'], unique=False)
    op.create_index('ix_audit_logs_action', 'audit_logs', ['action'], unique=False)
    op.create_index('ix_audit_logs_timestamp', 'audit_logs', ['timestamp'], unique=False)
    op.create_index('ix_audit_logs_current_record_hash', 'audit_logs', ['current_record_hash'], unique=False)

    # 27. system_settings
    op.create_table(
        'system_settings',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('key', sa.String(length=100), nullable=False),
        sa.Column('value_json', sa.JSON(), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('key')
    )
    op.create_index('ix_system_settings_id', 'system_settings', ['id'], unique=False)
    op.create_index('ix_system_settings_key', 'system_settings', ['key'], unique=True)


def downgrade() -> None:
    op.drop_table('system_settings')
    op.drop_table('audit_logs')
    op.drop_table('notifications')
    op.drop_table('data_imports')
    op.drop_table('intervention_outcomes')
    op.drop_table('interventions')
    op.drop_table('recommendations')
    op.drop_table('risk_events')
    op.drop_table('prediction_explanations')
    op.drop_table('predictions')
    op.drop_table('model_versions')
    op.drop_table('model_bundles')
    op.drop_table('student_features')
    op.drop_table('student_feature_snapshots')
    op.drop_table('assessment_records')
    op.drop_table('attendance_records')
    op.drop_table('enrollments')
    op.drop_table('classes')
    op.drop_table('courses')
    op.drop_table('students')
    op.drop_table('faculty')
    op.drop_table('academic_terms')
    op.drop_table('programs')
    op.drop_table('departments')
    op.drop_table('password_reset_tokens')
    op.drop_table('user_sessions')
    op.drop_table('users')
