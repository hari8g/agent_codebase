export type InvokePayload = {
  session_id: string;
  repo: string;
  message: string;
};

const API_BASE = import.meta.env.VITE_API_URL || "";

export async function invokeAgent(payload: InvokePayload, token?: string) {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(`${API_BASE}/agent/invoke`, {
    method: "POST",
    headers,
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    throw new Error(`invoke failed: ${res.status}`);
  }
  return res.json();
}
