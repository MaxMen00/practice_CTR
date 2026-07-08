import ReactECharts from "echarts-for-react";
import type { ChartSeriesItem } from "../../types";

interface DistributionChartProps {
  title: string;
  data: ChartSeriesItem[];
}

export function DistributionChart({ title, data }: DistributionChartProps) {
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
        return `${point.name}<br/>${point.value} кейсов`;
      },
    },
    grid: { left: 40, right: 20, top: 50, bottom: 80 },
    xAxis: {
      type: "category",
      data: data.map((item) => item.name),
      axisLabel: { rotate: 25, interval: 0, fontSize: 11 },
    },
    yAxis: {
      type: "value",
      name: "Кейсов",
      minInterval: 1,
    },
    series: [
      {
        type: "bar",
        data: data.map((item) => item.value),
        itemStyle: { color: "#7c3aed", borderRadius: [4, 4, 0, 0] },
      },
    ],
  };

  return (
    <div className="chart-card">
      <ReactECharts option={option} style={{ height: 360 }} />
    </div>
  );
}
