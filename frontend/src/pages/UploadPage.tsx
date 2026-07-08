import { useState } from "react";
import {
  calculateCosts,
  generateSampleData,
  uploadDepartments,
  uploadEmployees,
  uploadOperations,
} from "../api/client";
import type { CalculateResult, SampleGenerateResult, UploadResult } from "../types";
import { formatCurrency } from "../utils/format";

interface UploadCardProps {
  title: string;
  description: string;
  onUpload: (file: File) => Promise<UploadResult>;
}

function UploadCard({ title, description, onUpload }: UploadCardProps) {
  const [result, setResult] = useState<UploadResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleChange(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const uploadResult = await onUpload(file);
      setResult(uploadResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
      event.target.value = "";
    }
  }

  return (
    <article className="upload-card">
      <h3>{title}</h3>
      <p>{description}</p>
      <label className="upload-button">
        {loading ? "Загрузка..." : "Выбрать CSV"}
        <input type="file" accept=".csv,text/csv" onChange={handleChange} disabled={loading} />
      </label>
      {result && (
        <div className="upload-result">
          <p>
            Создано: {result.created}, обновлено: {result.updated}, пропущено:{" "}
            {result.skipped}
          </p>
          {result.errors.length > 0 && (
            <ul>
              {result.errors.slice(0, 3).map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          )}
        </div>
      )}
      {error && <p className="error">{error}</p>}
    </article>
  );
}

export function UploadPage() {
  const [sampleResult, setSampleResult] = useState<SampleGenerateResult | null>(null);
  const [sampleError, setSampleError] = useState<string | null>(null);
  const [sampleLoading, setSampleLoading] = useState(false);
  const [calcResult, setCalcResult] = useState<CalculateResult | null>(null);
  const [calcError, setCalcError] = useState<string | null>(null);
  const [calcLoading, setCalcLoading] = useState(false);

  async function handleGenerateSample() {
    setSampleLoading(true);
    setSampleError(null);
    setSampleResult(null);

    try {
      const result = await generateSampleData();
      setSampleResult(result);
    } catch (err) {
      setSampleError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setSampleLoading(false);
    }
  }

  async function handleCalculateCosts() {
    setCalcLoading(true);
    setCalcError(null);
    setCalcResult(null);

    try {
      const result = await calculateCosts();
      setCalcResult(result);
    } catch (err) {
      setCalcError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setCalcLoading(false);
    }
  }

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Загрузка данных</h1>
          <p className="subtitle">
            Импорт справочников и журнала операций из CSV
          </p>
        </div>
      </header>

      <section className="upload-grid">
        <UploadCard
          title="Отделы"
          description="department_code, department_name, default_hourly_rate"
          onUpload={uploadDepartments}
        />
        <UploadCard
          title="Сотрудники"
          description="employee_id, employee_name, department_code, position, hourly_rate"
          onUpload={uploadEmployees}
        />
        <UploadCard
          title="Операции"
          description="case_id, operation_id, operation_name, employee_id, department_code, duration_minutes"
          onUpload={uploadOperations}
        />
      </section>

      <section className="action-section">
        <h2>Генерация тестовых данных</h2>
        <p>
          Создание набора для проверки: 8 отделов, 60 сотрудников, 500 кейсов,
          3000 операций.
        </p>
        <button
          className="primary-button"
          onClick={handleGenerateSample}
          disabled={sampleLoading}
        >
          {sampleLoading ? "Генерация..." : "Сгенерировать тестовые данные"}
        </button>
        {sampleResult && (
          <div className="upload-result">
            <p>{sampleResult.message}</p>
            <p>
              Отделы: {sampleResult.departments_created}, сотрудники:{" "}
              {sampleResult.employees_created}, кейсы: {sampleResult.cases_created},
              операции: {sampleResult.operations_created}
            </p>
          </div>
        )}
        {sampleError && <p className="error">{sampleError}</p>}
      </section>

      <section className="action-section">
        <h2>Расчёт стоимости</h2>
        <p>
          Рассчитывает стоимость каждой операции по формуле: длительность / 60 ×
          ставка. Ставка берётся от сотрудника, отдела или базовая по умолчанию.
        </p>
        <button
          className="primary-button calc-button"
          onClick={handleCalculateCosts}
          disabled={calcLoading}
        >
          {calcLoading ? "Расчёт..." : "Запустить расчёт стоимости"}
        </button>
        {calcResult && (
          <div className="upload-result">
            <p>{calcResult.message}</p>
            <p>
              Операций: {calcResult.operations_calculated}, кейсов:{" "}
              {calcResult.cases_updated}, общая стоимость:{" "}
              {formatCurrency(calcResult.total_cost)}
            </p>
          </div>
        )}
        {calcError && <p className="error">{calcError}</p>}
      </section>
    </div>
  );
}
