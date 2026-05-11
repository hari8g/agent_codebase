type Props = {
  governance?: Record<string, unknown>;
};

export function GovernancePanel({ governance }: Props) {
  const pre = governance?.precheck as Record<string, unknown> | undefined;
  const post = governance?.postcheck as Record<string, unknown> | undefined;
  return (
    <div className="panel">
      <h2>Governance</h2>
      <div>Score: {post?.score ?? "—"}</div>
      <div>Required gates: {(pre?.required_gates as string[])?.join(", ") || "—"}</div>
      <div>Blocked: {String(pre?.blocked ?? false)}</div>
      <pre>{JSON.stringify({ precheck: pre, postcheck: post }, null, 2)}</pre>
    </div>
  );
}
