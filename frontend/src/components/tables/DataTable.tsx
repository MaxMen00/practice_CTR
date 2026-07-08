import { Pagination } from "./Pagination";

interface DataTableProps {
  title: string;
  subtitle?: string;
  columns: string[];
  rows: (string | number | null | React.ReactNode)[][];
  loading?: boolean;
  error?: string | null;
  total?: number;
  page?: number;
  pageSize?: number;
  totalPages?: number;
  onPageChange?: (page: number) => void;
}

export function DataTable({
  title,
  subtitle,
  columns,
  rows,
  loading,
  error,
  total = 0,
  page = 1,
  pageSize = 20,
  totalPages = 0,
  onPageChange,
}: DataTableProps) {
  if (loading) {
    return <div className="page">Загрузка...</div>;
  }

  if (error) {
    return (
      <div className="page">
        <h1>{title}</h1>
        <p className="error">{error}</p>
      </div>
    );
  }

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>{title}</h1>
          {subtitle && <p className="subtitle">{subtitle}</p>}
        </div>
        <span className="count-badge">Всего: {total}</span>
      </header>

      <div className="table-wrapper">
        <table className="data-table">
          <thead>
            <tr>
              {columns.map((column) => (
                <th key={column}>{column}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 ? (
              <tr>
                <td colSpan={columns.length} className="empty-cell">
                  Нет данных. Загрузите CSV или сгенерируйте тестовые данные.
                </td>
              </tr>
            ) : (
              rows.map((row, index) => (
                <tr key={index}>
                  {row.map((cell, cellIndex) => (
                    <td key={cellIndex}>{cell ?? "—"}</td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {onPageChange && (
        <Pagination
          page={page}
          totalPages={totalPages}
          total={total}
          pageSize={pageSize}
          onPageChange={onPageChange}
        />
      )}
    </div>
  );
}
