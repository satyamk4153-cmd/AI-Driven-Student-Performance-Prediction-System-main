export type UserRole = "STUDENT" | "FACULTY" | "ADMIN";
export type RiskLevel = "LOW" | "MEDIUM" | "HIGH";

export interface User {
  id: string;
  username: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  student_id?: string | null;
  faculty_id?: string | null;
}

export interface FactorItem {
  feature: string;
  display_name: string;
  value: number;
  impact: number;
}

export interface RecommendationItem {
  id?: string;
  category: string;
  title: string;
  description: string;
  priority: "HIGH" | "MEDIUM" | "LOW";
  target_metric?: string | null;
}

export interface StudentSummary {
  id: string;
  roll_number: string;
  first_name: string;
  last_name: string;
  full_name: string;
  program_code: string;
  program_name: string;
  current_semester: number;
  status: string;
  attendance_percentage?: number | null;
  predicted_score?: number | null;
  predicted_grade?: string | null;
  risk_level?: RiskLevel | null;
  performance_trend?: number | null;
  recent_decline?: number | null;
  active_interventions_count: number;
}

export interface AssessmentItem {
  id: string;
  title: string;
  assessment_type: string;
  sequence_number: number;
  max_score: number;
  obtained_score: number;
  submission_date: string;
  is_late: boolean;
}

export interface AttendanceDayItem {
  date: string;
  status: "PRESENT" | "ABSENT" | "LATE" | "EXCUSED";
}

export interface SubjectPerformanceItem {
  course_code: string;
  course_name: string;
  credits: number;
  average_score: number;
  attendance_rate: number;
  trend: number;
  risk: RiskLevel;
}

export interface StudentDetail {
  id: string;
  user_id: string;
  roll_number: string;
  first_name: string;
  last_name: string;
  full_name: string;
  email: string;
  program_code: string;
  program_name: string;
  department_name: string;
  admission_year: number;
  current_semester: number;
  status: string;
  attendance_percentage: number;
  previous_semester_score: number;
  previous_gpa: number;
  internal_assessment_score: number;
  assignment_average: number;
  quiz_average: number;
  midterm_score: number;
  study_hours_per_week: number;
  participation_score: number;
  completed_assignments_ratio: number;
  recent_test_average: number;
  backlog_count: number;
  late_submission_ratio: number;
  performance_trend: number;
  recent_decline: number;
  predicted_score?: number | null;
  predicted_score_lower?: number | null;
  predicted_score_upper?: number | null;
  predicted_grade?: string | null;
  final_risk_level?: RiskLevel | null;
  ml_risk_level?: RiskLevel | null;
  rule_risk_level?: RiskLevel | null;
  confidence_score?: number | null;
  prediction_date?: string | null;
  narrative_explanation?: string | null;
  top_positive_factors: FactorItem[];
  top_negative_factors: FactorItem[];
  assessment_history: AssessmentItem[];
  attendance_history: AttendanceDayItem[];
  subject_performances: SubjectPerformanceItem[];
}

export interface InterventionOutcome {
  id: string;
  pre_score: number;
  post_score: number;
  pre_attendance: number;
  post_attendance: number;
  pre_risk: RiskLevel;
  post_risk: RiskLevel;
  score_improvement: number;
  attendance_improvement: number;
  faculty_assessment: string;
  outcome_notes?: string | null;
  recorded_at: string;
}

export interface Intervention {
  id: string;
  student_id: string;
  student_name: string;
  student_roll: string;
  assigned_faculty_id: string;
  assigned_faculty_name: string;
  intervention_type: string;
  title: string;
  description: string;
  status: "PLANNED" | "IN_PROGRESS" | "COMPLETED" | "CANCELLED";
  start_date: string;
  target_date: string;
  notes?: string | null;
  created_at: string;
  outcome?: InterventionOutcome | null;
}

export interface WhatIfSimulationResponse {
  baseline_score: number;
  projected_score: number;
  score_difference: number;
  baseline_risk: RiskLevel;
  projected_risk: RiskLevel;
  projected_grade: string;
  projected_lower: number;
  projected_upper: number;
  disclaimer: string;
  projected_top_positive: FactorItem[];
  projected_top_negative: FactorItem[];
  projected_recommendations: RecommendationItem[];
}

export interface InstitutionalMetrics {
  total_students: number;
  total_faculty: number;
  total_courses: number;
  average_predicted_score: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
  active_interventions_count: number;
  completed_interventions_count: number;
  average_intervention_score_gain: number;
  risk_distribution_percentage: Record<string, number>;
  department_summary: Array<{ department_code: string; department_name: string; enrolled_students: number }>;
}

export interface PaginatedResponse<T> {
  items: T[];
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
}

export interface ValidationErrorItem {
  row_number: number;
  column_name: string;
  invalid_value: any;
  reason: string;
}

export interface ImportPreviewResponse {
  total_rows_detected: number;
  detected_headers: string[];
  column_mapping: Record<string, string>;
  preview_rows: Record<string, any>[];
  validation_issues: ValidationErrorItem[];
  valid_rows_count: number;
  can_proceed: boolean;
}

export interface ImportResultResponse {
  import_id: string;
  filename: string;
  rows_processed: number;
  records_created: number;
  records_updated: number;
  errors_count: number;
  status: string;
  imported_at: string;
  error_summary?: Record<string, any>[] | null;
}
