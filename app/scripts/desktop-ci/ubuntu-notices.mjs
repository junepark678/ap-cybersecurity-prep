// Offline review aid. Input files are original copyright bytes staged by
// binary package name, including resolved copies for shared documentation.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export function supplementalNotices(ubuntu, readCandidate) {
  const standalone = new Set(ubuntu.flatMap(item => Object.entries(item.files)
    .filter(([name]) => /^usr\/share\/doc\/[^/]+\/copyright$/.test(name))
    .map(([, hash]) => hash)));
  const groups = new Map();
  for (const { packages } of ubuntu) {
    for (const pkg of packages) {
      const bytes = readCandidate(pkg);
      if (!bytes.length) throw new Error('empty copyright for ' + pkg);
      const hash = createHash('sha256').update(bytes).digest('hex');
      if (standalone.has(hash)) continue;
      if (!groups.has(hash)) groups.set(hash, { packages: [], bytes });
      groups.get(hash).packages.push(pkg);
    }
  }
  const parts = [];
  for (const { packages, bytes } of groups.values()) {
    parts.push(Buffer.from('\n' + packages.join(', ') + '\n\n'), bytes);
    if (bytes.at(-1) !== 10) parts.push(Buffer.from('\n'));
  }
  return Buffer.concat(parts);
}

if (import.meta.main) {
  if (process.argv.length !== 3) throw new Error('usage: node ubuntu-notices.mjs <staged-copyright-directory>');
  const root = new URL('../native-inventory-linux/', import.meta.url);
  const { ubuntu } = JSON.parse(readFileSync(new URL('appimage-review.json', root)));
  const notice = readFileSync(new URL('appimage-notices.txt', root));
  const marker = Buffer.from('Supplemental Ubuntu copyright files\n===================================\n');
  const offset = notice.indexOf(marker);
  if (offset < 0) throw new Error('missing Ubuntu notice heading');
  const body = supplementalNotices(ubuntu, pkg => readFileSync(join(process.argv[2], pkg)));
  process.stdout.write(Buffer.concat([notice.subarray(0, offset + marker.length), body]));
}
