import type { HistoryItem } from "../types";
import "./HistorySidebar.css";

interface Props {
  history: HistoryItem[];
  onSelect: (item: HistoryItem) => void;
  onDelete: (id: number) => void;
}

function timeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

export function HistorySidebar({ history, onSelect, onDelete }: Props) {
  return (
    <div className="history-sidebar">
      <div className="history-header">
        History
        <span className="history-count">{history.length}</span>
      </div>
      {history.length === 0 ? (
        <div className="history-empty">No queries yet.</div>
      ) : (
        <ul className="history-list">
          {history.map((item) => (
            <li key={item.id} className="history-item">
              <button className="history-select" onClick={() => onSelect(item)}>
                <span className="history-dataset">{item.dataset}</span>
                <span className="history-question">{item.question}</span>
                <div className="history-meta">
                  <span>{item.row_count ?? 0} rows</span>
                  {item.chart_type && (
                    <span className="history-chart">{item.chart_type}</span>
                  )}
                  <span className="history-time">{timeAgo(item.created_at)}</span>
                </div>
              </button>
              <button
                className="history-delete"
                onClick={(e) => { e.stopPropagation(); onDelete(item.id); }}
                title="Delete"
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
