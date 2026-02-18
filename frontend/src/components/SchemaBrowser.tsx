import { useState } from "react";
import type { SchemaResponse } from "../types";
import "./SchemaBrowser.css";

interface Props {
  schema: SchemaResponse | null;
}

export function SchemaBrowser({ schema }: Props) {
  const [expanded, setExpanded] = useState<Set<string>>(new Set());

  const toggle = (table: string) => {
    setExpanded((prev) => {
      const next = new Set(prev);
      next.has(table) ? next.delete(table) : next.add(table);
      return next;
    });
  };

  return (
    <div className="schema-browser">
      <div className="schema-header">Schema</div>
      {!schema ? (
        <div className="schema-loading">Loading…</div>
      ) : (
        Object.entries(schema.tables).map(([table, columns]) => (
          <div key={table} className="schema-table">
            <button className="schema-table-btn" onClick={() => toggle(table)}>
              <span className="table-icon">⊞</span>
              <span className="table-name">{table}</span>
              <span className="chevron">{expanded.has(table) ? "▾" : "▸"}</span>
            </button>
            {expanded.has(table) && (
              <ul className="schema-cols">
                {columns.map((col) => (
                  <li key={col.name} className="schema-col">
                    <span className="col-name">{col.name}</span>
                    <span className="col-type">{col.type}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        ))
      )}
    </div>
  );
}
