const OUTCOME_STYLES = {
  PASS: 'bg-emerald-100 text-emerald-800 border-emerald-200',
  FAIL: 'bg-rose-100 text-rose-800 border-rose-200',
  PARTIAL: 'bg-amber-100 text-amber-800 border-amber-200',
  UNVERIFIABLE: 'bg-slate-100 text-slate-700 border-slate-200',
  PROVIDER_ERROR: 'bg-purple-100 text-purple-800 border-purple-200',
  completed: 'bg-emerald-100 text-emerald-800 border-emerald-200',
  running: 'bg-sky-100 text-sky-800 border-sky-200',
  started: 'bg-sky-100 text-sky-800 border-sky-200',
  failed: 'bg-rose-100 text-rose-800 border-rose-200',
};

export function StatusBadge({ label }) {
  const value = label || 'UNKNOWN';
  const style =
    OUTCOME_STYLES[value] || 'bg-slate-100 text-slate-700 border-slate-200';

  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold tracking-wide ${style}`}
    >
      {value}
    </span>
  );
}
