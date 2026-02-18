import type { HistoryItem, QueryResponse, SchemaResponse } from "../types";

const BASE = "";  // proxied to http://localhost:8000 by Vite

async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail ?? "Unknown error");
  }
  return res.json() as Promise<T>;
}

export const api = {
  query(question: string, dataset: string, improveContext?: string): Promise<QueryResponse> {
    return request<QueryResponse>("/api/query", {
      method: "POST",
      body: JSON.stringify({
        question,
        dataset,
        improve_context: improveContext ?? null,
      }),
    });
  },

  history(limit = 50): Promise<HistoryItem[]> {
    return request<HistoryItem[]>(`/api/history?limit=${limit}`);
  },

  schema(): Promise<SchemaResponse> {
    return request<SchemaResponse>("/api/schema");
  },

  deleteHistory(id: number): Promise<void> {
    return request<void>(`/api/history/${id}`, { method: "DELETE" });
  },
};
