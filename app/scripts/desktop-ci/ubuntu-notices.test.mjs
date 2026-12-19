import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import test from 'node:test';
import { supplementalNotices } from './ubuntu-notices.mjs';

test('supplemental notices preserve candidate bytes and group only exact copies', () => {
  const candidates = {
    shared: Buffer.from('already shipped\n'),
    first: Buffer.from('line  \r\nend\n\n'),
    second: Buffer.from('line  \r\nend\n\n'),
    third: Buffer.from('line\r\nend\n'),
    last: Buffer.from([255, 32]),
  };
  const files = {
    'usr/share/doc/other/copyright': createHash('sha256').update(candidates.shared).digest('hex'),
    'usr/share/common-licenses/test': createHash('sha256').update(candidates.third).digest('hex'),
  };
  const ubuntu = [{ packages: Object.keys(candidates), files }];
  assert.deepEqual(supplementalNotices(ubuntu, pkg => candidates[pkg]), Buffer.concat([
    Buffer.from('\nfirst, second\n\n'), candidates.first,
    Buffer.from('\nthird\n\n'), candidates.third,
    Buffer.from('\nlast\n\n'), candidates.last, Buffer.from('\n'),
  ]));
  assert.throws(() => supplementalNotices(ubuntu, () => Buffer.alloc(0)), /empty copyright/);
});
