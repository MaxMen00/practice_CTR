import ReactECharts from "echarts-for-react";
import type { ChartSeriesItem } from "../../types";

interface LineChartProps {
  title: string;
  data: ChartSeriesItem[];
}

function formatRub(value: number): string {
  return new Intl.NumberFormat("ru-RU", {
    maximumFractionDigits: 0,
  }).format(value);
}

export function LineChart({ title, data }: LineChartProps) {
  if (data.length === 0) {
    return (
      <div className="chart-card chart-empty">
        <h3>{title}</h3>
        <p>Нет данных для отображения. Запустите расчёт стоимости.</p>
      </div>
    );
  }

  const option = {
    title: {
      text: title,
      left: 0,
      textStyle: { fontSize: 14, fontWeight: 600, color: "#374151" },
    },
    tooltip: {
      trigger: "axis",
      formatter: (params: Array<{ name: string; value: number }>) => {
        const point = params[0];
        return `${point.name}<br/>${formatRub(point.value)} ₽`;
      },
    },
    grid: { left: 50, right: 20, top: 50, bottom: 60 },
    xAxis: {
      type: "category",
      data: data.map((item) => item.name),
      axisLabel: { rotate: 35, fontSize: 11 },
    },
    yAxis: {
      type: "value",
      axisLabel: { formatter: (v: number) => formatRub(v) },
    },
    series: [
      {
        type: "line",
        data: data.map((item) => item.value),
        smooth: true,
        areaStyle: { opacity: 0.15 },
        itemStyle: { color: "#059669" },
        lineStyle: { width: 2, color: "#059669" },
      },
    ],
  };

  return (
    <div className="chart-card">
      <ReactECharts option={option} style={{ height: 360 }} notMerge lazyUpdate />
    </div>
  );
}
