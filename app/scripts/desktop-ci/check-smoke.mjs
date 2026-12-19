import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { checks } from '../../desktop-smoke/checks.mjs';

// A single full Linux run must pass both the shell probes and the Home roundtrip.
const report = JSON.parse(readFileSync(process.argv[2], 'utf8'));
assert.equal(report.platform, 'linux');
assert.equal(report.options.only, null);
const results = new Set();
for (const { id, status, detail } of report.results) {
  assert.ok(!results.has(id), 'duplicate check ' + id);
  results.add(id);
  assert.equal(status, 'pass', id + ' ' + detail);
}
for (const { id } of checks) assert.ok(results.has(id), 'missing check ' + id);
