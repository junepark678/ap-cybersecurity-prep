// Reopen the exact bytes hashed by the inventory. The scanner and Windows
// review each do their own inspection. Neither supplies inventory claims.
import childProcess from 'node:child_process';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';

function sevenZip(cwd, ...args) {
  const result = childProcess.spawnSync('7z', [...args, '-tnsis', '-sccUTF-8', '--', 'input.exe'], {
    cwd, encoding: 'utf8', timeout: 180_000, maxBuffer: 16 * 1024 * 1024,
  });
  if (result.error) throw result.error;
  if (result.status !== 0 || result.stderr.trim()) {
    throw new Error('7z NSIS inspection failed: ' + (result.stderr || result.stdout || result.signal));
  }
  return result.stdout.replaceAll('\r\n', '\n');
}

// Check the listing before extraction. Windows aliases and duplicate names
// must not let an archive entry overwrite another one before it is inventoried.
export function nsisMembers(listing, uninstall) {
  const parts = listing.split('\n----------\n');
  const subtype = 'SubType = NSIS-3 Unicode' + (uninstall ? ' (Uninstall)' : '');
  if (parts.length !== 2 || !parts[0].split('\n').includes(subtype) || !parts[1].trim()) {
    throw new Error('expected a non-empty NSIS ' + (uninstall ? 'uninstaller' : 'installer'));
  }
  const members = new Set();
  const seen = new Set();
  for (const block of parts[1].trimEnd().split('\n\n')) {
    const paths = block.split('\n').filter(line => line.startsWith('Path = '));
    if (paths.length !== 1 || !block.startsWith('Path = ')) throw new Error('invalid NSIS member listing');
    const name = paths[0].slice(7).replaceAll('\\', '/');
    if (name.split('/').some(part => !part || /[. ]$|[<>:"|?*\p{Cc}]/u.test(part) ||
        /^(?:con|prn|aux|nul|com\d|lpt\d)(?:\.|$)/i.test(part))) {
      throw new Error('unsafe NSIS member: ' + name);
    }
    const key = name.toLowerCase();
    if (seen.has(key)) throw new Error('duplicate NSIS member: ' + name);
    seen.add(key);
    members.add(name);
  }
  return members;
}

export async function readNsis(bytes, uninstall, inspect) {
  const dir = await mkdtemp(path.join(tmpdir(), 'inventory-nsis-'));
  try {
    await writeFile(path.join(dir, 'input.exe'), bytes, { flag: 'wx' });
    const members = nsisMembers(sevenZip(dir, 'l', '-slt'), uninstall);
    sevenZip(dir, 'x', '-aou', '-ofiles');
    const files = await inspect(path.join(dir, 'files'));
    for (const [name, entry] of files) {
      if (entry.link || !members.delete(name)) throw new Error('unexpected NSIS entry: ' + name);
    }
    if (members.size) throw new Error('missing NSIS entry: ' + members.values().next().value);
    return files;
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
}
