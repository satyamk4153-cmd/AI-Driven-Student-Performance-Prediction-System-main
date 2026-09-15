import enum
from datetime import datetime, date, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, Date, DateTime, Enum, ForeignKey, Text, UniqueConstraint, Index, JSON
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class StudentStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    PROBATION = "PROBATION"
    GRADUATED = "GRADUATED"
    INACTIVE = "INACTIVE"

class AttendanceStatus(str, enum.Enum):
    PRESENT = "PRESENT"
    ABSENT = "ABSENT"
    LATE = "LATE"
    EXCUSED = "EXCUSED"

class AssessmentType(str, enum.Enum):
    QUIZ = "QUIZ"
    ASSIGNMENT = "ASSIGNMENT"
    MIDTERM = "MIDTERM"
    INTERNAL = "INTERNAL"
    LAB = "LAB"
    FINAL = "FINAL"

class Department(BaseModel):
    __tablename__ = "departments"

    code = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)

    programs = relationship("Program", back_populates="department")
    faculty_members = relationship("Faculty", back_populates="department")
    courses = relationship("Course", back_populates="department")

class Program(BaseModel):
    __tablename__ = "programs"

    department_id = Column(String(36), ForeignKey("departments.id"), nullable=False)
    code = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(150), nullable=False)
    degree_type = Column(String(50), default="Bachelor of Science", nullable=False)

    department = relationship("Department", back_populates="programs")
    students = relationship("Student", back_populates="program")

class AcademicTerm(BaseModel):
    __tablename__ = "academic_terms"

    name = Column(String(50), unique=True, nullable=False) # e.g. "Fall 2026"
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    is_current = Column(Boolean, default=False, index=True, nullable=False)

    classes = relationship("ClassSection", back_populates="term")
    student_features = relationship("StudentFeatures", back_populates="term")
    feature_snapshots = relationship("StudentFeatureSnapshot", back_populates="term")
    predictions = relationship("Prediction", back_populates="term")

class Faculty(BaseModel):
    __tablename__ = "faculty"

    user_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False)
    department_id = Column(String(36), ForeignKey("departments.id"), nullable=False)
    employee_code = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(100), default="Assistant Professor", nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    office_location = Column(String(100), nullable=True)

    user = relationship("User", back_populates="faculty_profile")
    department = relationship("Department", back_populates="faculty_members")
    classes = relationship("ClassSection", back_populates="faculty")
    assigned_interventions = relationship("Intervention", back_populates="assigned_faculty")

