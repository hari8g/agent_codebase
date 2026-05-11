import { useMemo, useState } from "react";
import { ChatPanel } from "./components/ChatPanel";
import { GovernancePanel } from "./components/GovernancePanel";
import { ReleasePanel } from "./components/ReleasePanel";
import { TracePanel } from "./components/TracePanel";

export default function App() {
  const [payload, setPayload] = useState<Record<string, unknown> | null>(null);

  const final = payload?.final_response as Record<string, unknown> | undefined;

  const trace = useMemo(() => {
    if (!payload) return [];
    return (payload.trace_steps as unknown[]) ?? [];
  }, [payload]);

  return (
    <div>
      <header style={{ padding: "16px 20px", borderBottom: "1px solid #1f2b45" }}>
        <strong>Agentic Codebase Governance</strong> — local engineering console
      </header>
      <div className="app-shell">
        <div>
          <ChatPanel
            onResult={(data) => {
              setPayload(data as Record<string, unknown>);
            }}
          />
          <div className="grid-two" style={{ marginTop: 12 }}>
            <GovernancePanel governance={final?.governance as Record<string, unknown>} />
            <ReleasePanel release={final?.release as Record<string, unknown>} />
          </div>
        </div>
        <div>
          <div className="panel">
            <h2>Response</h2>
            <div>Intent: {String(final?.intent ?? payload?.intent ?? "—")}</div>
            <div>Tools: {JSON.stringify(final?.selected_tools ?? [])}</div>
            <pre>{JSON.stringify(final ?? payload, null, 2)}</pre>
          </div>
          <TracePanel trace={trace} />
        </div>
      </div>
    </div>
  );
}
