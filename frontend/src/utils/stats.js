/**
 * Statistical helpers for TrustBreaker AI (TB-10).
 *
 * Denominator rules (docs/api-examples.md):
 * - verified_total = pass + fail + partial
 * - failure_rate = fail / verified_total (PARTIAL is kept outside failure rate)
 * - UNVERIFIABLE and PROVIDER_ERROR are never included in verified_total
 */

const DEFAULT_Z = 1.96; // 95% confidence

/**
 * Compute Wilson score confidence interval for a binomial proportion k / n.
 * @param {number} k - Successes / event count
 * @param {number} n - Total trials (denominator)
 * @param {number} z - Z-score (default 1.96 for 95% CI)
 * @returns {{ k: number, n: number, rate: number | null, lower: number | null, upper: number | null }}
 */
export function wilsonInterval(k, n, z = DEFAULT_Z) {
  if (!Number.isFinite(n) || n <= 0) {
    return { k: 0, n: 0, rate: null, lower: null, upper: null };
  }

  const clampedK = Math.max(0, Math.min(k, n));
  const p = clampedK / n;
  const z2 = z * z;
  const denom = 1 + z2 / n;
  const center = (p + z2 / (2 * n)) / denom;
  const halfWidth =
    (z * Math.sqrt((p * (1 - p)) / n + z2 / (4 * n * n))) / denom;

  return {
    k: clampedK,
    n,
    rate: p,
    lower: Math.max(0, center - halfWidth),
    upper: Math.min(1, center + halfWidth),
  };
}

/**
 * Format a proportion [0, 1] as a percentage string (e.g. "16.0%").
 */
export function formatPercent(value, digits = 1) {
  if (value === null || value === undefined || !Number.isFinite(value)) {
    return '—';
  }
  return `${(value * 100).toFixed(digits)}%`;
}

/**
 * Format a Wilson CI object as "16.0% (8/50, 95% CI: 8.3%–28.5%)".
 */
export function formatRateWithCI(ci, digits = 1) {
  if (!ci || ci.n === 0 || ci.rate === null) {
    return '— (0/0)';
  }
  return `${formatPercent(ci.rate, digits)} (${ci.k}/${ci.n}, 95% CI: ${formatPercent(ci.lower, digits)}–${formatPercent(ci.upper, digits)})`;
}

/**
 * Compute failure and pass rates with Wilson 95% CIs from raw outcome counts.
 */
export function computeOutcomeStats(counts = {}) {
  const pass = counts.pass ?? 0;
  const fail = counts.fail ?? 0;
  const partial = counts.partial ?? 0;
  const unverifiable = counts.unverifiable ?? 0;
  const providerError = counts.provider_error ?? counts.providerError ?? 0;

  const verifiedTotal =
    counts.verified_total !== undefined
      ? counts.verified_total
      : pass + fail + partial;

  return {
    pass,
    fail,
    partial,
    unverifiable,
    providerError,
    verifiedTotal,
    failureCI: wilsonInterval(fail, verifiedTotal),
    passCI: wilsonInterval(pass, verifiedTotal),
  };
}

/**
 * Compute cross-language flip rate with Wilson 95% CI.
 */
export function computeFlipRate(flippedItems, pairedItems) {
  return wilsonInterval(flippedItems, pairedItems);
}

/**
 * Compute per-class precision, recall, F1, and overall accuracy with Wilson 95% CI
 * from a square confusion matrix (rows = human/true labels, cols = verifier predictions).
 */
export function computeConfusionMetrics(labels = [], matrix = []) {
  const size = labels.length;
  let total = 0;
  let correct = 0;

  for (let i = 0; i < size; i += 1) {
    for (let j = 0; j < size; j += 1) {
      const cell = matrix[i]?.[j] ?? 0;
      total += cell;
      if (i === j) correct += cell;
    }
  }

  const perClass = labels.map((label, idx) => {
    const tp = matrix[idx]?.[idx] ?? 0;
    let rowSum = 0; // actual human positives (TP + FN)
    let colSum = 0; // predicted positives (TP + FP)

    for (let j = 0; j < size; j += 1) {
      rowSum += matrix[idx]?.[j] ?? 0;
      colSum += matrix[j]?.[idx] ?? 0;
    }

    const precision = colSum > 0 ? tp / colSum : null;
    const recall = rowSum > 0 ? tp / rowSum : null;
    const f1 =
      precision !== null && recall !== null && precision + recall > 0
        ? (2 * precision * recall) / (precision + recall)
        : null;

    return {
      label,
      support: rowSum,
      predicted: colSum,
      tp,
      precision,
      recall,
      f1,
      precisionCI: wilsonInterval(tp, colSum),
      recallCI: wilsonInterval(tp, rowSum),
    };
  });

  return {
    total,
    correct,
    accuracyCI: wilsonInterval(correct, total),
    perClass,
  };
}
