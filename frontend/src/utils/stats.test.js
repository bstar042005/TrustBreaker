import assert from 'node:assert/strict';
import test from 'node:test';
import {
  computeConfusionMetrics,
  computeFlipRate,
  computeOutcomeStats,
  formatPercent,
  wilsonInterval,
} from './stats.js';

test('wilsonInterval handles zero denominator safely', () => {
  const res = wilsonInterval(0, 0);
  assert.equal(res.rate, null);
  assert.equal(res.lower, null);
  assert.equal(res.upper, null);
  assert.equal(res.n, 0);
});

test('wilsonInterval computes expected 95% bounds for 8 / 50', () => {
  const res = wilsonInterval(8, 50);
  assert.ok(Math.abs(res.rate - 0.16) < 1e-9);
  assert.ok(res.lower > 0.08 && res.lower < 0.09);
  assert.ok(res.upper > 0.28 && res.upper < 0.295);
});

test('wilsonInterval clamps bounds within [0, 1] at extremes', () => {
  const allZero = wilsonInterval(0, 20);
  assert.equal(allZero.lower, 0);
  assert.ok(allZero.upper > 0 && allZero.upper < 0.2);

  const allOne = wilsonInterval(20, 20);
  assert.equal(allOne.upper, 1);
  assert.ok(allOne.lower > 0.8 && allOne.lower < 1);
});

test('computeOutcomeStats keeps UNVERIFIABLE and PROVIDER_ERROR outside failure rate', () => {
  const stats = computeOutcomeStats({
    pass: 40,
    fail: 8,
    partial: 2,
    unverifiable: 3,
    provider_error: 1,
  });

  assert.equal(stats.verifiedTotal, 50);
  assert.equal(stats.unverifiable, 3);
  assert.equal(stats.providerError, 1);
  assert.ok(Math.abs(stats.failureCI.rate - 8 / 50) < 1e-9);
  assert.ok(Math.abs(stats.passCI.rate - 40 / 50) < 1e-9);
});

test('computeFlipRate calculates proportion and CI', () => {
  const flip = computeFlipRate(4, 30);
  assert.ok(Math.abs(flip.rate - 4 / 30) < 1e-9);
  assert.ok(flip.lower > 0 && flip.lower < flip.rate);
  assert.ok(flip.upper > flip.rate && flip.upper < 1);
});

test('computeConfusionMetrics computes precision, recall, F1, and accuracy CI', () => {
  const labels = ['PASS', 'FAIL', 'PARTIAL', 'UNVERIFIABLE'];
  const matrix = [
    [30, 1, 0, 0],
    [2, 25, 0, 0],
    [0, 1, 3, 0],
    [0, 0, 0, 18],
  ];

  const metrics = computeConfusionMetrics(labels, matrix);
  assert.equal(metrics.total, 80);
  assert.equal(metrics.correct, 76);
  assert.ok(Math.abs(metrics.accuracyCI.rate - 76 / 80) < 1e-9);

  const failRow = metrics.perClass.find((c) => c.label === 'FAIL');
  assert.equal(failRow.tp, 25);
  assert.equal(failRow.support, 27);
  assert.equal(failRow.predicted, 27);
  assert.ok(Math.abs(failRow.precision - 25 / 27) < 1e-9);
  assert.ok(Math.abs(failRow.recall - 25 / 27) < 1e-9);
});

test('formatPercent formats valid and null values', () => {
  assert.equal(formatPercent(0.16), '16.0%');
  assert.equal(formatPercent(null), '—');
});
