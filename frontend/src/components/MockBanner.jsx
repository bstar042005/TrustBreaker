import { Info } from 'lucide-react';
import { IS_MOCK_MODE } from '../services/api';

export function MockBanner() {
  if (!IS_MOCK_MODE) return null;

  return (
    <div
      role="status"
      className="flex h-10 items-center justify-between border-b border-amber-200 bg-amber-50/80 px-6 text-xs text-amber-900"
    >
      <div className="flex items-center gap-2">
        <Info className="h-3.5 w-3.5 shrink-0 text-amber-700" />
        <span>
          <span className="font-semibold">Mock Data Mode:</span> Displaying
          sample demonstration records only — not real model outputs.
        </span>
      </div>
      <span className="hidden rounded border border-amber-300 bg-white/70 px-2 py-0.5 font-mono text-[11px] text-amber-800 sm:inline-block">
        VITE_USE_MOCK=true
      </span>
    </div>
  );
}
