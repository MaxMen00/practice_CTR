import { useState } from "react";
import { downloadReport } from "../api/reports";

interface ReportCardProps {
  title: string;
  description: string;
  path: string;
  filename: string;
}

function ReportCard({ title, description, path, filename }: ReportCardProps) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleDownload() {
    setLoading(true);
    setError(null);
    try {
      await downloadReport(path, filename);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <article className="upload-card">
      <h3>{title}</h3>
      <p>{description}</p>
      <button
        type="button"
        className="primary-button"
        onClick={handleDownload}
        disabled={loading}
      >
        {loading ? "Скачивание..." : "Скачать"}
      </button>
      {error && <p className="error">{error}</p>}
    </article>
  );
}

const REPORTS: ReportCardProps[] = [
  {
    title: "Стоимость операций",
    description: "CSV-отчёт по рассчитанной стоимости операций",
    path: "/api/reports/operations.csv",
    filename: "operations_cost.csv",
  },
  {
    title: "Стоимость кейсов",
    description: "CSV-отчёт по агрегированной стоимости кейсов",
    path: "/api/reports/cases.csv",
    filename: "cases_cost.csv",
  },
  {
    title: "Стоимость сотрудников",
    description: "CSV-отчёт по стоимости работы сотрудников",
    path: "/api/reports/employees.csv",
    filename: "employees_cost.csv",
  },
  {
    title: "Стоимость отделов",
    description: "CSV-отчёт по стоимости подразделений",
    path: "/api/reports/departments.csv",
    filename: "departments_cost.csv",
  },
  {
    title: "Аномальные кейсы",
    description: "CSV-отчёт по выявленным аномалиям стоимости",
    path: "/api/reports/anomalies.csv",
    filename: "anomalies.csv",
  },
  {
    title: "Финансовая сводка (JSON)",
    description: "Полная финансовая сводка в формате JSON",
    path: "/api/reports/summary.json",
    filename: "financial_summary.json",
  },
  {
    title: "Финансовая сводка (TXT)",
    description: "Краткий текстовый отчёт по ключевым показателям",
    path: "/api/reports/summary.txt",
    filename: "financial_summary.txt",
  },
];

export function ReportsPage() {
  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Отчёты</h1>
          <p className="subtitle">Выгрузка результатов анализа в CSV, JSON и TXT</p>
        </div>
      </header>

      <section className="upload-grid">
        {REPORTS.map((report) => (
          <ReportCard key={report.path} {...report} />
        ))}
      </section>
    </div>
  );
}