class Student(BaseModel):
    __tablename__ = "students"

    user_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False)
    program_id = Column(String(36), ForeignKey("programs.id"), nullable=False)
    roll_number = Column(String(50), unique=True, index=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    admission_year = Column(Integer, default=2024, nullable=False)
    current_semester = Column(Integer, default=5, nullable=False)
    status = Column(Enum(StudentStatus), default=StudentStatus.ACTIVE, nullable=False)

    user = relationship("User", back_populates="student_profile")
    program = relationship("Program", back_populates="students")
    enrollments = relationship("Enrollment", back_populates="student")
    attendance_records = relationship("AttendanceRecord", back_populates="student")
    assessment_records = relationship("AssessmentRecord", back_populates="student")
    feature_records = relationship("StudentFeatures", back_populates="student")
    feature_snapshots = relationship("StudentFeatureSnapshot", back_populates="student")
    predictions = relationship("Prediction", back_populates="student")
    risk_events = relationship("RiskEvent", back_populates="student")
    recommendations = relationship("Recommendation", back_populates="student")
    interventions = relationship("Intervention", back_populates="student")

class Course(BaseModel):
    __tablename__ = "courses"

    department_id = Column(String(36), ForeignKey("departments.id"), nullable=False)
    code = Column(String(20), unique=True, index=True, nullable=False) # e.g. "CS301"
    name = Column(String(150), nullable=False) # e.g. "Data Structures & Algorithms"
    credits = Column(Integer, default=3, nullable=False)
    syllabus_weightage = Column(Text, nullable=True)

    department = relationship("Department", back_populates="courses")
    classes = relationship("ClassSection", back_populates="course")

class ClassSection(BaseModel):
    __tablename__ = "classes"

    course_id = Column(String(36), ForeignKey("courses.id"), nullable=False)
    term_id = Column(String(36), ForeignKey("academic_terms.id"), nullable=False)
    faculty_id = Column(String(36), ForeignKey("faculty.id"), nullable=False)
    section_name = Column(String(20), default="Section A", nullable=False)

    course = relationship("Course", back_populates="classes")
    term = relationship("AcademicTerm", back_populates="classes")
    faculty = relationship("Faculty", back_populates="classes")
    enrollments = relationship("Enrollment", back_populates="class_section")
    attendance_records = relationship("AttendanceRecord", back_populates="class_section")
    assessment_records = relationship("AssessmentRecord", back_populates="class_section")

class Enrollment(BaseModel):
    __tablename__ = "enrollments"

    student_id = Column(String(36), ForeignKey("students.id"), nullable=False)
    class_id = Column(String(36), ForeignKey("classes.id"), nullable=False)
    status = Column(String(30), default="ENROLLED", nullable=False)
    final_grade = Column(String(5), nullable=True)
    final_score = Column(Float, nullable=True)
    finalized_at = Column(DateTime(timezone=True), nullable=True)

    student = relationship("Student", back_populates="enrollments")
    class_section = relationship("ClassSection", back_populates="enrollments")

    __table_args__ = (
        UniqueConstraint("student_id", "class_id", name="uq_student_class_enrollment"),
        Index("idx_enrollment_class_student", "class_id", "student_id"),
    )

class AttendanceRecord(BaseModel):
    __tablename__ = "attendance_records"

    student_id = Column(String(36), ForeignKey("students.id"), index=True, nullable=False)
    class_id = Column(String(36), ForeignKey("classes.id"), index=True, nullable=False)
    date = Column(Date, nullable=False)
    status = Column(Enum(AttendanceStatus), default=AttendanceStatus.PRESENT, nullable=False)

    student = relationship("Student", back_populates="attendance_records")
    class_section = relationship("ClassSection", back_populates="attendance_records")

    __table_args__ = (
        Index("idx_attendance_student_date", "student_id", "date"),
        Index("idx_attendance_class_date", "class_id", "date"),
    )

class AssessmentRecord(BaseModel):
    __tablename__ = "assessment_records"

    student_id = Column(String(36), ForeignKey("students.id"), index=True, nullable=False)
    class_id = Column(String(36), ForeignKey("classes.id"), index=True, nullable=False)
    assessment_type = Column(Enum(AssessmentType), nullable=False)
    title = Column(String(100), nullable=False)
    sequence_number = Column(Integer, default=1, nullable=False) # For temporal trend computation
    max_score = Column(Float, default=100.0, nullable=False)
    obtained_score = Column(Float, nullable=False)
    submission_date = Column(Date, nullable=False)
    is_late = Column(Boolean, default=False, nullable=False)

    student = relationship("Student", back_populates="assessment_records")
    class_section = relationship("ClassSection", back_populates="assessment_records")

    __table_args__ = (
        Index("idx_assessment_student_seq", "student_id", "sequence_number"),
        Index("idx_assessment_student_date", "student_id", "submission_date"),
    )

class StudentFeatureSnapshot(BaseModel):
    """
    Immutable feature snapshot representing the exact academic evidence seen by the ML model
    as of a specific point in time (Requirement 9).
    """
    __tablename__ = "student_feature_snapshots"

    student_id = Column(String(36), ForeignKey("students.id"), index=True, nullable=False)
    term_id = Column(String(36), ForeignKey("academic_terms.id"), index=True, nullable=False)
    as_of_timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    feature_schema_version = Column(String(20), default="1.0", nullable=False)
    features_json = Column(JSON, nullable=False)

    student = relationship("Student", back_populates="feature_snapshots")
    term = relationship("AcademicTerm", back_populates="feature_snapshots")
    predictions = relationship("Prediction", back_populates="input_snapshot")

    __table_args__ = (
        Index("idx_snapshot_student_as_of", "student_id", "as_of_timestamp"),
    )

class StudentFeatures(BaseModel):
    """Engineered and aggregated feature cache for latest computed term values."""
    __tablename__ = "student_features"

    student_id = Column(String(36), ForeignKey("students.id"), index=True, nullable=False)
    term_id = Column(String(36), ForeignKey("academic_terms.id"), index=True, nullable=False)
    
    # Core academic features
    attendance_percentage = Column(Float, nullable=False)
    previous_semester_score = Column(Float, nullable=False)
    previous_gpa = Column(Float, nullable=False)
    internal_assessment_score = Column(Float, nullable=False)
    assignment_average = Column(Float, nullable=False)
    quiz_average = Column(Float, nullable=False)
    midterm_score = Column(Float, nullable=False)
    study_hours_per_week = Column(Float, nullable=False)
    participation_score = Column(Float, nullable=False)
    completed_assignments_ratio = Column(Float, nullable=False)
    recent_test_average = Column(Float, nullable=False)
    backlog_count = Column(Integer, default=0, nullable=False)
    subject_count = Column(Integer, default=5, nullable=False)
    late_submission_ratio = Column(Float, default=0.0, nullable=False)
    
    # Engineered dynamic features
    performance_trend = Column(Float, default=0.0, nullable=False) # slope over assessments
    attendance_trend = Column(Float, default=0.0, nullable=False)  # slope of attendance
    recent_decline = Column(Float, default=0.0, nullable=False)     # recent avg - historical avg
    
    computed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    student = relationship("Student", back_populates="feature_records")
    term = relationship("AcademicTerm", back_populates="student_features")

    __table_args__ = (
        UniqueConstraint("student_id", "term_id", name="uq_student_term_features"),
    )
