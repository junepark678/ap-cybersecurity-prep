// Small pieces shared by the checks and the runner: soft assertions, the "gap"
// outcome, and the result list.
//
// A check ends in one of four ways:
//   pass  every assertion held
//   fail  at least one assertion did not hold, or the check threw
//   gap   the thing to check does not exist yet in this build (a feature another
//         issue owns) or on this platform; the reason is recorded and the run is
//         not failed by it, unless the runner was told to treat gaps as failures
//   skip  deselected by `--only`

/** Thrown by a check to say "cannot be asserted here"; the message is the reason. */
export class Gap extends Error {
  constructor(reason) {
    super(reason);
    this.name = 'Gap';
  }
}

/** Collects every failed assertion of a check, so one run reports all of them. */
export class Assertions {
  constructor() {
    this.failures = [];
    this.count = 0;
  }
  ok(condition, message) {
    this.count += 1;
    if (!condition) this.failures.push(message);
    return Boolean(condition);
  }
  equal(actual, expected, message) {
    this.count += 1;
    const same = Object.is(actual, expected);
    if (!same) this.failures.push(`${message}: expected ${show(expected)}, got ${show(actual)}`);
    return same;
  }
  deepEqual(actual, expected, message) {
    this.count += 1;
    const same = JSON.stringify(actual) === JSON.stringify(expected);
    if (!same) this.failures.push(`${message}: expected ${show(expected)}, got ${show(actual)}`);
    return same;
  }
  /** `actual` lies within `tolerance` of `expected`. */
  near(actual, expected, tolerance, message) {
    this.count += 1;
    const same = typeof actual === 'number' && Math.abs(actual - expected) <= tolerance;
    if (!same) this.failures.push(`${message}: expected ${expected} ±${tolerance}, got ${show(actual)}`);
    return same;
  }
  match(text, pattern, message) {
    this.count += 1;
    const same = typeof text === 'string' && pattern.test(text);
    if (!same) this.failures.push(`${message}: ${show(text)} does not match ${pattern}`);
    return same;
  }
  /** Throws one error naming every failure. */
  done() {
    if (this.failures.length > 0) {
      const error = new Error(this.failures.join('; '));
      error.name = 'CheckFailed';
      error.assertions = this.count;
      error.failures = this.failures;
      throw error;
    }
    return this.count;
  }
}

function show(value) {
  const text = typeof value === 'string' ? JSON.stringify(value) : JSON.stringify(value) ?? String(value);
  return text.length > 160 ? `${text.slice(0, 157)}...` : text;
}

/**
 * Run `checks` in order against `ctx`. A thrown error ends that check only; the
 * next check still runs, because a failed vector must not hide the rest.
 *
 * @param {Array<{id: string, title: string, run: (ctx: object, a: Assertions) => Promise<string|void>}>} checks
 * @param {object} ctx
 * @param {{only?: string[], onResult?: (result: object) => void, deadline?: number}} [options]
 */
export async function runChecks(checks, ctx, options = {}) {
  const results = [];
  for (const check of checks) {
    const started = Date.now();
    let result;
    if (options.only && !options.only.some((prefix) => check.id === prefix || check.id.startsWith(`${prefix}.`))) {
      result = { id: check.id, title: check.title, status: 'skip', detail: 'not selected', ms: 0 };
    } else if (options.deadline && Date.now() > options.deadline) {
      result = { id: check.id, title: check.title, status: 'fail', detail: 'run timeout reached before this check', ms: 0 };
    } else {
      const a = new Assertions();
      try {
        const note = await check.run(ctx, a);
        a.done();
        result = { id: check.id, title: check.title, status: 'pass', detail: note ?? `${a.count} assertions`, ms: Date.now() - started };
      } catch (error) {
        if (error instanceof Gap) {
          result = { id: check.id, title: check.title, status: 'gap', detail: error.message, ms: Date.now() - started };
        } else {
          const detail = error.name === 'CheckFailed' ? error.message : `${error.name}: ${error.message}`;
          result = { id: check.id, title: check.title, status: 'fail', detail, ms: Date.now() - started };
        }
      }
    }
    results.push(result);
    options.onResult?.(result);
  }
  return results;
}

/** One line per result, plus the totals. */
export function formatResults(results) {
  const mark = { pass: 'ok  ', fail: 'FAIL', gap: 'gap ', skip: 'skip' };
  const lines = results.map((r) => `${mark[r.status]} ${r.id} - ${r.title}${r.detail ? ` [${r.detail}]` : ''}`);
  const count = (status) => results.filter((r) => r.status === status).length;
  lines.push(`${count('pass')} passed, ${count('fail')} failed, ${count('gap')} gaps, ${count('skip')} skipped`);
  return lines.join('\n');
}

export function summarise(results) {
  const count = (status) => results.filter((r) => r.status === status).length;
  return { pass: count('pass'), fail: count('fail'), gap: count('gap'), skip: count('skip'), total: results.length };
}
