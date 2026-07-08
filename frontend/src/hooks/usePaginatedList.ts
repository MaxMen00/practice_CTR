import { useCallback, useEffect, useState } from "react";
import type { PaginatedResponse } from "../types/pagination";
import { PAGE_SIZE } from "../types/pagination";

export function usePaginatedList<T>(
  fetcher: (page: number, pageSize: number) => Promise<PaginatedResponse<T>>,
  pageSize: number = PAGE_SIZE,
) {
  const [page, setPage] = useState(1);
  const [data, setData] = useState<PaginatedResponse<T> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(() => {
    setLoading(true);
    setError(null);
    fetcher(page, pageSize)
      .then(setData)
      .catch((err) =>
        setError(err instanceof Error ? err.message : "Unknown error"),
      )
      .finally(() => setLoading(false));
  }, [fetcher, page, pageSize]);

  useEffect(() => {
    reload();
  }, [reload]);

  return {
    items: data?.items ?? [],
    total: data?.total ?? 0,
    page,
    pageSize,
    totalPages: data?.total_pages ?? 0,
    setPage,
    loading,
    error,
    reload,
  };
}
