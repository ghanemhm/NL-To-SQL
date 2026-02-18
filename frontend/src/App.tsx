import { useCallback, useEffect, useState } from "react";
import { api } from "./lib/api";
import type { HistoryItem, QueryResponse, SchemaResponse } from "./types";
import { QueryConsole } from "./components/QueryConsole";
import { ResultsPanel } from "./components/ResultsPanel";
import { HistorySidebar } from "./components/HistorySidebar";
import { SchemaBrowser } from "./components/SchemaBrowser";
import "./App.css";

export default function App() {
  const [schema, setSchema] = useState<SchemaResponse | null>(null);
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [result, setResult] = useState<QueryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const loadSchema = useCallback(async () => {
    try {
      const s = await api.schema();
      setSchema(s);
    } catch {
      // schema unavailable — not fatal
    }
  }, []);

  const loadHistory = useCallback(async () => {
    try {
      const h = await api.history();
      setHistory(h);
    } catch {
      // history unavailable — not fatal
    }
  }, []);

  useEffect(() => {
    loadSchema();
    loadHistory();
  }, [loadSchema, loadHistory]);

  const handleQuery = async (question: string, dataset: string, improveContext?: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.query(question, dataset, improveContext);
      setResult(res);
      await loadHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  const handleSelectHistory = (item: HistoryItem) => {
    // Re-run query from history
    handleQuery(item.question, item.dataset);
  };

  const handleDeleteHistory = async (id: number) => {
    try {
      await api.deleteHistory(id);
      setHistory((prev) => prev.filter((h) => h.id !== id));
    } catch {
      // ignore
    }
  };

  return (
    <div className="app-layout">
      <header className="app-header">
        <div className="app-header-brand">
          <span className="brand-icon">⚡</span>
          <span className="brand-name">NL → SQL</span>
          <span className="brand-sub">Analytics Assistant</span>
        </div>
        <button
          className="sidebar-toggle"
          onClick={() => setSidebarOpen((o) => !o)}
          title="Toggle history"
        >
          {sidebarOpen ? "Hide History" : "Show History"}
        </button>
      </header>

      <div className="app-body">
        <aside className="schema-panel">
          <SchemaBrowser schema={schema} />
        </aside>

        <main className="main-panel">
          <QueryConsole
            schema={schema}
            loading={loading}
            onQuery={handleQuery}
          />
          {error && (
            <div className="error-banner">
              <strong>Error:</strong> {error}
            </div>
          )}
          {result && !loading && (
            <ResultsPanel result={result} onImprove={(ctx) => handleQuery(result.question, result.dataset, ctx)} />
          )}
          {loading && (
            <div className="loading-state">
              <div className="spinner" />
              <span>Generating SQL and querying database...</span>
            </div>
          )}
        </main>

        {sidebarOpen && (
          <aside className="history-panel">
            <HistorySidebar
              history={history}
              onSelect={handleSelectHistory}
              onDelete={handleDeleteHistory}
            />
          </aside>
        )}
      </div>
    </div>
  );
}
