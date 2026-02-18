import type { DebugInfo } from "../types";
import "./DebugPanel.css";

interface Props {
  debug: DebugInfo;
}

export function DebugPanel({ debug }: Props) {
  return (
    <div className="debug-panel">
      <section className="debug-section">
        <h4 className="debug-section-title">Prompt sent to model</h4>
        <pre className="debug-pre">{debug.prompt}</pre>
      </section>
      <section className="debug-section">
        <h4 className="debug-section-title">Raw model response</h4>
        <pre className="debug-pre">{debug.raw_response}</pre>
      </section>
      <section className="debug-section">
        <h4 className="debug-section-title">Validated SQL (after guardrails)</h4>
        <pre className="debug-pre debug-pre--sql">{debug.validated_sql}</pre>
      </section>
    </div>
  );
}
