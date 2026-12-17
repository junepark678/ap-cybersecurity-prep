import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { checks } from '../../desktop-smoke/checks.mjs';

// The harness also has a reporting mode for platforms without OS-level probes.
// The required Linux run can only have the gaps documented in its README.
const gaps = new Set(['nav.drop', 'blob.drop', 'fonts.loaded', 'app.export-import']);
const report = JSON.parse(readFileSync(process.argv[2], 'utf8'));
assert.equal(report.platform, 'linux');
assert.equal(report.options.only, null);
const results = new Map(report.results.map(row => [row.id, row]));
for (const { id } of checks) assert.ok(results.has(id), 'missing check ' + id);
for (const { id, status, detail } of report.results) {
  if (status === 'gap' && gaps.has(id)) continue;
  assert.equal(status, 'pass', id + ' ' + detail);
}
