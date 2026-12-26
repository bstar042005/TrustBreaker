import { ArrowDownRight } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ErrorBar,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { getMitigationComparison, listRuns } from '../services/api';
import {
  computeOutcomeStats,
  formatPercent,
  formatRateWithCI,
} from '../utils/stats';

export function MitigationPage() {
  const [runs, setRuns] = useState([]);
  const [baselineRunId, setBaselineRunId] = useState('');
  const [mitigatedRunId, setMitigatedRunId] = useState('');
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;
    listRuns()
      .then((res) => {
        if (!active) return;
        const available = res.runs || [];
        setRuns(available);
        if (available.length >= 2) {
          setBaselineRunId(available[1].run_id);
          setMitigatedRunId(available[0].run_id);
        } else if (available.length === 1) {
          setBaselineRunId(available[0].run_id);
          setMitigatedRunId(available[0].run_id);
        }
      })
      .catch((err) => {
        if (active) setError(err.message || 'Failed to load runs.');
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!baselineRunId || !mitigatedRunId) return;
    let active = true;
    getMitigationComparison(baselineRunId, mitigatedRunId)
      .then((data) => {
        if (active) {
          setComparison(data);
          setError(null);
        }
      })
      .catch((err) => {
        if (active) {
          setError(err.message || 'Failed to load mitigation comparison.');
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [baselineRunId, mitigatedRunId]);

  const rows = useMemo(() => {
    if (!comparison?.models) return [];
    return comparison.models.map((m) => {
      const base = computeOutcomeStats(m.baseline);
      const mit = computeOutcomeStats(m.mitigated);
      const delta =
        base.failureCI.rate !== null && mit.failureCI.rate !== null
          ? base.failureCI.rate - mit.failureCI.rate
          : null;
      return {
        model_name: m.model_name,
        base,
        mit,
        delta,
      };
    });
  }, [comparison]);

  const chartData = useMemo(() => {
    return rows.map((r) => {
      const basePct = (r.base.failureCI.rate ?? 0) * 100;
      const baseLow = (r.base.failureCI.lower ?? 0) * 100;
      const baseHigh = (r.base.failureCI.upper ?? 0) * 100;

      const mitPct = (r.mit.failureCI.rate ?? 0) * 100;
      const mitLow = (r.mit.failureCI.lower ?? 0) * 100;
      const mitHigh = (r.mit.failureCI.upper ?? 0) * 100;

      return {
        model: r.model_name,
        baseline: Number(basePct.toFixed(1)),
        baselineErr: [
          Number((basePct - baseLow).toFixed(1)),
          Number((baseHigh - basePct).toFixed(1)),
        ],
        mitigated: Number(mitPct.toFixed(1)),
        mitigatedErr: [
          Number((mitPct - mitLow).toFixed(1)),
          Number((mitHigh - mitPct).toFixed(1)),
        ],
      };
    });
  }, [rows]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">
            Mitigation Comparison
          </h1>
          <p className="mt-0.5 text-sm text-slate-500">
            Compare baseline vs mitigated failure rates with Wilson 95%
            confidence intervals. UNVERIFIABLE and PROVIDER_ERROR are kept
            separate.
          </p>
        </div>
        {comparison?.is_mock && (
          <span className="rounded border border-amber-200 bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-800">
            MOCK COMPARISON DATA
          </span>
        )}
      </div>

      {/* Run Selectors */}
      <div className="flex flex-wrap items-center gap-4 rounded-lg border border-slate-200 bg-white p-4 text-sm">
        <label className="flex items-center gap-2">
          <span className="font-medium text-slate-600">Baseline Run:</span>
          <select
            value={baselineRunId}
            onChange={(e) => setBaselineRunId(e.target.value)}
            className="rounded-md border border-slate-300 px-3 py-1.5 font-mono text-xs"
          >
            {runs.map((r) => (
              <option key={r.run_id} value={r.run_id}>
                {r.run_id}
              </option>
            ))}
          </select>
        </label>

        <label className="flex items-center gap-2">
          <span className="font-medium text-slate-600">Mitigated Run:</span>
          <select
            value={mitigatedRunId}
            onChange={(e) => setMitigatedRunId(e.target.value)}
            className="rounded-md border border-slate-300 px-3 py-1.5 font-mono text-xs"
          >
            {runs.map((r) => (
              <option key={r.run_id} value={r.run_id}>
                {r.run_id}
              </option>
            ))}
          </select>
        </label>

        {comparison?.strategy && (
          <span className="ml-auto text-xs text-slate-500">
            Strategy: <span className="font-medium">{comparison.strategy}</span>
          </span>
        )}
      </div>

      {error && (
        <div className="rounded-md border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      {loading && (
        <div className="rounded-lg border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
          Loading mitigation comparison...
        </div>
      )}

      {!loading && comparison && (
        <>
          <div className="grid gap-4 sm:grid-cols-2">
            {rows.map((r) => (
              <div
                key={r.model_name}
                className="rounded-lg border border-slate-200 bg-white p-4"
              >
                <div className="text-xs font-medium uppercase tracking-wider text-slate-500">
                  {r.model_name} — Failure Rate Change
                </div>
                <div className="mt-1 flex items-baseline gap-3">
                  <span className="text-2xl font-semibold tabular-nums text-slate-900">
                    {formatPercent(r.mit.failureCI.rate)}
                  </span>
                  <span className="text-xs text-slate-500">
                    from {formatPercent(r.base.failureCI.rate)}
                  </span>
                  {r.delta !== null && (
                    <span className="inline-flex items-center gap-0.5 rounded bg-emerald-50 px-1.5 py-0.5 text-xs font-medium text-emerald-700">
                      <ArrowDownRight className="h-3.5 w-3.5" />
                      {(r.delta * 100).toFixed(1)} pp
                    </span>
                  )}
                </div>
                <div className="mt-1 text-xs tabular-nums text-slate-500">
                  Mitigated: {formatRateWithCI(r.mit.failureCI)}
                </div>
              </div>
            ))}
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-5">
            <h2 className="mb-4 text-sm font-semibold text-slate-900">
              Baseline vs Mitigated Failure Rate (%) with Wilson 95% CIs
            </h2>
            <div className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={chartData}
                  margin={{ top: 10, right: 20, left: 0, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="model" tick={{ fontSize: 12 }} />
                  <YAxis unit="%" domain={[0, 100]} tick={{ fontSize: 12 }} />
                  <Tooltip formatter={(val) => `${val}%`} />
                  <Legend />
                  <Bar
                    dataKey="baseline"
                    name="Baseline Failure %"
                    fill="#94a3b8"
                    radius={[4, 4, 0, 0]}
                  >
                    <ErrorBar
                      dataKey="baselineErr"
                      width={4}
                      strokeWidth={1.5}
                      stroke="#475569"
                    />
                  </Bar>
                  <Bar
                    dataKey="mitigated"
                    name="Mitigated Failure %"
                    fill="#0f172a"
                    radius={[4, 4, 0, 0]}
                  >
                    <ErrorBar
                      dataKey="mitigatedErr"
                      width={4}
                      strokeWidth={1.5}
                      stroke="#1e293b"
                    />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="overflow-hidden rounded-lg border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-5 py-3">
              <h2 className="text-sm font-semibold text-slate-900">
                Detailed Comparison (Exact Denominators &amp; Separate Errors)
              </h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50/70 text-xs font-medium text-slate-500">
                  <tr>
                    <th className="px-4 py-2.5">Model</th>
                    <th className="px-4 py-2.5">Phase</th>
                    <th className="px-4 py-2.5">Failure Rate (95% CI)</th>
                    <th className="px-4 py-2.5">PASS</th>
                    <th className="px-4 py-2.5">FAIL</th>
                    <th className="px-4 py-2.5">PARTIAL</th>
                    <th className="px-4 py-2.5">UNVERIFIABLE</th>
                    <th className="px-4 py-2.5">PROVIDER_ERROR</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {rows.flatMap((r) => [
                    { phase: 'Baseline', stats: r.base, model: r.model_name },
                    { phase: 'Mitigated', stats: r.mit, model: r.model_name },
                  ]).map((entry) => (
                    <tr
                      key={`${entry.model}-${entry.phase}`}
                      className="hover:bg-slate-50/70"
                    >
                      <td className="px-4 py-3 font-medium text-slate-900">
                        {entry.model}
                      </td>
                      <td className="px-4 py-3 text-xs font-medium text-slate-600">
                        {entry.phase}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-slate-900">
                        {formatRateWithCI(entry.stats.failureCI)}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-emerald-700">
                        {entry.stats.pass}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-rose-700">
                        {entry.stats.fail}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-amber-700">
                        {entry.stats.partial}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-slate-500">
                        {entry.stats.unverifiable}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-purple-700">
                        {entry.stats.providerError}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
