import { getCases } from "../api/client";
import type { CaseItem } from "../types";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";

export function CasesPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error } =
    usePaginatedList<CaseItem>(getCases);

  const rows = items.map((item) => [
    item.case_id,
    item.case_type ?? "—",
    item.operation_count,
    item.total_duration_minutes ?? "—",
    item.total_cost ? Number(item.total_cost).toLocaleString("ru-RU") : "—",
    item.is_anomaly ? "Да" : "Нет",
  ]);

  return (
    <DataTable
      title="Кейсы"
      subtitle="Заявки и задачи, объединяющие операции"
      columns={[
        "Case ID",
        "Тип",
        "Операций",
        "Длительность (мин)",
        "Стоимость",
        "Аномалия",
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
