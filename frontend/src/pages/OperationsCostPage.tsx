import { getOperationsCost } from "../api/client";
import type { OperationCost } from "../types";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";
import { formatCurrency } from "../utils/format";

const RATE_SOURCE_LABELS: Record<string, string> = {
  employee: "Сотрудник",
  department: "Отдел",
  system_default: "Базовая",
};

export function OperationsCostPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error } =
    usePaginatedList<OperationCost>(getOperationsCost);

  const rows = items.map((item) => [
    item.operation_id,
    item.case_id,
    item.operation_name,
    item.employee_id,
    item.department,
    item.duration_minutes,
    formatCurrency(item.hourly_rate_used),
    RATE_SOURCE_LABELS[item.rate_source] ?? item.rate_source,
    formatCurrency(item.operation_cost),
  ]);

  return (
    <DataTable
      title="Стоимость операций"
      subtitle="Рассчитанная стоимость по длительности и ставке"
      columns={[
        "Operation ID",
        "Case ID",
        "Операция",
        "Сотрудник",
        "Отдел",
        "Длит. (мин)",
        "Ставка",
        "Источник",
        "Стоимость",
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
