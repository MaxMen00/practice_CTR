import { useState } from "react";
import { detectAnomalies, getAnomalies } from "../api/client";
import { DataTable } from "../components/tables/DataTable";
import { usePaginatedList } from "../hooks/usePaginatedList";
import type { Anomaly, AnomalyDetectResult } from "../types";
import { formatCurrency, formatPercent } from "../utils/format";

const TYPE_LABELS: Record<string, string> = {
  median: "Медиана",
  percentile_95: "95-й перцентиль",
  iqr: "IQR",
  z_score: "Z-score",
};

export function AnomaliesPage() {
  const { items, total, page, pageSize, totalPages, setPage, loading, error, reload } =
    usePaginatedList<Anomaly>(getAnomalies);
  const [detectResult, setDetectResult] = useState<AnomalyDetectResult | null>(null);
  const [detectError, setDetectError] = useState<string | null>(null);
  const [detectLoading, setDetectLoading] = useState(false);
  const [selectedReason, setSelectedReason] = useState<string | null>(null);

  async function handleDetect() {
    setDetectLoading(true);
    setDetectError(null);
    setDetectResult(null);

    try {
      const result = await detectAnomalies();
      setDetectResult(result);
      if (page !== 1) {
        setPage(1);
      } else {
        reload();
      }
    } catch (err) {
      setDetectError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setDetectLoading(false);
    }
  }

  const rows = items.map((item) => [
    item.case_id,
    formatCurrency(item.actual_cost),
    formatCurrency(item.expected_cost),
    formatCurrency(item.absolute_deviation),
    formatPercent(item.relative_deviation_percent),
    item.anomaly_score ?? "—",
    TYPE_LABELS[item.anomaly_type] ?? item.anomaly_type,
    item.reason ? (
      <button
        type="button"
        className="link-button"
        onClick={() => setSelectedReason(item.reason)}
      >
        Подробнее
      </button>
    ) : (
      "—"
    ),
  ]);

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Подозрительные кейсы</h1>
          <p className="subtitle">
            Выявление отклонений: медиана, перцентили, IQR, z-score
          </p>
        </div>
        <button
          className="primary-button calc-button"
          onClick={handleDetect}
          disabled={detectLoading}
        >
          {detectLoading ? "Анализ..." : "Запустить поиск аномалий"}
        </button>
      </header>

      {detectResult && (
        <div className="upload-result stats-panel">
          <p>{detectResult.message}</p>
          <p>
            Проанализировано: {detectResult.cases_analyzed}, найдено:{" "}
            {detectResult.anomalies_found}. Медиана:{" "}
            {formatCurrency(detectResult.median_cost)}, P75:{" "}
            {formatCurrency(detectResult.percentile_75)}, P95:{" "}
            {formatCurrency(detectResult.percentile_95)}, IQR верхняя граница:{" "}
            {formatCurrency(detectResult.iqr_upper_bound)}
          </p>
        </div>
      )}
      {detectError && <p className="error">{detectError}</p>}

      <DataTable
        title="Аномально дорогие кейсы"
        columns={[
          "Case ID",
          "Стоимость",
          "Ожидаемая",
          "Отклонение",
          "Отклонение %",
          "Score",
          "Метод",
          "Причина",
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

      {selectedReason && (
        <div className="modal-overlay" onClick={() => setSelectedReason(null)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <h3>Причина аномальности</h3>
            <p>{selectedReason}</p>
            <button
              type="button"
              className="primary-button"
              onClick={() => setSelectedReason(null)}
            >
              Закрыть
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
