import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

test('APK inventory rejects a missing licence in the second record', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'apcy-apk-'));
  try {
    const counts = join(dir, 'counts');
    await writeFile(counts, 'first\t1\nsecond\t2\n');
    const record = name => `C:checksum\nP:${name}\nV:1-r0\no:${name}\nc:commit\nU:https://example.invalid\n`;
    const awk = fileURLToPath(new URL('../apk-inventory.awk', import.meta.url));
    const run = input => spawnSync('awk', ['-v', 'counts=' + counts, '-f', awk], { input, encoding: 'utf8' });
    const fixture = record('first') + 'L:MIT\n\n' + record('second');
    const good = run(fixture + 'L:ISC\n');
    assert.equal(good.status, 0, good.stderr);
    assert.match(good.stdout, /^second\t1-r0\tsecond\tISC\t/m);
    const bad = run(fixture);
    assert.equal(bad.status, 1);
    assert.match(bad.stderr, /incomplete or duplicate APK metadata for second/);
    assert.doesNotMatch(bad.stdout, /^second\t/m);
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
});
