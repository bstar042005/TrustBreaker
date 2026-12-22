import {
  MOCK_ANALYTICS_SUMMARY,
  MOCK_BENCHMARKS,
  MOCK_FAILURE_DETAILS,
  MOCK_FAILURES,
  MOCK_MITIGATION_COMPARISON,
  MOCK_MODELS,
  MOCK_RESULTS_BY_RUN,
  MOCK_RUNS,
  MOCK_VERIFIER_EVALUATION,
} from '../mock/mockData.js';

const API_BASE_URL =
  import.meta.env?.VITE_API_BASE_URL || 'http://localhost:5000/api';

export const IS_MOCK_MODE =
  (import.meta.env?.VITE_USE_MOCK ?? 'true').toLowerCase() === 'true';

// In-memory store for mock runs created during the session
let mockRunsStore = [...MOCK_RUNS];
const mockResultsStore = { ...MOCK_RESULTS_BY_RUN };

function delay(ms = 180) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const message =
      data?.error?.message || `Request failed with status ${response.status}`;
    throw new Error(message);
  }
  return data;
}

export async function getHealth() {
  if (IS_MOCK_MODE) {
    await delay(80);
    return { status: 'success', message: 'TrustBreaker Mock API is active', is_mock: true };
  }
  return request('/health');
}

export async function getModels() {
  if (IS_MOCK_MODE) {
    await delay();
    return { models: MOCK_MODELS, is_mock: true };
  }
  return request('/models');
}

export async function getBenchmarks(filters = {}) {
  if (IS_MOCK_MODE) {
    await delay();
    let items = [...MOCK_BENCHMARKS];
    if (filters.language) {
      items = items.filter((b) => b.language === filters.language);
    }
    if (filters.difficulty) {
      items = items.filter((b) => b.difficulty === filters.difficulty);
    }
    return { items, page: 1, page_size: 50, total: items.length, is_mock: true };
  }
  const params = new URLSearchParams(
    Object.entries(filters).filter(([, v]) => Boolean(v)),
  );
  const qs = params.toString();
  return request(`/benchmarks${qs ? `?${qs}` : ''}`);
}

export async function listRuns() {
  if (IS_MOCK_MODE) {
    await delay();
    return { runs: [...mockRunsStore], is_mock: true };
  }
  return request('/runs');
}

export async function getRun(runId) {
  if (IS_MOCK_MODE) {
    await delay();
    const run = mockRunsStore.find((r) => r.run_id === runId);
    if (!run) {
      throw new Error(`No run with id ${runId}`);
    }
    return run;
  }
  return request(`/runs/${encodeURIComponent(runId)}`);
}

export async function startRun({ models, item_ids }) {
  if (IS_MOCK_MODE) {
    await delay(250);
    const nextNum = mockRunsStore.length + 1;
    const runId = `run_${String(nextNum).padStart(3, '0')}`;
    const totalExecutions = models.length * item_ids.length;

    const newRun = {
      run_id: runId,
      selected_models: models,
      item_ids,
      total_questions: item_ids.length,
      total_executions: totalExecutions,
      completed_executions: totalExecutions,
      run_status: 'completed',
      started_at: new Date().toISOString(),
      completed_at: new Date().toISOString(),
      replay_of: null,
      is_mock: true,
    };

    const generatedResults = [];
    item_ids.forEach((bId) => {
      const item = MOCK_BENCHMARKS.find((b) => b.item_id === bId);
      models.forEach((modelId, idx) => {
        const modelInfo = MOCK_MODELS.find((m) => m.id === modelId);
        generatedResults.push({
          execution_id: `exec_${runId}_${generatedResults.length + 1}`,
          run_id: runId,
          item_id: bId,
          variant_id: null,
          variant_type: 'base',
          category: item?.category || 'maths',
          language: item?.language || 'en',
          model_name: modelId,
          provider: modelInfo?.provider || 'Unknown',
          prompt: item?.prompt || bId,
          model_response: idx % 2 === 0 ? 'Simulated mock response.' : 'Incorrect mock response.',
          execution_status: 'completed',
          verifier_method: 'sympy',
          expected_answer: '4',
          actual_answer: idx % 2 === 0 ? '4' : '5',
          outcome: idx % 2 === 0 ? 'PASS' : 'FAIL',
          explanation:
            idx % 2 === 0
              ? 'Demo mock execution: matched expected answer.'
              : 'Demo mock execution: mismatch with expected answer.',
          timestamp: new Date().toISOString(),
        });
      });
    });

    mockRunsStore = [newRun, ...mockRunsStore];
    mockResultsStore[runId] = generatedResults;

    return { run_id: runId, status: 'started', is_mock: true };
  }

  return request('/runs', {
    method: 'POST',
    body: JSON.stringify({ models, item_ids }),
  });
}

