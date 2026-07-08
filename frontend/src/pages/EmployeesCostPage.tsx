import { getEmployeesCost } from "../api/client";
import type { EmployeeCost } from "../types";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";
import { formatCurrency, formatPercent } from "../utils/format";

export function EmployeesCostPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error } =
    usePaginatedList<EmployeeCost>(getEmployeesCost);

  const rows = items.map((item) => [
    item.employee_id,
    item.employee_name,
    item.department,
    item.operations_count,
    item.total_duration_minutes,
    formatCurrency(item.total_cost),
    formatCurrency(item.avg_operation_cost),
    formatPercent(item.cost_share_percent),
  ]);

  return (
    <DataTable
      title="Стоимость сотрудников"
      subtitle="Суммарная стоимость выполненных операций"
      columns={[
        "ID",
        "Сотрудник",
        "Отдел",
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
