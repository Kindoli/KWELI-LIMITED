type Fact = [label: string, value: string | number | null | undefined];

/** Names and values in two columns. Facts that nobody gave are left out. */
export function FactList({ facts }: { facts: Fact[] }) {
  const known = facts.filter(([, value]) => value !== null && value !== undefined && value !== "");
  return (
    <dl className="grid gap-x-10 sm:grid-cols-2">
      {known.map(([label, value], index) => (
        <div key={index} className="flex justify-between gap-4 border-b border-green-900/15 py-3 text-sm">
          <dt className="text-ink-600">{label}</dt>
          <dd className="min-w-0 break-words text-right font-semibold">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
