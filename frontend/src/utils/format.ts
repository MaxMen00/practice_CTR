export function formatCurrency(value: string | number | null): string {
  if (value === null || value === undefined) return "—";
  return new Intl.NumberFormat("ru-RU", {
    style: "currency",
    currency: "RUB",
    maximumFractionDigits: 0,
  }).format(Number(value));
}

export function formatNumber(value: number | null): string {
  if (value === null || value === undefined) return "—";
  return new Intl.NumberFormat("ru-RU").format(value);
}

export function formatPercent(value: string | number | null): string {
  if (value === null || value === undefined) return "—";
  return `${Number(value).toFixed(1)}%`;
}
