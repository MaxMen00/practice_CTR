export interface DashboardSummary {
  total_cost: number;
  avg_operation_cost: number;
  avg_case_cost: number;
  operations_count: number;
  cases_count: number;
  employees_count: number;
  departments_count: number;
  expensive_cases_count: number;
  most_expensive_department: TopEntity | null;
  most_expensive_employee: TopEntity | null;
  anomalies_count: number;
  potential_overrun: number;
}

export interface TopEntity {
  id: string;
  name: string;
  total_cost: number;
}

export interface ChartSeriesItem {
  name: string;
  value: number;
}

export interface DashboardCharts {
  top_expensive_operations: ChartSeriesItem[];
  cost_by_departments: ChartSeriesItem[];
  cost_by_employees: ChartSeriesItem[];
  case_cost_distribution: ChartSeriesItem[];
  cost_dynamics_by_day: ChartSeriesItem[];
}

export interface Department {
  id: number;
  department_code: string;
  department_name: string;
  default_hourly_rate: string;
  description: string | null;
  created_at: string;
}

export interface Employee {
  id: number;
  employee_id: string;
  employee_name: string;
  department_id: number;
  department_code: string | null;
  department_name: string | null;
  position: string | null;
  individual_hourly_rate: string | null;
  is_active: boolean;
  created_at: string;
}

export interface CaseItem {
  id: number;
  case_id: string;
  case_type: string | null;
  started_at: string | null;
  finished_at: string | null;
  total_duration_minutes: number | null;
  total_cost: string | null;
  operation_count: number;
  is_anomaly: boolean;
  created_at: string;
}

export interface Operation {
  id: number;
  operation_id: string;
  case_id: string;
  operation_name: string;
  operation_category: string | null;
  employee_id: string;
  employee_name: string | null;
  department_code: string | null;
  department_name: string | null;
  timestamp_start: string | null;
  timestamp_end: string | null;
  duration_minutes: number;
  status: string | null;
  hourly_rate_used: string | null;
  rate_source: string | null;
  operation_cost: string | null;
  created_at: string;
}

export interface UploadResult {
  entity: string;
  created: number;
  updated: number;
  skipped: number;
  errors: string[];
}

export interface SampleGenerateResult {
  departments_created: number;
  employees_created: number;
  cases_created: number;
  operations_created: number;
  message: string;
}

export interface OperationCost {
  operation_id: string;
  case_id: string;
  operation_name: string;
  employee_id: string;
  department: string;
  duration_minutes: number;
  hourly_rate_used: string;
  rate_source: string;
  operation_cost: string;
}

export interface CaseCost {
  case_id: string;
  operation_count: number;
  total_duration_minutes: number;
  total_cost: string;
  avg_operation_cost: string;
  most_expensive_operation: string | null;
  max_operation_cost: string;
  is_anomaly: boolean;
}

export interface EmployeeCost {
  employee_id: string;
  employee_name: string;
  department: string;
  operations_count: number;
  total_duration_minutes: number;
  total_cost: string;
  avg_operation_cost: string;
  cost_share_percent: string;
}

export interface DepartmentCost {
  department_code: string;
  department_name: string;
  employees_count: number;
  operations_count: number;
  total_duration_minutes: number;
  total_cost: string;
  avg_operation_cost: string;
  cost_share_percent: string;
}

export interface CostSummary {
  total_cost: string;
  operations_count: number;
  cases_count: number;
  avg_operation_cost: string;
  avg_case_cost: string;
}

export interface CalculateResult {
  operations_calculated: number;
  cases_updated: number;
  total_cost: string;
  message: string;
}

export interface Anomaly {
  id: number;
  case_id: string;
  anomaly_type: string;
  anomaly_score: string | null;
  actual_cost: string | null;
  expected_cost: string | null;
  absolute_deviation: string | null;
  relative_deviation_percent: string | null;
  reason: string | null;
  detected_at: string;
}

export interface AnomalyDetail extends Anomaly {
  operation_count: number | null;
  total_duration_minutes: number | null;
  top_operations: string[];
}

export interface AnomalyDetectResult {
  cases_analyzed: number;
  anomalies_found: number;
  median_cost: number;
  percentile_75: number;
  percentile_95: number;
  iqr_upper_bound: number;
  methods_used: string[];
  message: string;
}
