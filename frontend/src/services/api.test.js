import assert from 'node:assert/strict';
import test from 'node:test';
import {
  getAnalyticsSummary,
  getBenchmarks,
  getFailureDetail,
  getMitigationComparison,
  getModels,
  getRun,
  getRunResults,
  getVerifierEvaluation,
  IS_MOCK_MODE,
  listFailures,
  listRuns,
  replayRun,
  startRun,
} from './api.js';

test('IS_MOCK_MODE defaults to true in local test environment', () => {
  assert.equal(IS_MOCK_MODE, true);
});

test('getModels and getBenchmarks return expected contract shapes', async () => {
  const modelsRes = await getModels();
  assert.ok(Array.isArray(modelsRes.models));
  assert.ok(modelsRes.models.some((m) => m.id === 'gemini'));

  const benchRes = await getBenchmarks({ language: 'en' });
  assert.ok(Array.isArray(benchRes.items));
  assert.ok(benchRes.items.every((item) => item.language === 'en'));
  assert.ok(benchRes.items.every((item) => typeof item.item_id === 'string'));
});

test('startRun and replayRun create new linked runs without mutating original', async () => {
  const before = await listRuns();
  const created = await startRun({
    models: ['gemini'],
    item_ids: ['benchmark_001'],
  });
  assert.ok(created.run_id);

  const afterStart = await listRuns();
  assert.equal(afterStart.runs.length, before.runs.length + 1);

  const replayed = await replayRun(created.run_id, { models: ['gemini'] });
  assert.notEqual(replayed.run_id, created.run_id);
  assert.equal(replayed.replay_of, created.run_id);

  const replayRunRecord = await getRun(replayed.run_id);
  assert.equal(replayRunRecord.replay_of, created.run_id);

  const replayResults = await getRunResults(replayed.run_id);
  assert.ok(Array.isArray(replayResults.results));
  assert.equal(replayResults.results[0].run_id, replayed.run_id);
});

test('listFailures and getFailureDetail return failure evidence', async () => {
  const res = await listFailures({ language: 'hi' });
  assert.ok(Array.isArray(res.failures));
  assert.ok(res.failures.length >= 1);

  const detail = await getFailureDetail(res.failures[0].failure_id);
  assert.equal(detail.outcome, 'FAIL');
  assert.ok(detail.prompt);
  assert.ok(detail.expected_answer);
});

test('analytics, verifier evaluation, and mitigation return valid structures', async () => {
  const summary = await getAnalyticsSummary();
  assert.ok(Array.isArray(summary.groups));
  assert.ok(Array.isArray(summary.language_consistency));

  const evalRes = await getVerifierEvaluation();
  assert.ok(evalRes.confusion_matrix);
  assert.equal(evalRes.confusion_matrix.labels.length, 4);

  const mitRes = await getMitigationComparison('run_001', 'run_002');
  assert.ok(Array.isArray(mitRes.models));
  assert.ok(mitRes.models.length >= 1);
});
