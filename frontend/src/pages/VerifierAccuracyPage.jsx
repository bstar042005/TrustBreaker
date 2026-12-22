import { useEffect, useMemo, useState } from 'react';
import { getVerifierEvaluation } from '../services/api';
import {
  computeConfusionMetrics,
  formatPercent,
  formatRateWithCI,
} from '../utils/stats';

export function VerifierAccuracyPage() {
  const [evaluation, setEvaluation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;
    getVerifierEvaluation()
      .then((data) => {
        if (active) setEvaluation(data);
      })
      .catch((err) => {
        if (active) setError(err.message || 'Failed to load verifier evaluation.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const metrics = useMemo(() => {
    if (!evaluation?.confusion_matrix) return null;
    const { labels, matrix } = evaluation.confusion_matrix;
    return computeConfusionMetrics(labels, matrix);
  }, [evaluation]);

  const labels = evaluation?.confusion_matrix?.labels || [];
  const matrix = evaluation?.confusion_matrix?.matrix || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">
            Verifier Accuracy
          </h1>
          <p className="mt-0.5 text-sm text-slate-500">
            Independent reliability evaluation of the deterministic verifier
            against human-reviewed labels.
          </p>
        </div>
        {evaluation?.is_mock && (
          <span className="rounded border border-amber-200 bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-800">
            MOCK EVALUATION DATA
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
          Loading verifier evaluation...
        </div>
      )}

      {!loading && evaluation && metrics && (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="text-xs font-medium text-slate-500">
                Human-Labelled Dataset
              </div>
              <div className="mt-1 text-2xl font-semibold tabular-nums text-slate-900">
                {evaluation.labelled_items} items
              </div>
              <div className="mt-1 text-xs text-slate-500">
                {evaluation.dataset_split || 'Held-out evaluation set'}
              </div>
            </div>

            <div className="rounded-lg border border-slate-200 bg-white p-4 sm:col-span-2">
              <div className="text-xs font-medium text-slate-500">
                Overall Verifier Agreement (Wilson 95% CI)
              </div>
              <div className="mt-1 text-2xl font-semibold tabular-nums text-slate-900">
                {formatPercent(metrics.accuracyCI.rate)}
              </div>
              <div className="mt-1 text-xs tabular-nums text-slate-500">
                {formatRateWithCI(metrics.accuracyCI)}
              </div>
            </div>
          </div>

          {/* Per-class Precision, Recall, F1 */}
          <div className="overflow-hidden rounded-lg border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-5 py-3">
              <h2 className="text-sm font-semibold text-slate-900">
                Per-Class Precision, Recall &amp; F1-Score
              </h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50/70 text-xs font-medium text-slate-500">
                  <tr>
                    <th className="px-5 py-2.5">Outcome Label</th>
                    <th className="px-5 py-2.5">Support (n)</th>
                    <th className="px-5 py-2.5">Precision (95% CI)</th>
                    <th className="px-5 py-2.5">Recall (95% CI)</th>
                    <th className="px-5 py-2.5">F1-Score</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {metrics.perClass.map((row) => (
                    <tr key={row.label} className="hover:bg-slate-50/70">
                      <td className="px-5 py-3 font-mono text-xs font-semibold text-slate-900">
                        {row.label}
                      </td>
                      <td className="px-5 py-3 tabular-nums text-slate-700">
                        {row.support}
                      </td>
                      <td className="px-5 py-3 tabular-nums text-slate-700">
                        {formatRateWithCI(row.precisionCI)}
                      </td>
                      <td className="px-5 py-3 tabular-nums text-slate-700">
                        {formatRateWithCI(row.recallCI)}
                      </td>
                      <td className="px-5 py-3 font-medium tabular-nums text-slate-900">
                        {formatPercent(row.f1)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Confusion Matrix */}
          <div className="overflow-hidden rounded-lg border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-5 py-3">
              <h2 className="text-sm font-semibold text-slate-900">
                Confusion Matrix (Rows = Human Label, Columns = Verifier Prediction)
              </h2>
            </div>
            <div className="overflow-x-auto p-5">
              <table className="w-full border-collapse text-center text-sm">
                <thead>
                  <tr>
                    <th className="border border-slate-200 bg-slate-50 px-3 py-2 text-left text-xs font-medium text-slate-500">
                      Human \ Verifier
                    </th>
                    {labels.map((col) => (
                      <th
                        key={col}
                        className="border border-slate-200 bg-slate-50 px-3 py-2 font-mono text-xs font-semibold text-slate-700"
                      >
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {labels.map((rowLabel, i) => (
                    <tr key={rowLabel}>
                      <th className="border border-slate-200 bg-slate-50 px-3 py-2 text-left font-mono text-xs font-semibold text-slate-700">
                        {rowLabel}
                      </th>
                      {labels.map((colLabel, j) => {
                        const value = matrix[i]?.[j] ?? 0;
                        const isDiag = i === j;
                        return (
                          <td
                            key={colLabel}
                            className={`border border-slate-200 px-3 py-2.5 tabular-nums ${
                              isDiag
                                ? 'bg-emerald-50 font-semibold text-emerald-900'
                                : value > 0
                                  ? 'bg-rose-50/70 font-medium text-rose-800'
                                  : 'text-slate-400'
                            }`}
                          >
                            {value}
                          </td>
                        );
                      })}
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
