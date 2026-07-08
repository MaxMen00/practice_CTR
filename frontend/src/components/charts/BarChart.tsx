import ReactECharts from "echarts-for-react";
import type { ChartSeriesItem } from "../../types";

interface BarChartProps {
  title: string;
  data: ChartSeriesItem[];
  horizontal?: boolean;
  color?: string;
}

function formatRub(value: number): string {
  return new Intl.NumberFormat("ru-RU", {
    maximumFractionDigits: 0,
  }).format(value);
}

export function BarChart({
  title,
  data,
  horizontal = false,
  color = "#2563eb",
}: BarChartProps) {
  const names = data.map((item) => item.name);
  const values = data.map((item) => item.value);

  const option = {
    title: {
      text: title,
      left: 0,
      textStyle: { fontSize: 14, fontWeight: 600, color: "#374151" },
    },
    tooltip: {
      trigger: "axis",
      axisPointer: { type: "shadow" },
      formatter: (params: Array<{ name: string; value: number }>) => {
        const point = params[0];
        return `${point.name}<br/>${formatRub(point.value)} ₽`;
      },
    },
    grid: { left: horizontal ? 120 : 40, right: 20, top: 50, bottom: horizontal ? 20 : 80 },
    xAxis: horizontal
      ? { type: "value", axisLabel: { formatter: (v: number) => formatRub(v) } }
      : {
          type: "category",
          data: names,
          axisLabel: { rotate: 35, interval: 0, fontSize: 11 },
        },
    yAxis: horizontal
      ? { type: "category", data: names, inverse: true, axisLabel: { fontSize: 11 } }
      : { type: "value", axisLabel: { formatter: (v: number) => formatRub(v) } },
    series: [
      {
        type: "bar",
        data: values,
        itemStyle: { color, borderRadius: horizontal ? [0, 4, 4, 0] : [4, 4, 0, 0] },
      },
    ],
  };

  return (
    <div className="chart-card">
      <ReactECharts option={option} style={{ height: horizontal ? 320 : 360 }} />
    </div>
  );
}