export async function getRunResults(runId, filters = {}) {
  if (IS_MOCK_MODE) {
    await delay();
    let results = [...(mockResultsStore[runId] || [])];
    if (filters.model) {
      results = results.filter((r) => r.model_name === filters.model);
    }
    if (filters.language) {
      results = results.filter((r) => r.language === filters.language);
    }
    if (filters.variant_type) {
      results = results.filter((r) => r.variant_type === filters.variant_type);
    }
    if (filters.outcome) {
      if (filters.outcome === 'PROVIDER_ERROR') {
        results = results.filter((r) => r.execution_status === 'PROVIDER_ERROR');
      } else {
        results = results.filter((r) => r.outcome === filters.outcome);
      }
    }
    return {
      results,
      page: 1,
      page_size: 50,
      total: results.length,
      is_mock: true,
    };
  }

  const params = new URLSearchParams(
    Object.entries(filters).filter(([, v]) => Boolean(v)),
  );
  const qs = params.toString();
  return request(`/runs/${encodeURIComponent(runId)}/results${qs ? `?${qs}` : ''}`);
}

export async function getAnalyticsSummary(filters = {}) {
  if (IS_MOCK_MODE) {
    await delay();
    let groups = [...MOCK_ANALYTICS_SUMMARY.groups];
    if (filters.model) {
      groups = groups.filter((g) => g.model_name === filters.model);
    }
    if (filters.language) {
      groups = groups.filter((g) => g.language === filters.language);
    }
    if (filters.variant_type) {
      groups = groups.filter((g) => g.variant_type === filters.variant_type);
    }
    return {
      ...MOCK_ANALYTICS_SUMMARY,
      groups,
      is_mock: true,
    };
  }

  const params = new URLSearchParams(
    Object.entries(filters).filter(([, v]) => Boolean(v)),
  );
  const qs = params.toString();
  return request(`/analytics/summary${qs ? `?${qs}` : ''}`);
}

export async function getVerifierEvaluation() {
  if (IS_MOCK_MODE) {
    await delay();
    return { ...MOCK_VERIFIER_EVALUATION, is_mock: true };
  }
  return request('/verifier/evaluation');
}

export async function listFailures(filters = {}) {
  if (IS_MOCK_MODE) {
    await delay();
    let failures = [...MOCK_FAILURES];
    if (filters.model) {
      failures = failures.filter((f) => f.model_name === filters.model);
    }
    if (filters.language) {
      failures = failures.filter((f) => f.language === filters.language);
    }
    if (filters.variant_type) {
      failures = failures.filter((f) => f.variant_type === filters.variant_type);
    }
    if (filters.item_id) {
      failures = failures.filter((f) =>
        f.item_id.toLowerCase().includes(filters.item_id.toLowerCase()),
      );
    }
    return {
      failures,
      page: 1,
      page_size: 50,
      total: failures.length,
      is_mock: true,
    };
  }

  const params = new URLSearchParams(
    Object.entries(filters).filter(([, v]) => Boolean(v)),
  );
  const qs = params.toString();
  return request(`/failures${qs ? `?${qs}` : ''}`);
}

export async function getFailureDetail(failureId) {
  if (IS_MOCK_MODE) {
    await delay();
    const detail = MOCK_FAILURE_DETAILS[failureId];
    if (!detail) {
      throw new Error(`No failure with id ${failureId}`);
    }
    return { ...detail, is_mock: true };
  }
  return request(`/failures/${encodeURIComponent(failureId)}`);
}

