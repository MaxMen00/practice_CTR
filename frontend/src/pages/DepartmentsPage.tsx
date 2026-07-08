import { getDepartments } from "../api/client";
import type { Department } from "../types";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";

export function DepartmentsPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error } =
    usePaginatedList<Department>(getDepartments);

  const rows = items.map((item) => [
    item.department_code,
    item.department_name,
    Number(item.default_hourly_rate).toLocaleString("ru-RU"),
    item.description ?? "—",
  ]);

  return (
    <DataTable
      title="Справочник отделов"
      subtitle="Базовые часовые ставки подразделений"
      columns={["Код", "Название", "Ставка (руб/ч)", "Описание"]}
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
