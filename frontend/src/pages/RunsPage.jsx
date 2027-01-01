import { ArrowRight, Play, RefreshCw } from 'lucide-react';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { StatusBadge } from '../components/StatusBadge';
import { useRuns } from '../hooks/useRuns';
import { IS_MOCK_MODE } from '../services/api';

export function RunsPage() {
  const { runs, models, benchmarks, loading, error, refresh, createRun } =
    useRuns();
  const [selectedModels, setSelectedModels] = useState(null);
  const [selectedBenchmarks, setSelectedBenchmarks] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState(null);

  const activeModels = selectedModels ?? models.map((m) => m.id);
  const activeBenchmarks =
    selectedBenchmarks ?? benchmarks.slice(0, 1).map((b) => b.item_id);

  const toggleItem = (value, currentList, setter) => {
    setter(
      currentList.includes(value)
        ? currentList.filter((item) => item !== value)
        : [...currentList, value],
    );
  };

  const handleStartRun = async (e) => {
    e.preventDefault();
    setFormError(null);
    if (activeModels.length === 0 || activeBenchmarks.length === 0) {
      setFormError('Select at least one model and one benchmark question.');
      return;
    }
    setSubmitting(true);
    try {
      await createRun({
        models: activeModels,
        item_ids: activeBenchmarks,
      });
    } catch (err) {
      setFormError(err.message || 'Failed to start run.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#1B274A]">
            Test Runs
          </h1>
          <p className="mt-0.5 text-sm text-slate-500">
            Configure benchmark evaluations and monitor execution progress.
          </p>
        </div>
        <button
          type="button"
          onClick={refresh}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      <form
        onSubmit={handleStartRun}
        className="rounded-lg border border-[#E7D7BA] bg-white p-5 shadow-xs"
      >
        <div className="mb-4 flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="text-sm font-semibold text-slate-900">
            New Evaluation Run
          </h2>
          <span className="text-xs text-slate-500">
            {IS_MOCK_MODE ? 'Simulated locally in mock mode' : 'Live backend execution'}
          </span>
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          <div>
            <p className="mb-2 text-xs font-medium text-slate-500">
              Target Models
            </p>
            <div className="space-y-2">
              {models.map((m) => (
                <label
                  key={m.id}
                  className="flex cursor-pointer items-center justify-between rounded-md border border-slate-200 px-3 py-2 text-sm transition-colors hover:bg-slate-50"
                >
                  <span className="flex items-center gap-2.5">
                    <input
                      type="checkbox"
                      checked={activeModels.includes(m.id)}
                      onChange={() =>
                        toggleItem(m.id, activeModels, setSelectedModels)
                      }
                      className="h-4 w-4 rounded border-slate-300 text-slate-900 focus:ring-slate-900"
                    />
                    <span className="font-medium text-slate-900">{m.name}</span>
                  </span>
                  <span className="text-xs text-slate-500">{m.provider}</span>
                </label>
              ))}
            </div>
          </div>

          <div>
            <p className="mb-2 text-xs font-medium text-slate-500">
              Benchmark Questions ({activeBenchmarks.length} selected)
            </p>
            <div className="max-h-52 space-y-2 overflow-y-auto pr-1">
              {benchmarks.map((b) => (
                <label
                  key={b.item_id}
                  className="flex cursor-pointer items-start gap-2.5 rounded-md border border-slate-200 px-3 py-2 text-sm transition-colors hover:bg-slate-50"
                >
                  <input
                    type="checkbox"
                    checked={activeBenchmarks.includes(b.item_id)}
                    onChange={() =>
                      toggleItem(
                        b.item_id,
                        activeBenchmarks,
                        setSelectedBenchmarks,
                      )
                    }
                    className="mt-0.5 h-4 w-4 rounded border-slate-300 text-slate-900 focus:ring-slate-900"
                  />
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-medium text-slate-800">
                        {b.item_id}
                      </span>
                      <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium uppercase text-slate-600">
                        {b.language}
                      </span>
                    </div>
                    <p className="mt-0.5 truncate text-xs text-slate-500">
                      {b.prompt}
                    </p>
                  </div>
                </label>
              ))}
            </div>
          </div>
        </div>

        {formError && (
          <p className="mt-3 text-sm text-rose-600">{formError}</p>
        )}

        <div className="mt-5 flex justify-end border-t border-slate-100 pt-4">
          <button
            type="submit"
            disabled={submitting}
            className="inline-flex items-center gap-2 rounded-md bg-[#F38C2B] px-4 py-2 text-sm font-semibold text-white shadow-xs transition-colors hover:bg-[#DC7618] disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5" />
            {submitting ? 'Starting...' : 'Run Benchmark'}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-md border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      <div className="overflow-hidden rounded-lg border border-[#E7D7BA] bg-white shadow-xs">
        <div className="border-b border-[#E7D7BA]/70 px-5 py-3">
          <h2 className="text-sm font-semibold text-[#1B274A]">Recent Runs</h2>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50/70 text-xs font-medium text-slate-500">
              <tr>
                <th className="px-5 py-2.5">Run ID</th>
                <th className="px-5 py-2.5">Models</th>
                <th className="px-5 py-2.5">Progress</th>
                <th className="px-5 py-2.5">Status</th>
                <th className="px-5 py-2.5">Replay Of</th>
                <th className="px-5 py-2.5 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {runs.map((run) => (
                <tr key={run.run_id} className="hover:bg-slate-50/70">
                  <td className="px-5 py-3 font-mono text-xs font-medium text-slate-900">
                    {run.run_id}
                    {run.is_mock && (
                      <span className="ml-2 rounded border border-amber-200 bg-amber-50 px-1.5 py-0.5 font-sans text-[10px] font-medium text-amber-800">
                        MOCK
                      </span>
                    )}
                  </td>
                  <td className="px-5 py-3 text-slate-700">
                    {run.selected_models.join(', ')}
                  </td>
                  <td className="px-5 py-3 tabular-nums text-slate-700">
                    {run.completed_executions} / {run.total_executions}
                  </td>
                  <td className="px-5 py-3">
                    <StatusBadge label={run.run_status} />
                  </td>
                  <td className="px-5 py-3 font-mono text-xs text-slate-500">
                    {run.replay_of || '—'}
                  </td>
                  <td className="px-5 py-3 text-right">
                    <Link
                      to={`/runs/${run.run_id}/results`}
                      className="inline-flex items-center gap-1 text-xs font-medium text-slate-700 hover:text-slate-950"
                    >
                      View Results
                      <ArrowRight className="h-3.5 w-3.5" />
                    </Link>
                  </td>
                </tr>
              ))}
              {!loading && runs.length === 0 && (
                <tr>
                  <td
                    colSpan={6}
                    className="px-5 py-8 text-center text-slate-500"
                  >
                    No runs available.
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
