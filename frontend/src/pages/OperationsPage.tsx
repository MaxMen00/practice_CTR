import { getOperations } from "../api/client";
import type { Operation } from "../types";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";

export function OperationsPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error } =
    usePaginatedList<Operation>(getOperations);

  const rows = items.map((item) => [
    item.operation_id,
    item.case_id,
    item.operation_name,
    item.employee_id,
    item.department_name ?? "—",
    item.duration_minutes,
    item.status ?? "—",
  ]);

  return (
    <DataTable
      title="Операции"
      subtitle="Журнал выполненных операций"
      columns={[
        "Operation ID",
        "Case ID",
        "Операция",
        "Сотрудник",
        "Отдел",
        "Длительность (мин)",
        "Статус",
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
