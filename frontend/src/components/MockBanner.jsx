import { CheckCircle2, Info, WifiOff } from 'lucide-react';
import { useEffect, useState } from 'react';
import { getHealth, IS_MOCK_MODE } from '../services/api';

export function MockBanner() {
  const [apiStatus, setApiStatus] = useState('checking');

  useEffect(() => {
    if (IS_MOCK_MODE) return undefined;
    let active = true;
    getHealth()
      .then(() => {
        if (active) setApiStatus('connected');
      })
      .catch(() => {
        if (active) setApiStatus('offline');
      });
    return () => {
      active = false;
    };
  }, []);

  if (IS_MOCK_MODE) {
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

  return (
    <div
      role="status"
      className="flex h-10 items-center justify-between border-b border-slate-200 bg-white px-6 text-xs text-slate-600"
    >
      <div className="flex items-center gap-2">
        {apiStatus === 'connected' ? (
          <>
            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
            <span>Backend API connected</span>
          </>
        ) : apiStatus === 'offline' ? (
          <>
            <WifiOff className="h-3.5 w-3.5 text-rose-600" />
            <span className="text-rose-700">
              Backend API unreachable — check VITE_API_BASE_URL
            </span>
          </>
        ) : (
          <span>Checking backend API health...</span>
        )}
      </div>
    </div>
  );
}
