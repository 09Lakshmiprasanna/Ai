export interface Program {
  id: number;
  code: string;
  name: string;
  department: string;
  min_cgpa: number;
  min_gre: number | null;
  min_toefl: number | null;
  seats: number;
  required_subjects: { subject: string; min_score: number }[];
  preferred_subjects: { subject: string; weight: number }[];
}

export interface Application {
  id: number;
  application_code: string;
  applicant_name: string;
  program_id: number | null;
  department: string | null;
  academic_year: string | null;
  gre_score: number | null;
  toefl_score: number | null;
  cgpa: number | null;
  university_rating: number | null;
  sop: number | null;
  lor: number | null;
  research: number | null;
  subject_scores: Record<string, number> | null;
  status: string;
  eligibility: string;
  eligibility_reason: string | null;
  admission_probability: number | null;
  prediction_category: string | null;
  prediction_version: string | null;
  predicted_at: string | null;
  merit_score: number | null;
  merit_rank: number | null;
  merit_explanation: { tie_breakers?: string[] } | null;
  documents_verified: boolean;
  created_at: string | null;
  submitted_at: string | null;
}

export interface DashboardStats {
  total_applications: number;
  new_last_7_days: number;
  under_review: number;
  eligible: number;
  ineligible: number;
  approved: number;
  rejected: number;
  by_status: Record<string, number>;
  by_eligibility: Record<string, number>;
  by_department: Record<string, number>;
  prediction_distribution: Record<string, number>;
  application_trend: { month: string; applications: number }[];
  prediction_coverage: { predicted_applications: number; mean_probability: number | null };
  documents_pending: number;
  active_programs: number;
  generated_at: string;
}
