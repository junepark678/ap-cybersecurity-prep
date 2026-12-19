// Gate the Alpine inventory and the exact AppDir notices before sealing.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { checkName, checkText, decodeText, walk } from '../check-no-python-files.mjs';
import { binaryType, checkRuntime } from '../native-binary.mjs';
import { clauses, elect, parseExpression } from '../native-inventory-licence.mjs';

const [tablePath, doc] = process.argv.slice(2);
const policy = JSON.parse(readFileSync(new URL('./licence-policy.json', import.meta.url), 'utf8'));
const [header, ...rows] = readFileSync(tablePath, 'utf8').trimEnd().split('\n');
assert.equal(header, 'package\tversion\torigin\tlicense\taports_commit\turl\tfiles\tapk_checksum');
assert.ok(rows.length > 0, 'empty Alpine package inventory');

function requireText(id) {
  assert.match(id, /^[A-Za-z0-9][A-Za-z0-9.-]*$/);
  assert.ok(readFileSync(join(doc, 'spdx', id + '.txt'), 'utf8').trim(), 'empty SPDX text: ' + id);
}

const seen = new Set();
const reviewed = new Set();
const failures = [];
for (const row of rows) {
  const [name, version, origin, declared, commit, , files, checksum, ...extra] = row.split('\t');
  try {
    assert.ok(name && version && origin && declared && commit && checksum && /^[1-9]\d*$/.test(files) && !extra.length);
    assert.ok(!seen.has(name), 'duplicate package');
    seen.add(name);
    const override = policy.packages[name];
    if (override) {
      reviewed.add(name);
      assert.equal(declared, override.declared, 'stale Alpine licence override');
      assert.ok(override.basis.trim(), 'missing review basis');
    }
    const expression = override?.applied ?? declared;
    const terms = clauses(parseExpression(expression)).flat();
    for (const { id, exception } of terms) {
      requireText(id);
      if (exception) requireText(exception);
      assert.ok(id !== 'GPL-3.0-or-later' || exception === 'GCC-exception-3.1' || expression === declared,
        'GPL override requires the GCC runtime exception');
    }
    const ids = override && terms.some(term => term.id === 'GPL-3.0-or-later')
      ? [...policy.allowed, 'GPL-3.0-or-later'] : policy.allowed;
    elect(expression, { tiers: [{ name: 'allowed', ids }], exceptions: policy.exceptions });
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
console.log(`${seen.size} Alpine packages accepted (${reviewed.size} reviewed licence overrides)`);

await walk(join(doc, '../../../..'), (name, file, bytes) => {
  checkName(name);
  if (binaryType(bytes)) {
    assert.equal(binaryType(bytes), 'ELF', name);
    checkRuntime(name, bytes);
  } else {
    const plain = decodeText(bytes);
    if (plain !== null) checkText(name, plain);
  }
}, { native: true });
console.log('AppDir passed the no-Python path, launcher and binary checks');