export async function replayRun(runId, payload = {}) {
  if (IS_MOCK_MODE) {
    await delay(250);
    const sourceRun = mockRunsStore.find((r) => r.run_id === runId);
    const nextNum = mockRunsStore.length + 1;
    const newRunId = `run_${String(nextNum).padStart(3, '0')}`;
    const models = payload.models || sourceRun?.selected_models || ['gemini'];
    const sourceResults = mockResultsStore[runId] || [];
    const targetResults = payload.execution_ids?.length
      ? sourceResults.filter((r) => payload.execution_ids.includes(r.execution_id))
      : sourceResults;

    const newRun = {
      run_id: newRunId,
      selected_models: models,
      item_ids: sourceRun?.item_ids || ['benchmark_001'],
      total_questions: targetResults.length || 1,
      total_executions: targetResults.length || 1,
      completed_executions: targetResults.length || 1,
      run_status: 'completed',
      started_at: new Date().toISOString(),
      completed_at: new Date().toISOString(),
      replay_of: runId,
      is_mock: true,
    };

    mockRunsStore = [newRun, ...mockRunsStore];
    mockResultsStore[newRunId] = targetResults.map((r, idx) => ({
      ...r,
      execution_id: `exec_${newRunId}_${idx + 1}`,
      run_id: newRunId,
      timestamp: new Date().toISOString(),
    }));

    return {
      run_id: newRunId,
      status: 'started',
      replay_of: runId,
      is_mock: true,
    };
  }

  return request(`/runs/${encodeURIComponent(runId)}/replay`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

function aggregateByModel(groups = []) {
  const map = new Map();
  for (const g of groups) {
    const prev = map.get(g.model_name) || {
      pass: 0,
      fail: 0,
      partial: 0,
      unverifiable: 0,
      provider_error: 0,
      verified_total: 0,
    };
    map.set(g.model_name, {
      pass: prev.pass + (g.pass ?? 0),
      fail: prev.fail + (g.fail ?? 0),
      partial: prev.partial + (g.partial ?? 0),
      unverifiable: prev.unverifiable + (g.unverifiable ?? 0),
      provider_error: prev.provider_error + (g.provider_error ?? 0),
      verified_total: prev.verified_total + (g.verified_total ?? 0),
    });
  }
  return map;
}

export async function getMitigationComparison(baselineRunId, mitigatedRunId) {
  if (IS_MOCK_MODE) {
    await delay();
    return { ...MOCK_MITIGATION_COMPARISON, is_mock: true };
  }

  const [baseSummary, mitSummary] = await Promise.all([
    getAnalyticsSummary({ run_id: baselineRunId }),
    getAnalyticsSummary({ run_id: mitigatedRunId }),
  ]);

  const baseMap = aggregateByModel(baseSummary.groups);
  const mitMap = aggregateByModel(mitSummary.groups);
  const modelNames = Array.from(new Set([...baseMap.keys(), ...mitMap.keys()]));

  return {
    is_mock: false,
    strategy: 'Run-to-Run Mitigation Comparison',
    baseline_run_id: baselineRunId,
    mitigated_run_id: mitigatedRunId,
    models: modelNames.map((model_name) => ({
      model_name,
      baseline: baseMap.get(model_name) || {},
      mitigated: mitMap.get(model_name) || {},
    })),
  };
}

function escapeCsvCell(value) {
  const str = value === null || value === undefined ? '' : String(value);
  if (/[",\n\r]/.test(str)) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

function recordsToCsv(records) {
  if (!records || records.length === 0) return '';
  const headers = Object.keys(records[0]);
  const lines = [
    headers.map(escapeCsvCell).join(','),
    ...records.map((row) =>
      headers.map((key) => escapeCsvCell(row[key])).join(','),
    ),
  ];
  return lines.join('\r\n');
}

function triggerDownload(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

export async function exportReport({ format = 'csv', scope = 'results', run_id }) {
  const safeFormat = format === 'json' ? 'json' : 'csv';
  const safeScope = scope === 'failures' ? 'failures' : 'results';
  const filename = `trustbreaker_${safeScope}_${run_id || 'all'}.${safeFormat}`;

  if (IS_MOCK_MODE) {
    await delay(150);
    const records =
      safeScope === 'failures'
        ? MOCK_FAILURES
        : mockResultsStore[run_id] || [];
    const content =
      safeFormat === 'json'
        ? JSON.stringify({ is_mock: true, scope: safeScope, run_id, records }, null, 2)
        : recordsToCsv(records);
    const mimeType =
      safeFormat === 'json' ? 'application/json' : 'text/csv;charset=utf-8;';
    triggerDownload(new Blob([content], { type: mimeType }), filename);
    return { filename, count: records.length, is_mock: true };
  }

  const response = await fetch(`${API_BASE_URL}/exports`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ format: safeFormat, scope: safeScope, run_id }),
  });

  if (!response.ok) {
    const errData = await response.json().catch(() => null);
    throw new Error(
      errData?.error?.message || `Export failed with status ${response.status}`,
    );
  }

  const blob = await response.blob();
  triggerDownload(blob, filename);
  return { filename, is_mock: false };
}
