import { getEmployees } from "../api/client";
import type { Employee } from "../types";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";

export function EmployeesPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error } =
    usePaginatedList<Employee>(getEmployees);

  const rows = items.map((item) => [
    item.employee_id,
    item.employee_name,
    item.department_name ?? "—",
    item.position ?? "—",
    item.individual_hourly_rate
      ? Number(item.individual_hourly_rate).toLocaleString("ru-RU")
      : "—",
    item.is_active ? "Да" : "Нет",
  ]);

  return (
    <DataTable
      title="Справочник сотрудников"
      subtitle="Исполнители операций и индивидуальные ставки"
      columns={[
        "ID",
        "ФИО",
        "Отдел",
        "Должность",
        "Ставка (руб/ч)",
        "Активен",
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
