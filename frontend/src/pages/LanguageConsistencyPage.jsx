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
import { getAnalyticsSummary } from '../services/api';
import {
  computeFlipRate,
  computeOutcomeStats,
  formatPercent,
  formatRateWithCI,
} from '../utils/stats';

const MODEL_COLORS = {
  gemini: '#0f172a',
  llama: '#6366f1',
};

export function LanguageConsistencyPage() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;
    getAnalyticsSummary()
      .then((data) => {
        if (active) setSummary(data);
      })
      .catch((err) => {
        if (active) setError(err.message || 'Failed to load analytics summary.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const groupRows = useMemo(() => {
    if (!summary?.groups) return [];
    return summary.groups.map((g) => {
      const stats = computeOutcomeStats(g);
      return {
        ...g,
        stats,
      };
    });
  }, [summary]);

  const chartData = useMemo(() => {
    const languages = ['en', 'hi', 'hinglish'];
    return languages.map((lang) => {
      const entry = { language: lang.toUpperCase() };
      for (const model of ['gemini', 'llama']) {
        const match = groupRows.find(
          (r) => r.language === lang && r.model_name === model,
        );
        if (match && match.stats.failureCI.rate !== null) {
          const pct = match.stats.failureCI.rate * 100;
          const low = match.stats.failureCI.lower * 100;
          const high = match.stats.failureCI.upper * 100;
          entry[model] = Number(pct.toFixed(1));
          entry[`${model}Err`] = [
            Number((pct - low).toFixed(1)),
            Number((high - pct).toFixed(1)),
          ];
        } else {
          entry[model] = 0;
          entry[`${model}Err`] = [0, 0];
        }
      }
      return entry;
    });
  }, [groupRows]);

  const flipRows = useMemo(() => {
    if (!summary?.language_consistency) return [];
    return summary.language_consistency.map((item) => ({
      ...item,
      flipCI: computeFlipRate(item.flipped_items, item.paired_items),
    }));
  }, [summary]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">
            Language Consistency &amp; Statistics
          </h1>
          <p className="mt-0.5 text-sm text-slate-500">
            Failure rates with Wilson 95% confidence intervals across English,
            Hindi, and Hinglish. UNVERIFIABLE and PROVIDER_ERROR are excluded from
            failure-rate denominators.
          </p>
        </div>
        {summary?.is_mock && (
          <span className="rounded border border-amber-200 bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-800">
            MOCK ANALYTICS DATA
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
          Loading language consistency statistics...
        </div>
      )}

      {!loading && summary && (
        <>
          {/* Cross-language flip rate summary */}
          <div className="grid gap-4 sm:grid-cols-2">
            {flipRows.map((row) => (
              <div
                key={row.model_name}
                className="rounded-lg border border-slate-200 bg-white p-4"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
                    {row.model_name} — Cross-Language Flip Rate
                  </span>
                </div>
                <div className="mt-1 text-2xl font-semibold tabular-nums text-slate-900">
                  {formatPercent(row.flipCI.rate)}
                </div>
                <div className="mt-1 text-xs tabular-nums text-slate-500">
                  {formatRateWithCI(row.flipCI)} &middot; PASS in one language,
                  FAIL in another
                </div>
              </div>
            ))}
          </div>

          {/* Recharts Bar Chart with 95% Wilson CI Error Bars */}
          <div className="rounded-lg border border-slate-200 bg-white p-5">
            <h2 className="mb-4 text-sm font-semibold text-slate-900">
              Failure Rate (%) by Language with Wilson 95% Confidence Intervals
            </h2>
            <div className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={chartData}
                  margin={{ top: 10, right: 20, left: 0, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="language" tick={{ fontSize: 12 }} />
                  <YAxis
                    unit="%"
                    domain={[0, 100]}
                    tick={{ fontSize: 12 }}
                  />
                  <Tooltip formatter={(val) => `${val}%`} />
                  <Legend />
                  <Bar
                    dataKey="gemini"
                    name="Google Gemini"
                    fill={MODEL_COLORS.gemini}
                    radius={[4, 4, 0, 0]}
                  >
                    <ErrorBar
                      dataKey="geminiErr"
                      width={4}
                      strokeWidth={1.5}
                      stroke="#475569"
                    />
                  </Bar>
                  <Bar
                    dataKey="llama"
                    name="Llama (Groq)"
                    fill={MODEL_COLORS.llama}
                    radius={[4, 4, 0, 0]}
                  >
                    <ErrorBar
                      dataKey="llamaErr"
                      width={4}
                      strokeWidth={1.5}
                      stroke="#312e81"
                    />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Detailed breakdown table with exact denominators */}
          <div className="overflow-hidden rounded-lg border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-5 py-3">
              <h2 className="text-sm font-semibold text-slate-900">
                Failure Rate Breakdown (Exact Denominators)
              </h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50/70 text-xs font-medium text-slate-500">
                  <tr>
                    <th className="px-4 py-2.5">Model</th>
                    <th className="px-4 py-2.5">Language</th>
                    <th className="px-4 py-2.5">Failure Rate (95% CI)</th>
                    <th className="px-4 py-2.5">PASS</th>
                    <th className="px-4 py-2.5">FAIL</th>
                    <th className="px-4 py-2.5">PARTIAL</th>
                    <th className="px-4 py-2.5">UNVERIFIABLE</th>
                    <th className="px-4 py-2.5">PROVIDER_ERROR</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {groupRows.map((row) => (
                    <tr
                      key={`${row.model_name}-${row.language}-${row.variant_type}`}
                      className="hover:bg-slate-50/70"
                    >
                      <td className="px-4 py-3 font-medium text-slate-900">
                        {row.model_name}
                      </td>
                      <td className="px-4 py-3 font-mono text-xs uppercase text-slate-700">
                        {row.language}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-slate-900">
                        {formatRateWithCI(row.stats.failureCI)}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-emerald-700">
                        {row.stats.pass}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-rose-700">
                        {row.stats.fail}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-amber-700">
                        {row.stats.partial}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-slate-500">
                        {row.stats.unverifiable}
                      </td>
                      <td className="px-4 py-3 tabular-nums text-purple-700">
                        {row.stats.providerError}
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
