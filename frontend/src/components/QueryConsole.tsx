import { useState } from "react";
import type { SchemaResponse } from "../types";
import "./QueryConsole.css";

interface Props {
  schema: SchemaResponse | null;
  loading: boolean;
  onQuery: (question: string, dataset: string) => void;
}

const EXAMPLE_QUESTIONS: Record<string, string[]> = {
  sales: [
    "What are the top 5 products by total revenue?",
    "Show monthly revenue trends for 2024",
    "Which region has the highest average order value?",
    "How many orders does each category have?",
  ],
  users: [
    "How many users signed up per month?",
    "What is the breakdown of users by plan?",
    "Which countries have the most active users?",
    "How many users are on the pro or enterprise plan?",
  ],
  marketing: [
    "Which campaign has the best conversion rate?",
    "What is the cost per conversion for each channel?",
    "Show total spend and conversions by channel",
    "Which campaign generated the most clicks?",
  ],
  employees: [
    "What is the average salary by department?",
    "Which department has the most employees?",
    "Show headcount by location",
    "Who are the top 10 highest paid employees?",
  ],
};

export function QueryConsole({ schema, loading, onQuery }: Props) {
  const datasets = schema ? Object.keys(schema.tables) : ["sales", "users", "marketing"];
  const [question, setQuestion] = useState("");
  const [dataset, setDataset] = useState(datasets[0] ?? "sales");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || loading) return;
    onQuery(question.trim(), dataset);
  };

  const handleExample = (q: string) => {
    setQuestion(q);
  };

  return (
    <div className="query-console">
      <form onSubmit={handleSubmit} className="query-form">
        <div className="query-top">
          <select
            value={dataset}
            onChange={(e) => setDataset(e.target.value)}
            className="dataset-select"
            disabled={loading}
          >
            {datasets.map((d) => (
              <option key={d} value={d}>
                {d}
              </option>
            ))}
          </select>
          <button type="submit" className="run-btn" disabled={loading || !question.trim()}>
            {loading ? "Running..." : "Run Query"}
          </button>
        </div>

        <textarea
          className="question-input"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your data in plain English…"
          rows={3}
          disabled={loading}
          onKeyDown={(e) => {
            if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
              handleSubmit(e as unknown as React.FormEvent);
            }
          }}
        />
        <span className="hint">Ctrl+Enter to run</span>
      </form>

      <div className="examples">
        <span className="examples-label">Try:</span>
        {(EXAMPLE_QUESTIONS[dataset] ?? []).map((q) => (
          <button
            key={q}
            className="example-chip"
            onClick={() => handleExample(q)}
            disabled={loading}
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  );
}
