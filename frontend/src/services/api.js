import {
  MOCK_ANALYTICS_SUMMARY,
  MOCK_BENCHMARKS,
  MOCK_MODELS,
  MOCK_RESULTS_BY_RUN,
  MOCK_RUNS,
  MOCK_VERIFIER_EVALUATION,
} from '../mock/mockData';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

export const IS_MOCK_MODE =
  (import.meta.env.VITE_USE_MOCK ?? 'true').toLowerCase() === 'true';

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
