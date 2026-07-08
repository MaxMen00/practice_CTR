import { getDepartmentsCost } from "../api/client";
import type { DepartmentCost } from "../types";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";
import { formatCurrency, formatPercent } from "../utils/format";

export function DepartmentsCostPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error } =
    usePaginatedList<DepartmentCost>(getDepartmentsCost);

  const rows = items.map((item) => [
    item.department_code,
    item.department_name,
    item.employees_count,
    item.operations_count,
    item.total_duration_minutes,
    formatCurrency(item.total_cost),
    formatCurrency(item.avg_operation_cost),
    formatPercent(item.cost_share_percent),
  ]);

  return (
    <DataTable
      title="Стоимость отделов"
      subtitle="Агрегированная стоимость по подразделениям"
      columns={[
        "Код",
        "Отдел",
        "Сотрудников",
        "Операций",
        "Время (мин)",
        "Сумма",
        "Средняя",
        "Доля",
      ]}
      rows={rows}
      loading={loading}
      error={error}
      total={total}
      page={page}
      pageSize={pageSize}
      totalPages={totalPages}
      onPageChange={setPage}
    />
  );
}
