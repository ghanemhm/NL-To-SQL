import { useState } from "react";
import type { QueryResponse } from "../types";
import { ChartRenderer } from "./ChartRenderer";
import { DebugPanel } from "./DebugPanel";
import "./ResultsPanel.css";

interface Props {
  result: QueryResponse;
  onImprove: (context: string) => void;
}

export function ResultsPanel({ result, onImprove }: Props) {
  const [activeTab, setActiveTab] = useState<"chart" | "table" | "sql" | "debug">("chart");
  const [improveText, setImproveText] = useState("");
  const [showImprove, setShowImprove] = useState(false);

  const hasChart = result.chart_type !== "table" && result.rows.length > 0;

  const handleImprove = () => {
    if (!improveText.trim()) return;
    onImprove(improveText.trim());
    setImproveText("");
    setShowImprove(false);
  };

  return (
    <div className="results-panel">
      {/* Meta bar */}
      <div className="results-meta">
        <span className="meta-stat">
          <strong>{result.row_count}</strong> row{result.row_count !== 1 ? "s" : ""}
        </span>
        <span className="meta-stat">
          <strong>{result.execution_time_ms.toFixed(1)}</strong> ms
        </span>
        <span className={`chart-badge chart-badge--${result.chart_type}`}>
          {result.chart_type}
        </span>
        <button className="improve-btn" onClick={() => setShowImprove((s) => !s)}>
          Refine query
        </button>
      </div>

      {/* Explanation */}
      {result.explanation && (
        <p className="explanation">{result.explanation}</p>
      )}

      {/* Improve form */}
      {showImprove && (
        <div className="improve-form">
          <input
            type="text"
            placeholder="E.g. 'filter to region North only' or 'group by month instead'"
            value={improveText}
            onChange={(e) => setImproveText(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleImprove()}
            className="improve-input"
          />
          <button onClick={handleImprove} className="improve-submit">
            Refine
          </button>
        </div>
      )}

      {/* Tabs */}
      <div className="tab-bar">
        {hasChart && (
          <button
            className={`tab ${activeTab === "chart" ? "tab--active" : ""}`}
            onClick={() => setActiveTab("chart")}
          >
            Chart
          </button>
        )}
        <button
          className={`tab ${activeTab === "table" ? "tab--active" : ""}`}
          onClick={() => setActiveTab("table")}
        >
          Table
        </button>
        <button
          className={`tab ${activeTab === "sql" ? "tab--active" : ""}`}
          onClick={() => setActiveTab("sql")}
        >
          SQL
        </button>
        {result.debug && (
          <button
            className={`tab ${activeTab === "debug" ? "tab--active" : ""}`}
            onClick={() => setActiveTab("debug")}
          >
            Debug
          </button>
        )}
      </div>

      {/* Tab content */}
      <div className="tab-content">
        {activeTab === "chart" && hasChart && (
          <ChartRenderer
            chartType={result.chart_type}
            chartConfig={result.chart_config}
          />
        )}

        {activeTab === "table" && (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  {result.columns.map((col) => (
                    <th key={col}>{col}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {result.rows.map((row, i) => (
                  <tr key={i}>
                    {row.map((cell, j) => (
                      <td key={j}>{cell == null ? <span className="null-val">null</span> : String(cell)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {activeTab === "sql" && (
          <pre className="sql-block">{result.sql}</pre>
        )}

        {activeTab === "debug" && result.debug && (
          <DebugPanel debug={result.debug} />
        )}
      </div>
    </div>
  );
}
