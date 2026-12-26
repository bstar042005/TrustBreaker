import { Download } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { StatusBadge } from '../components/StatusBadge';
import { exportReport, getRun, getRunResults, listRuns } from '../services/api';
import { formatRateWithCI, wilsonInterval } from '../utils/stats';

export function ResultsPage() {
  const { runId: paramRunId } = useParams();
  const [runs, setRuns] = useState([]);
  const [selectedRunId, setSelectedRunId] = useState(paramRunId || '');
  const [runInfo, setRunInfo] = useState(null);
  const [results, setResults] = useState([]);
  const [filters, setFilters] = useState({
    model: '',
    language: '',
    outcome: '',
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    listRuns()
      .then((res) => {
        const available = res.runs || [];
        setRuns(available);
        if (!paramRunId && available.length > 0) {
          setSelectedRunId((prev) => prev || available[0].run_id);
        }
      })
      .catch((err) => setError(err.message));
  }, [paramRunId]);

  useEffect(() => {
    if (paramRunId) {
      setSelectedRunId(paramRunId);
    }
  }, [paramRunId]);

  useEffect(() => {
    if (!selectedRunId) return;
    setLoading(true);
    setError(null);
    Promise.all([
      getRun(selectedRunId),
      getRunResults(selectedRunId, filters),
    ])
      .then(([runData, resultsData]) => {
        setRunInfo(runData);
        setResults(resultsData.results || []);
      })
      .catch((err) => setError(err.message || 'Failed to load results.'))
      .finally(() => setLoading(false));
  }, [selectedRunId, filters]);

  // Poll every 3s while run_status is started or running (docs/api-examples.md)
  useEffect(() => {
    if (
      !selectedRunId ||
      (runInfo?.run_status !== 'started' && runInfo?.run_status !== 'running')
    ) {
      return undefined;
    }

    const timer = setInterval(() => {
      Promise.all([
        getRun(selectedRunId),
        getRunResults(selectedRunId, filters),
      ])
        .then(([runData, resultsData]) => {
          setRunInfo(runData);
          setResults(resultsData.results || []);
        })
        .catch(() => {});
    }, 3000);

    return () => clearInterval(timer);
  }, [selectedRunId, runInfo?.run_status, filters]);

  const handleExport = async (format) => {
    if (!selectedRunId) return;
    setExporting(true);
    setError(null);
    try {
      await exportReport({ format, scope: 'results', run_id: selectedRunId });
    } catch (err) {
      setError(err.message || 'Export failed.');
    } finally {
      setExporting(false);
    }
  };

  const counts = useMemo(() => {
    const summary = {
      pass: 0,
      fail: 0,
      partial: 0,
      unverifiable: 0,
      providerError: 0,
    };
    for (const r of results) {
      if (r.execution_status === 'PROVIDER_ERROR') {
        summary.providerError += 1;
      } else if (r.outcome === 'PASS') {
        summary.pass += 1;
      } else if (r.outcome === 'FAIL') {
        summary.fail += 1;
      } else if (r.outcome === 'PARTIAL') {
        summary.partial += 1;
      } else if (r.outcome === 'UNVERIFIABLE') {
        summary.unverifiable += 1;
      }
    }
    return summary;
  }, [results]);

  const failureRateCI = useMemo(() => {
    const verifiedTotal = counts.pass + counts.fail + counts.partial;
    return wilsonInterval(counts.fail, verifiedTotal);
  }, [counts]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <Link to="/runs" className="hover:text-indigo-600">
              Runs
            </Link>
            <span>/</span>
            <span className="font-mono text-slate-700">
              {selectedRunId || 'Select Run'}
            </span>
          </div>
          <h1 className="mt-1 text-xl font-semibold tracking-tight text-slate-900">
            Run Results
          </h1>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <label className="text-sm font-medium text-slate-700">
            Run:
            <select
              value={selectedRunId}
              onChange={(e) => setSelectedRunId(e.target.value)}
              className="ml-2 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm font-mono"
            >
              {runs.map((r) => (
                <option key={r.run_id} value={r.run_id}>
                  {r.run_id} ({r.run_status})
                </option>
              ))}
            </select>
          </label>
          {runInfo && <StatusBadge label={runInfo.run_status} />}
          <button
            type="button"
            onClick={() => handleExport('csv')}
            disabled={exporting || !selectedRunId}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            <Download className="h-3.5 w-3.5" />
            Export CSV
          </button>
          <button
            type="button"
            onClick={() => handleExport('json')}
            disabled={exporting || !selectedRunId}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            <Download className="h-3.5 w-3.5" />
            Export JSON
          </button>
        </div>
      </div>

      {/* Denominator rule: UNVERIFIED and PROVIDER_ERROR are kept separate */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-4">
          <div className="text-xs font-semibold uppercase text-emerald-700">
            PASS
          </div>
          <div className="mt-1 text-2xl font-bold text-emerald-900">
            {counts.pass}
          </div>
        </div>
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-4">
          <div className="text-xs font-semibold uppercase text-rose-700">
            FAIL
          </div>
          <div className="mt-1 text-2xl font-bold text-rose-900">
            {counts.fail}
          </div>
        </div>
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-4">
          <div className="text-xs font-semibold uppercase text-amber-700">
            PARTIAL
          </div>
          <div className="mt-1 text-2xl font-bold text-amber-900">
            {counts.partial}
          </div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <div className="text-xs font-semibold uppercase text-slate-500">
            UNVERIFIABLE (Separate)
          </div>
          <div className="mt-1 text-2xl font-bold text-slate-800">
            {counts.unverifiable}
          </div>
        </div>
        <div className="rounded-xl border border-purple-200 bg-purple-50 p-4">
          <div className="text-xs font-semibold uppercase text-purple-700">
            PROVIDER_ERROR (Separate)
          </div>
          <div className="mt-1 text-2xl font-bold text-purple-900">
            {counts.providerError}
          </div>
        </div>
      </div>

      <div className="rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-xs text-slate-600">
        <span className="font-semibold text-slate-800">
          Verified Failure Rate (Wilson 95% CI):
        </span>{' '}
        <span className="tabular-nums">{formatRateWithCI(failureRateCI)}</span>
        <span className="ml-2 text-slate-400">
          (Denominator = PASS + FAIL + PARTIAL; UNVERIFIABLE and PROVIDER_ERROR
          excluded)
        </span>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 bg-white p-4">
        <select
          aria-label="Filter by model"
          value={filters.model}
          onChange={(e) => setFilters((f) => ({ ...f, model: e.target.value }))}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
        >
          <option value="">All Models</option>
          <option value="gemini">gemini</option>
          <option value="llama">llama</option>
        </select>

        <select
          aria-label="Filter by language"
          value={filters.language}
          onChange={(e) =>
            setFilters((f) => ({ ...f, language: e.target.value }))
          }
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
        >
          <option value="">All Languages</option>
          <option value="en">en</option>
          <option value="hi">hi</option>
          <option value="hinglish">hinglish</option>
        </select>

        <select
          aria-label="Filter by outcome"
          value={filters.outcome}
          onChange={(e) =>
            setFilters((f) => ({ ...f, outcome: e.target.value }))
          }
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
        >
          <option value="">All Outcomes</option>
          <option value="PASS">PASS</option>
          <option value="FAIL">FAIL</option>
          <option value="PARTIAL">PARTIAL</option>
          <option value="UNVERIFIABLE">UNVERIFIABLE</option>
          <option value="PROVIDER_ERROR">PROVIDER_ERROR</option>
        </select>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      <div className="overflow-hidden rounded-lg border border-slate-200 bg-white">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50/70 text-xs font-medium text-slate-500">
              <tr>
                <th className="px-4 py-3">Benchmark</th>
                <th className="px-4 py-3">Model</th>
                <th className="px-4 py-3">Lang / Variant</th>
                <th className="px-4 py-3">Expected vs Actual</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Explanation</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {results.map((item) => {
                const badgeLabel =
                  item.execution_status === 'PROVIDER_ERROR'
                    ? 'PROVIDER_ERROR'
                    : item.outcome;
                return (
                  <tr key={item.execution_id} className="hover:bg-slate-50">
                    <td className="px-4 py-3.5 align-top">
                      <div className="font-mono text-xs font-semibold text-indigo-700">
                        {item.item_id}
                      </div>
                      <div className="mt-1 max-w-xs text-xs text-slate-600">
                        {item.prompt}
                      </div>
                    </td>
                    <td className="px-4 py-3.5 align-top font-medium text-slate-900">
                      {item.model_name}
                      <div className="text-xs font-normal text-slate-500">
                        {item.provider}
                      </div>
                    </td>
                    <td className="px-4 py-3.5 align-top text-xs text-slate-700">
                      <span className="rounded bg-slate-100 px-1.5 py-0.5 font-semibold uppercase">
                        {item.language}
                      </span>
                      <div className="mt-1 text-slate-500">
                        {item.variant_type}
                      </div>
                    </td>
                    <td className="px-4 py-3.5 align-top font-mono text-xs">
                      <div>
                        <span className="text-slate-500">Exp:</span>{' '}
                        <span className="font-semibold text-slate-900">
                          {item.expected_answer}
                        </span>
                      </div>
                      <div className="mt-0.5">
                        <span className="text-slate-500">Act:</span>{' '}
                        <span className="font-semibold text-slate-900">
                          {item.actual_answer ?? 'null'}
                        </span>
                      </div>
                    </td>
                    <td className="px-4 py-3.5 align-top">
                      <StatusBadge label={badgeLabel} />
                    </td>
                    <td className="max-w-xs px-4 py-3.5 align-top text-xs text-slate-600">
                      {item.explanation}
                    </td>
                  </tr>
                );
              })}
              {!loading && results.length === 0 && (
                <tr>
                  <td
                    colSpan={6}
                    className="px-4 py-8 text-center text-slate-500"
                  >
                    No results match the current filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
