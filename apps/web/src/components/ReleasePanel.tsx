type Props = {
  release?: Record<string, unknown>;
};

export function ReleasePanel({ release }: Props) {
  return (
    <div className="panel">
      <h2>Release</h2>
      <pre>{JSON.stringify(release, null, 2)}</pre>
    </div>
  );
}
