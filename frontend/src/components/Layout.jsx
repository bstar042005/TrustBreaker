import {
  Activity,
  BarChart3,
  FileCheck2,
  FlaskConical,
  Languages,
  PanelLeftClose,
  PanelLeftOpen,
  PlayCircle,
  ShieldAlert,
} from 'lucide-react';
import { useState } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import { MockBanner } from './MockBanner';

const PRIMARY_NAV = [
  { to: '/runs', label: 'Runs', icon: PlayCircle },
  { to: '/results', label: 'Results', icon: Activity },
];

const ANALYTICS_NAV = [
  { to: '/failures', label: 'Failure Explorer', icon: ShieldAlert, enabled: true },
  { to: '/languages', label: 'Language Consistency', icon: Languages, enabled: true },
  { to: '/verifier', label: 'Verifier Accuracy', icon: FileCheck2, enabled: true },
  { to: '/mitigation', label: 'Mitigation', icon: BarChart3, enabled: true },
];

export function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(true);

  return (
    <div className="flex min-h-screen bg-[#FAF7F2] text-[#1B274A]">
      <aside
        className={`flex shrink-0 flex-col border-r border-[#141E3A] bg-[#1B274A] text-white transition-all duration-200 ${
          sidebarOpen ? 'w-60' : 'w-16'
        }`}
      >
        {/* Brand + Collapse Toggle */}
        <div
          className={`flex h-14 items-center border-b border-white/10 px-3 ${
            sidebarOpen ? 'justify-between' : 'justify-center'
          }`}
        >
          {sidebarOpen && (
            <div className="flex items-center gap-2.5 overflow-hidden pl-1">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-[#F38C2B] text-white shadow-xs">
                <FlaskConical className="h-4 w-4" />
              </div>
              <div className="truncate">
                <div className="text-sm font-bold tracking-tight text-white">
                  TrustBreaker
                </div>
                <div className="text-[11px] text-[#E7D7BA]/80">
                  Evaluation Suite
                </div>
              </div>
            </div>
          )}

          <button
            type="button"
            onClick={() => setSidebarOpen((open) => !open)}
            aria-label={sidebarOpen ? 'Close sidebar' : 'Open sidebar'}
            title={sidebarOpen ? 'Close sidebar' : 'Open sidebar'}
            className="flex h-8 w-8 items-center justify-center rounded-md text-[#E7D7BA] transition-colors hover:bg-white/10 hover:text-white"
          >
            {sidebarOpen ? (
              <PanelLeftClose className="h-4 w-4" />
            ) : (
              <PanelLeftOpen className="h-4 w-4" />
            )}
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 space-y-6 p-2.5" aria-label="Main navigation">
          <div className="space-y-1">
            {sidebarOpen && (
              <div className="px-2.5 pb-1 text-[11px] font-semibold uppercase tracking-wider text-[#E7D7BA]/60">
                Execution
              </div>
            )}
            {PRIMARY_NAV.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                title={!sidebarOpen ? label : undefined}
                className={({ isActive }) =>
                  `flex items-center rounded-md px-2.5 py-2 text-sm font-medium transition-colors ${
                    sidebarOpen ? 'gap-3' : 'justify-center'
                  } ${
                    isActive
                      ? 'bg-white/12 text-white ring-1 ring-[#F38C2B]/60'
                      : 'text-slate-300 hover:bg-white/8 hover:text-white'
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    <Icon
                      className={`h-4 w-4 shrink-0 ${
                        isActive ? 'text-[#F38C2B]' : ''
                      }`}
                    />
                    {sidebarOpen && <span className="truncate">{label}</span>}
                  </>
                )}
              </NavLink>
            ))}
          </div>

          <div className="space-y-1">
            {sidebarOpen && (
              <div className="px-2.5 pb-1 text-[11px] font-semibold uppercase tracking-wider text-[#E7D7BA]/60">
                Analytics
              </div>
            )}
            {ANALYTICS_NAV.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                title={!sidebarOpen ? label : undefined}
                className={({ isActive }) =>
                  `flex items-center rounded-md px-2.5 py-2 text-sm font-medium transition-colors ${
                    sidebarOpen ? 'gap-3' : 'justify-center'
                  } ${
                    isActive
                      ? 'bg-white/12 text-white ring-1 ring-[#F38C2B]/60'
                      : 'text-slate-300 hover:bg-white/8 hover:text-white'
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    <Icon
                      className={`h-4 w-4 shrink-0 ${
                        isActive ? 'text-[#F38C2B]' : ''
                      }`}
                    />
                    {sidebarOpen && <span className="truncate">{label}</span>}
                  </>
                )}
              </NavLink>
            ))}
          </div>
        </nav>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <MockBanner />
        <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
