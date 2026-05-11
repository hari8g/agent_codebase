import { FormEvent, useState } from "react";
import { invokeAgent } from "../api/client";

const samples = [
  "Explain this codebase",
  "Add CSV export to the downtime report",
  "Review this PR for governance",
  "Prepare next release",
  "Find impact area for auth change",
];

type Props = {
  onResult: (data: unknown) => void;
};

export function ChatPanel({ onResult }: Props) {
  const [message, setMessage] = useState(samples[1]);
  const [busy, setBusy] = useState(false);

  async function send(custom?: string) {
    const text = custom ?? message;
    setBusy(true);
    try {
      const data = await invokeAgent({
        session_id: "web-session",
        repo: "fms-platform",
        message: text,
      });
      onResult(data);
    } catch (err) {
      onResult({ error: String(err) });
    } finally {
      setBusy(false);
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void send();
  }

  return (
    <div className="panel">
      <h2>Conversational engineering</h2>
      <form onSubmit={onSubmit}>
        <textarea value={message} onChange={(e) => setMessage(e.target.value)} />
        <div>
          <button type="submit" disabled={busy}>
            {busy ? "Running…" : "Send"}
          </button>
        </div>
      </form>
      <div style={{ marginTop: 12 }}>
        {samples.map((s) => (
          <button type="button" className="secondary" key={s} onClick={() => void send(s)}>
            {s}
          </button>
        ))}
      </div>
    </div>
  );
}
