import { Download, Eye, RotateCcw, X } from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { StatusBadge } from '../components/StatusBadge';
import {
  exportReport,
  getFailureDetail,
  listFailures,
  replayRun,
} from '../services/api';

export function FailureExplorerPage() {
  const [failures, setFailures] = useState([]);
  const [filters, setFilters] = useState({
    model: '',
    language: '',
    variant_type: '',
    item_id: '',
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [selectedDetail, setSelectedDetail] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [replaying, setReplaying] = useState(false);
  const [replayNotice, setReplayNotice] = useState(null);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    let active = true;
    listFailures(filters)
      .then((res) => {
        if (active) {
          setFailures(res.failures || []);
          setError(null);
        }
      })
      .catch((err) => {
        if (active) setError(err.message || 'Failed to load failure records.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [filters]);

  const handleInspect = async (failureId) => {
    setDetailLoading(true);
    setReplayNotice(null);
    try {
      const detail = await getFailureDetail(failureId);
      setSelectedDetail(detail);
    } catch (err) {
      setError(err.message || 'Failed to load failure details.');
    } finally {
      setDetailLoading(false);
    }
  };

  const handleReplay = async () => {
    if (!selectedDetail) return;
    setReplaying(true);
    setReplayNotice(null);
    try {
      const res = await replayRun(selectedDetail.run_id, {
        models: [selectedDetail.model_name],
        execution_ids: [selectedDetail.execution_id],
      });
      setReplayNotice({
        run_id: res.run_id,
        replay_of: res.replay_of || selectedDetail.run_id,
      });
      setSelectedDetail((prev) =>
        prev
          ? {
              ...prev,
              replays: [
                ...(prev.replays || []),
                { run_id: res.run_id, outcome: prev.outcome },
              ],
            }
          : prev,
      );
    } catch (err) {
      setError(err.message || 'Replay failed.');
    } finally {
      setReplaying(false);
    }
  };

  const handleExport = async (format) => {
    setExporting(true);
    setError(null);
    try {
      await exportReport({ format, scope: 'failures' });
    } catch (err) {
      setError(err.message || 'Export failed.');
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#1B274A]">
            Failure Explorer
          </h1>
          <p className="mt-0.5 text-sm text-slate-500">
            Inspect reproducible failure evidence and replay executions as new
            linked runs without overwriting original records.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => handleExport('csv')}
            disabled={exporting}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            <Download className="h-3.5 w-3.5" />
            Export CSV
          </button>
          <button
            type="button"
            onClick={() => handleExport('json')}
            disabled={exporting}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            <Download className="h-3.5 w-3.5" />
            Export JSON
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 bg-white p-4">
        <select
          aria-label="Filter by model"
          value={filters.model}
          onChange={(e) => setFilters((f) => ({ ...f, model: e.target.value }))}
          className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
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
          className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
        >
          <option value="">All Languages</option>
          <option value="en">en</option>
          <option value="hi">hi</option>
          <option value="hinglish">hinglish</option>
        </select>

        <select
          aria-label="Filter by variant type"
          value={filters.variant_type}
          onChange={(e) =>
            setFilters((f) => ({ ...f, variant_type: e.target.value }))
          }
          className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
        >
          <option value="">All Variants</option>
          <option value="base">base</option>
          <option value="paraphrase">paraphrase</option>
          <option value="distractor">distractor</option>
          <option value="changed_number">changed_number</option>
        </select>

        <input
          type="text"
          aria-label="Search by item ID"
          placeholder="Filter by item_id..."
          value={filters.item_id}
          onChange={(e) =>
            setFilters((f) => ({ ...f, item_id: e.target.value }))
          }
          className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
        />
      </div>

      {error && (
        <div className="rounded-md border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-5">
        {/* Failures Table */}
        <div
          className={`overflow-hidden rounded-lg border border-slate-200 bg-white ${
            selectedDetail ? 'lg:col-span-3' : 'lg:col-span-5'
          }`}
        >
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50/70 text-xs font-medium text-slate-500">
                <tr>
                  <th className="px-4 py-2.5">Failure / Item</th>
                  <th className="px-4 py-2.5">Model</th>
                  <th className="px-4 py-2.5">Lang / Variant</th>
                  <th className="px-4 py-2.5">Reason</th>
                  <th className="px-4 py-2.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {failures.map((item) => (
                  <tr
                    key={item.failure_id}
                    className={`hover:bg-slate-50/70 ${
                      selectedDetail?.failure_id === item.failure_id
                        ? 'bg-slate-50'
                        : ''
                    }`}
                  >
                    <td className="px-4 py-3 align-top">
                      <div className="font-mono text-xs font-semibold text-slate-900">
                        {item.failure_id}
                      </div>
                      <div className="font-mono text-[11px] text-slate-500">
                        {item.item_id}
                      </div>
                    </td>
                    <td className="px-4 py-3 align-top font-medium text-slate-800">
                      {item.model_name}
                    </td>
                    <td className="px-4 py-3 align-top text-xs">
                      <span className="rounded bg-slate-100 px-1.5 py-0.5 font-mono uppercase text-slate-700">
                        {item.language}
                      </span>
                      <div className="mt-1 text-slate-500">
                        {item.variant_type}
                      </div>
                    </td>
                    <td className="max-w-xs px-4 py-3 align-top text-xs text-slate-600">
                      {item.failure_reason}
                    </td>
                    <td className="px-4 py-3 text-right align-top">
                      <button
                        type="button"
                        onClick={() => handleInspect(item.failure_id)}
                        className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-100"
                      >
                        <Eye className="h-3.5 w-3.5" />
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))}
                {!loading && failures.length === 0 && (
                  <tr>
                    <td
                      colSpan={5}
                      className="px-4 py-8 text-center text-slate-500"
                    >
                      No failure records match the current filters.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Failure Detail & Replay Drawer */}
        {selectedDetail && (
          <div className="rounded-lg border border-slate-200 bg-white p-5 lg:col-span-2">
            <div className="flex items-start justify-between border-b border-slate-100 pb-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-sm font-semibold text-slate-900">
                    {selectedDetail.failure_id}
                  </span>
                  <StatusBadge label={selectedDetail.outcome} />
                </div>
                <p className="mt-0.5 font-mono text-xs text-slate-500">
                  Run {selectedDetail.run_id} &middot;{' '}
                  {selectedDetail.execution_id}
                </p>
              </div>
              <button
                type="button"
                aria-label="Close failure details"
                onClick={() => setSelectedDetail(null)}
                className="rounded-md p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            {detailLoading ? (
              <p className="py-6 text-sm text-slate-500">Loading details...</p>
            ) : (
              <div className="mt-4 space-y-4 text-xs">
                <div>
                  <div className="font-semibold text-slate-500">Prompt</div>
                  <p className="mt-1 rounded-md bg-slate-50 p-2.5 text-slate-800">
                    {selectedDetail.prompt}
                  </p>
                </div>

                <div>
                  <div className="font-semibold text-slate-500">
                    Model Response ({selectedDetail.model_name})
                  </div>
                  <p className="mt-1 rounded-md bg-slate-50 p-2.5 text-slate-800">
                    {selectedDetail.model_response}
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div className="rounded-md border border-slate-200 p-2.5">
                    <div className="text-slate-500">Expected Answer</div>
                    <div className="mt-0.5 font-mono text-sm font-semibold text-slate-900">
                      {selectedDetail.expected_answer}
                    </div>
                  </div>
                  <div className="rounded-md border border-rose-200 bg-rose-50/60 p-2.5">
                    <div className="text-rose-700">Actual Answer</div>
                    <div className="mt-0.5 font-mono text-sm font-semibold text-rose-900">
                      {selectedDetail.actual_answer ?? 'null'}
                    </div>
                  </div>
                </div>

                <div>
                  <div className="font-semibold text-slate-500">
                    Verifier ({selectedDetail.verifier_method})
                  </div>
                  <p className="mt-1 text-slate-700">
                    {selectedDetail.failure_reason}
                  </p>
                </div>

                <div>
                  <div className="font-semibold text-slate-500">
                    Linked Replays ({selectedDetail.replays?.length || 0})
                  </div>
                  {selectedDetail.replays?.length > 0 ? (
                    <ul className="mt-1.5 space-y-1">
                      {selectedDetail.replays.map((rep, idx) => (
                        <li
                          key={`${rep.run_id}-${idx}`}
                          className="flex items-center justify-between rounded border border-slate-200 px-2.5 py-1.5"
                        >
                          <Link
                            to={`/runs/${rep.run_id}/results`}
                            className="font-mono font-medium text-slate-800 hover:underline"
                          >
                            {rep.run_id}
                          </Link>
                          <StatusBadge label={rep.outcome} />
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="mt-1 text-slate-400">No replays yet.</p>
                  )}
                </div>

                {replayNotice && (
                  <div className="rounded-md border border-emerald-200 bg-emerald-50 p-2.5 text-emerald-900">
                    Created new linked replay{' '}
                    <Link
                      to={`/runs/${replayNotice.run_id}/results`}
                      className="font-mono font-semibold underline"
                    >
                      {replayNotice.run_id}
                    </Link>{' '}
                    (replay of {replayNotice.replay_of}).
                  </div>
                )}

                <button
                  type="button"
                  onClick={handleReplay}
                  disabled={replaying}
                  className="inline-flex w-full items-center justify-center gap-2 rounded-md bg-[#F38C2B] px-3.5 py-2 text-xs font-semibold text-white shadow-xs hover:bg-[#DC7618] disabled:opacity-50"
                >
                  <RotateCcw className="h-3.5 w-3.5" />
                  {replaying ? 'Starting Replay...' : 'Replay as New Linked Run'}
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
