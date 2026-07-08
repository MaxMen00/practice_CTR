import { getCasesCost } from "../api/client";
import type { CaseCost } from "../types";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";
import { formatCurrency } from "../utils/format";

export function CasesCostPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error } =
    usePaginatedList<CaseCost>(getCasesCost);

  const rows = items.map((item) => [
    item.case_id,
    item.operation_count,
    item.total_duration_minutes,
    formatCurrency(item.total_cost),
    formatCurrency(item.avg_operation_cost),
    item.most_expensive_operation ?? "—",
    item.is_anomaly ? "Да" : "Нет",
  ]);

  return (
    <DataTable
      title="Стоимость кейсов"
      subtitle="Агрегированная стоимость по заявкам"
      columns={[
        "Case ID",
        "Операций",
        "Длит. (мин)",
        "Сумма",
        "Средняя",
        "Дорогой этап",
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
