type Props = {
  trace?: unknown;
};

export function TracePanel({ trace }: Props) {
  return (
    <div className="panel">
      <h2>Trace</h2>
      <pre>{JSON.stringify(trace, null, 2)}</pre>
    </div>
  );
}
