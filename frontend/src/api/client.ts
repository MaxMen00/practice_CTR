import type {
  Anomaly,
  AnomalyDetail,
  AnomalyDetectResult,
  CalculateResult,
  CaseCost,
  CaseItem,
  CostSummary,
  DashboardCharts,
  DashboardSummary,
  Department,
  DepartmentCost,
  Employee,
  EmployeeCost,
  Operation,
  OperationCost,
  SampleGenerateResult,
  UploadResult,
} from "../types";
import type { PaginatedResponse } from "../types/pagination";
import { PAGE_SIZE } from "../types/pagination";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function fetchJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`);

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

function buildPaginatedPath(path: string, page: number, pageSize: number): string {
  const separator = path.includes("?") ? "&" : "?";
  return `${path}${separator}page=${page}&page_size=${pageSize}`;
}

function fetchPaginated<T>(
  path: string,
  page: number,
  pageSize: number = PAGE_SIZE,
): Promise<PaginatedResponse<T>> {
  return fetchJson<PaginatedResponse<T>>(buildPaginatedPath(path, page, pageSize));
}

async function uploadFile(path: string, file: File): Promise<UploadResult> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_URL}${path}`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Upload failed: ${response.status}`);
  }

  return response.json() as Promise<UploadResult>;
}

export function getDashboardSummary(): Promise<DashboardSummary> {
  return fetchJson<DashboardSummary>("/api/dashboard/summary");
}

export function getDashboardCharts(): Promise<DashboardCharts> {
  return fetchJson<DashboardCharts>("/api/dashboard/charts");
}

export function getDepartments(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<Department>("/api/departments", page, pageSize);
}

export function getEmployees(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<Employee>("/api/employees", page, pageSize);
}

export function getCases(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<CaseItem>("/api/cases", page, pageSize);
}

export function getOperations(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<Operation>("/api/operations", page, pageSize);
}

export function uploadDepartments(file: File): Promise<UploadResult> {
  return uploadFile("/api/departments/upload", file);
}

export function uploadEmployees(file: File): Promise<UploadResult> {
  return uploadFile("/api/employees/upload", file);
}

export function uploadOperations(file: File): Promise<UploadResult> {
  return uploadFile("/api/operations/upload", file);
}

export function generateSampleData(): Promise<SampleGenerateResult> {
  return fetch(`${API_URL}/api/sample/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({}),
  }).then(async (response) => {
    if (!response.ok) {
      throw new Error(`Sample data generation failed: ${response.status}`);
    }
    return response.json() as Promise<SampleGenerateResult>;
  });
}

export function calculateCosts(): Promise<CalculateResult> {
  return fetch(`${API_URL}/api/costs/calculate`, { method: "POST" }).then(
    async (response) => {
      if (!response.ok) {
        throw new Error(`Cost calculation failed: ${response.status}`);
      }
      return response.json() as Promise<CalculateResult>;
    },
  );
}

export function getCostSummary(): Promise<CostSummary> {
  return fetchJson<CostSummary>("/api/costs/summary");
}

export function getOperationsCost(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<OperationCost>("/api/costs/operations", page, pageSize);
}

export function getCasesCost(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<CaseCost>("/api/costs/cases", page, pageSize);
}

export function getEmployeesCost(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<EmployeeCost>("/api/costs/employees", page, pageSize);
}

export function getDepartmentsCost(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<DepartmentCost>("/api/costs/departments", page, pageSize);
}

export function detectAnomalies(): Promise<AnomalyDetectResult> {
  return fetch(`${API_URL}/api/anomalies/detect`, { method: "POST" }).then(
    async (response) => {
      if (!response.ok) {
        throw new Error(`Anomaly detection failed: ${response.status}`);
      }
      return response.json() as Promise<AnomalyDetectResult>;
    },
  );
}

export function getAnomalies(page: number, pageSize: number = PAGE_SIZE) {
  return fetchPaginated<Anomaly>("/api/anomalies", page, pageSize);
}

export function getAnomalyDetail(caseId: string): Promise<AnomalyDetail> {
  return fetchJson<AnomalyDetail>(`/api/anomalies/${encodeURIComponent(caseId)}`);
}

export function getApiUrl(): string {
  return API_URL;
}
