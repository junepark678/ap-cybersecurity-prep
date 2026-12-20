import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { clauses, elect, parseExpression } from '../native-inventory-licence.mjs';

const policy = JSON.parse(readFileSync(new URL('./licence-policy.json', import.meta.url), 'utf8'));

export function requireText(doc, id) {
  assert.match(id, /^[A-Za-z0-9][A-Za-z0-9.-]*$/);
  assert.ok(readFileSync(join(doc, 'spdx', id + '.txt'), 'utf8').trim(), 'empty SPDX text: ' + id);
}

export function reviewedPackages(table, lock, doc) {
  const locked = new Map(lock.toString().trimEnd().split('\n').map(line => line.split(' ')));
  const [header, ...rows] = table.toString().trimEnd().split('\n');
  assert.equal(header, 'package\tversion\torigin\tlicense\taports_commit\turl\tfiles\tapk_checksum');
  assert.ok(rows.length > 0, 'empty Alpine package inventory');

  const packages = new Map();
  const reviewed = new Set();
  const failures = [];
  for (const row of rows) {
    const [name, version, origin, declared, commit, url, files, checksum, ...extra] = row.split('\t');
    try {
      assert.ok(name && version && origin && declared && commit && url && checksum && /^[1-9]\d*$/.test(files) && !extra.length);
      assert.ok(!packages.has(name), 'duplicate package');
      assert.equal(locked.get(name + '=' + version), checksum, 'package is absent from the checkout lock');
      const override = policy.packages[name];
      if (override) {
        reviewed.add(name);
        assert.equal(declared, override.declared, 'stale Alpine licence override');
        assert.ok(override.basis.trim(), 'missing review basis');
      }
      const expression = override?.applied ?? declared;
      const terms = clauses(parseExpression(expression)).flat();
      for (const { id, exception } of terms) {
        requireText(doc, id);
        if (exception) requireText(doc, exception);
        assert.ok(id !== 'GPL-3.0-or-later' || exception === 'GCC-exception-3.1' || expression === declared,
          'GPL override requires the GCC runtime exception');
      }
      const ids = override && terms.some(term => term.id === 'GPL-3.0-or-later')
        ? [...policy.allowed, 'GPL-3.0-or-later'] : policy.allowed;
      const { applied } = elect(expression, { tiers: [{ name: 'allowed', ids }], exceptions: policy.exceptions });
      packages.set(name, { name, version, origin, expression, commit, files: Number(files),
        applied, terms, approval: override?.basis ?? 'Alpine APK SPDX allowlist' });
      if (name === 'flite') {
        assert.equal(readFileSync(join(doc, 'licenses/flite/ADVERTISING.txt'), 'utf8').trim(),
          'This product includes software developed by Carnegie Mellon University.');
      }
    } catch (error) {
      failures.push(`${name} ${version}: ${error.message}`);
    }
  }
  for (const name of Object.keys(policy.packages)) {
    if (!reviewed.has(name)) failures.push(`${name}: override names a package that is no longer shipped`);
  }
  assert.deepEqual(failures, [], 'Alpine package notice gate failed');
  return packages;

}
