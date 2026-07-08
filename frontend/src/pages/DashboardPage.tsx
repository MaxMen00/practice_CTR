import { useEffect, useState } from "react";
import { getDashboardCharts, getDashboardSummary } from "../api/client";
import { BarChart } from "../components/charts/BarChart";
import { DistributionChart } from "../components/charts/DistributionChart";
import { LineChart } from "../components/charts/LineChart";
import type { DashboardCharts, DashboardSummary } from "../types";
import { formatCurrency, formatNumber } from "../utils/format";

interface MetricCardProps {
  title: string;
  value: string;
  hint?: string;
}

function MetricCard({ title, value, hint }: MetricCardProps) {
  return (
    <article className="metric-card">
      <h3>{title}</h3>
      <p>{value}</p>
      {hint && <span className="metric-hint">{hint}</span>}
    </article>
  );
}

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [charts, setCharts] = useState<DashboardCharts | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadDashboard() {
      try {
        const [summaryData, chartsData] = await Promise.all([
          getDashboardSummary(),
          getDashboardCharts(),
        ]);
        setSummary(summaryData);
        setCharts(chartsData);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unknown error");
      } finally {
        setLoading(false);
      }
    }

    void loadDashboard();
  }, []);

  if (loading) {
    return <div className="page">Загрузка панели...</div>;
  }

  if (error) {
    return (
      <div className="page">
        <h1>Финансовая панель</h1>
        <p className="error">Ошибка подключения к backend: {error}</p>
      </div>
    );
  }

  const topDepartment = summary?.most_expensive_department;
  const topEmployee = summary?.most_expensive_employee;

  return (
    <div className="page dashboard-page">
      <header className="page-header">
        <div>
          <h1>Финансовая панель</h1>
          <p className="subtitle">
            Аналитика операционных затрат и стоимости операций
          </p>
        </div>
      </header>

      <section className="metrics-grid">
        <MetricCard
          title="Общая стоимость операций"
          value={formatCurrency(summary?.total_cost ?? 0)}
        />
        <MetricCard
          title="Средняя стоимость операции"
          value={formatCurrency(summary?.avg_operation_cost ?? 0)}
        />
        <MetricCard
          title="Средняя стоимость кейса"
          value={formatCurrency(summary?.avg_case_cost ?? 0)}
        />
        <MetricCard
          title="Самый дорогой отдел"
          value={topDepartment ? formatCurrency(topDepartment.total_cost) : "—"}
          hint={topDepartment?.name}
        />
        <MetricCard
          title="Самый дорогой сотрудник"
          value={topEmployee ? formatCurrency(topEmployee.total_cost) : "—"}
          hint={topEmployee?.name}
        />
        <MetricCard
          title="Дорогие кейсы"
          value={formatNumber(summary?.expensive_cases_count ?? 0)}
          hint="Выявлено статистическими методами"
        />
        <MetricCard
          title="Операций"
          value={formatNumber(summary?.operations_count ?? 0)}
        />
        <MetricCard
          title="Кейсов"
          value={formatNumber(summary?.cases_count ?? 0)}
        />
      </section>

      {charts && (
        <section className="charts-grid">
          <BarChart
            title="Топ-10 самых дорогих операций"
            data={charts.top_expensive_operations}
            horizontal
            color="#dc2626"
          />
          <BarChart
            title="Стоимость по отделам"
            data={charts.cost_by_departments}
            color="#2563eb"
          />
          <BarChart
            title="Топ-10 сотрудников по стоимости"
            data={charts.cost_by_employees}
            horizontal
            color="#0891b2"
          />
          <DistributionChart
            title="Распределение стоимости кейсов"
            data={charts.case_cost_distribution}
          />
          <LineChart
            title="Динамика затрат по дням"
            data={charts.cost_dynamics_by_day}
          />
        </section>
      )}
    </div>
  );
}
