import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/layout/Layout";
import { DashboardPage } from "./pages/DashboardPage";
import { UploadPage } from "./pages/UploadPage";
import { DepartmentsPage } from "./pages/DepartmentsPage";
import { EmployeesPage } from "./pages/EmployeesPage";
import { CasesPage } from "./pages/CasesPage";
import { OperationsPage } from "./pages/OperationsPage";
import { OperationsCostPage } from "./pages/OperationsCostPage";
import { CasesCostPage } from "./pages/CasesCostPage";
import { AnomaliesPage } from "./pages/AnomaliesPage";
import { ReportsPage } from "./pages/ReportsPage";
import { EmployeesCostPage } from "./pages/EmployeesCostPage";
import { DepartmentsCostPage } from "./pages/DepartmentsCostPage";

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/departments" element={<DepartmentsPage />} />
          <Route path="/employees" element={<EmployeesPage />} />
          <Route path="/cases" element={<CasesPage />} />
          <Route path="/operations" element={<OperationsPage />} />
          <Route path="/costs/operations" element={<OperationsCostPage />} />
          <Route path="/costs/cases" element={<CasesCostPage />} />
          <Route path="/costs/employees" element={<EmployeesCostPage />} />
          <Route path="/costs/departments" element={<DepartmentsCostPage />} />
          <Route path="/anomalies" element={<AnomaliesPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
