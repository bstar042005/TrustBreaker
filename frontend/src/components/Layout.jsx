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
  { to: '/languages', label: 'Language Consistency', icon: Languages, enabled: true },
  { to: '/verifier', label: 'Verifier Accuracy', icon: FileCheck2, enabled: true },
  { to: '/failures', label: 'Failure Explorer', icon: ShieldAlert, enabled: false },
  { to: '/mitigation', label: 'Mitigation', icon: BarChart3, enabled: false },
];

export function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(true);

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      <aside
        className={`flex shrink-0 flex-col border-r border-slate-200 bg-white transition-all duration-200 ${
          sidebarOpen ? 'w-60' : 'w-16'
        }`}
      >
        {/* Brand + Collapse Toggle */}
        <div
          className={`flex h-14 items-center border-b border-slate-200 px-3 ${
            sidebarOpen ? 'justify-between' : 'justify-center'
          }`}
        >
          {sidebarOpen && (
            <div className="flex items-center gap-2.5 overflow-hidden pl-1">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-slate-900 text-white">
                <FlaskConical className="h-4 w-4" />
              </div>
              <div className="truncate">
                <div className="text-sm font-semibold tracking-tight text-slate-900">
                  TrustBreaker
                </div>
                <div className="text-[11px] text-slate-500">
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
            className="flex h-8 w-8 items-center justify-center rounded-md text-slate-500 transition-colors hover:bg-slate-100 hover:text-slate-900"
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
              <div className="px-2.5 pb-1 text-[11px] font-medium uppercase tracking-wider text-slate-400">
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
                      ? 'bg-slate-100 text-slate-900'
                      : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                {sidebarOpen && <span className="truncate">{label}</span>}
              </NavLink>
            ))}
          </div>

          <div className="space-y-1">
            {sidebarOpen && (
              <div className="px-2.5 pb-1 text-[11px] font-medium uppercase tracking-wider text-slate-400">
                Analytics
              </div>
            )}
            {ANALYTICS_NAV.map(({ to, label, icon: Icon, enabled }) =>
              enabled ? (
                <NavLink
                  key={to}
                  to={to}
                  title={!sidebarOpen ? label : undefined}
                  className={({ isActive }) =>
                    `flex items-center rounded-md px-2.5 py-2 text-sm font-medium transition-colors ${
                      sidebarOpen ? 'gap-3' : 'justify-center'
                    } ${
                      isActive
                        ? 'bg-slate-100 text-slate-900'
                        : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                    }`
                  }
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  {sidebarOpen && <span className="truncate">{label}</span>}
                </NavLink>
              ) : (
                <div
                  key={label}
                  title={`${label} (Planned for TB-11)`}
                  className={`flex cursor-not-allowed items-center rounded-md px-2.5 py-2 text-sm text-slate-400 ${
                    sidebarOpen ? 'gap-3' : 'justify-center'
                  }`}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  {sidebarOpen && <span className="truncate">{label}</span>}
                </div>
              ),
            )}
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
