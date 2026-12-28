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
        className="flex h-10 items-center justify-between border-b border-[#E7D7BA] bg-[#E7D7BA]/45 px-6 text-xs text-[#1B274A]"
      >
        <div className="flex items-center gap-2">
          <Info className="h-3.5 w-3.5 shrink-0 text-[#F38C2B]" />
          <span>
            <span className="font-semibold">Mock Data Mode:</span> Displaying
            sample demonstration records only — not real model outputs.
          </span>
        </div>
        <span className="hidden rounded border border-[#E7D7BA] bg-white/80 px-2 py-0.5 font-mono text-[11px] font-medium text-[#1B274A] sm:inline-block">
          VITE_USE_MOCK=true
        </span>
      </div>
    );
  }

  return (
    <div
      role="status"
      className="flex h-10 items-center justify-between border-b border-[#E7D7BA] bg-white px-6 text-xs text-[#1B274A]"
    >
      <div className="flex items-center gap-2">
        {apiStatus === 'connected' ? (
          <>
            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
            <span className="font-medium">Backend API connected</span>
          </>
        ) : apiStatus === 'offline' ? (
          <>
            <WifiOff className="h-3.5 w-3.5 text-rose-600" />
            <span className="font-medium text-rose-700">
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
