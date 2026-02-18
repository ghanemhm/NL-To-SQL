import {
  BarChart, Bar, LineChart, Line,
  PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer,
} from "recharts";
import type { ChartConfig } from "../types";

interface Props {
  chartType: "line" | "bar" | "pie" | "table";
  chartConfig: ChartConfig;
}

const COLORS = [
  "#6366f1", "#22c55e", "#f59e0b", "#ef4444", "#06b6d4",
  "#8b5cf6", "#ec4899", "#14b8a6", "#f97316", "#84cc16",
];

export function ChartRenderer({ chartType, chartConfig }: Props) {
  const { data = [], dataKey = "", valueKeys = [] } = chartConfig;

  if (!data.length || !dataKey) {
    return <div className="chart-empty">No chart data available.</div>;
  }

  const commonProps = {
    margin: { top: 8, right: 20, left: 0, bottom: 40 },
  };

  if (chartType === "line") {
    return (
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data} {...commonProps}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2e3350" />
          <XAxis dataKey={dataKey} tick={{ fill: "#94a3b8", fontSize: 11 }} angle={-35} textAnchor="end" />
          <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} />
          <Tooltip contentStyle={{ background: "#1a1d27", border: "1px solid #2e3350", borderRadius: 6 }} />
          <Legend wrapperStyle={{ color: "#94a3b8", fontSize: 12 }} />
          {valueKeys.map((key, i) => (
            <Line
              key={key}
              type="monotone"
              dataKey={key}
              stroke={COLORS[i % COLORS.length]}
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4 }}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    );
  }

  if (chartType === "bar") {
    return (
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data} {...commonProps}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2e3350" />
          <XAxis dataKey={dataKey} tick={{ fill: "#94a3b8", fontSize: 11 }} angle={-35} textAnchor="end" />
          <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} />
          <Tooltip contentStyle={{ background: "#1a1d27", border: "1px solid #2e3350", borderRadius: 6 }} />
          <Legend wrapperStyle={{ color: "#94a3b8", fontSize: 12 }} />
          {valueKeys.map((key, i) => (
            <Bar key={key} dataKey={key} fill={COLORS[i % COLORS.length]} radius={[3, 3, 0, 0]} />
          ))}
        </BarChart>
      </ResponsiveContainer>
    );
  }

  if (chartType === "pie") {
    const valueKey = valueKeys[0] ?? "";
    return (
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={data}
            dataKey={valueKey}
            nameKey={dataKey}
            cx="50%"
            cy="50%"
            outerRadius={110}
            label={({ name, value, percent }) =>
              `${name}: ${Number(value).toLocaleString()} (${(percent * 100).toFixed(0)}%)`
            }
            labelLine={false}
          >
            {data.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip contentStyle={{ background: "#1a1d27", border: "1px solid #2e3350", borderRadius: 6 }} />
        </PieChart>
      </ResponsiveContainer>
    );
  }

  return null;
}
