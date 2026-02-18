export interface SchemaColumn {
  name: string;
  type: string;
  nullable: boolean;
}

export interface SchemaResponse {
  tables: Record<string, SchemaColumn[]>;
}

export interface DebugInfo {
  prompt: string;
  raw_response: string;
  validated_sql: string;
}

export interface QueryResponse {
  id: number;
  question: string;
  dataset: string;
  sql: string;
  explanation: string;
  columns: string[];
  rows: (string | number | boolean | null)[][];
  row_count: number;
  execution_time_ms: number;
  chart_type: "line" | "bar" | "pie" | "table";
  chart_config: ChartConfig;
  debug: DebugInfo | null;
  created_at: string;
}

export interface ChartConfig {
  dataKey?: string;
  valueKeys?: string[];
  data?: Record<string, unknown>[];
}

export interface HistoryItem {
  id: number;
  question: string;
  dataset: string;
  generated_sql: string;
  explanation: string | null;
  execution_time_ms: number | null;
  row_count: number | null;
  chart_type: string | null;
  created_at: string;
}
