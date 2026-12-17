import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';
import { binaryType, run } from './native-binary.mjs';
import { checkName } from './check-no-python-files.mjs';

export function archiveType(bytes) {
  const magic = bytes.subarray(0, 4).toString('hex');
  if (binaryType(bytes) === 'ELF' && bytes.toString('latin1', 8, 11) === 'AI\x02') return 'appimage';
  if (bytes.toString('latin1', 0, 21) === '!<arch>\ndebian-binary') return 'deb';
  if (bytes.length >= 512 && bytes.subarray(-512, -508).toString() === 'koly') return 'dmg';
  if (binaryType(bytes) === 'PE' && bytes.includes(Buffer.from('\xef\xbe\xad\xdeNullsoftInst', 'latin1'))) return 'nsis';
  if (magic === '504b0304' || magic === '504b0506') return 'zip';
  if (magic.startsWith('1f8b')) return 'gzip';
  if (bytes.toString('latin1', 257, 262) === 'ustar') return 'tar';
  return null;
}

export function bundleType(file, bytes) {
  const ext = path.extname(file).toLowerCase().slice(1);
  const kind = ext === 'exe' ? 'nsis' : ext;
  if (!['deb', 'appimage', 'zip', 'dmg', 'nsis'].includes(kind) || archiveType(bytes) !== kind) {
    throw new Error('unsupported or invalid bundle: ' + file);
  }
  return kind;
}

// Type 2 AppImages carry a SquashFS v4 superblock after the ELF launcher.
// Never use an unvalidated occurrence of "hsqs" in the launcher's own strings.
function squashOffset(bytes) {
  for (let i = bytes.indexOf('hsqs'); i !== -1; i = bytes.indexOf('hsqs', i + 1)) {
    if (i + 96 <= bytes.length && bytes.readUInt16LE(i + 28) === 4 &&
        bytes.readUInt16LE(i + 30) === 0 && bytes.readBigUInt64LE(i + 40) <= BigInt(bytes.length - i)) {
      return String(i);
    }
  }
  throw new Error('AppImage missing SquashFS');
}

function inspectMembers(file) {
  const tar = process.platform === 'linux' ? 'bsdtar' : 'tar';
  const members = run(tar, ['-tf', file]).stdout.trimEnd().split(/\r?\n/);
  const seen = new Set();
  for (const member of members) {
    if (!member || path.win32.isAbsolute(member) || /[\\:]|(?:^|\/)\.\.(?:\/|$)/.test(member)) {
      throw new Error('unsafe archive member: ' + member);
    }
    checkName(member);
    const key = path.posix.normalize(member).toLowerCase();
    if (seen.has(key)) throw new Error('duplicate archive member: ' + member);
    seen.add(key);
  }
  return tar;
}

export async function withPayload(file, bytes, kind, visit) {
  const temp = await mkdtemp(path.join(tmpdir(), 'bundle-scan-'));
  const root = path.join(temp, 'files');
  const control = path.join(temp, 'control');
  let mounted = false;
  try {
    await mkdir(root);
    switch (kind) {
      case 'deb':
        run('dpkg-deb', ['-e', file, control]);
        run('dpkg-deb', ['-x', file, root]);
        break;
      case 'appimage':
        run('unsquashfs', ['-strict-errors', '-no-progress', '-f', '-offset', squashOffset(bytes), '-d', root, file]);
        break;
      case 'nsis':
        run('7z', ['x', '-y', '-o' + root, file]);
        break;
      case 'dmg':
        run('hdiutil', ['attach', '-readonly', '-nobrowse', '-mountpoint', root, file]);
        mounted = true;
        break;
      case 'gzip': {
        const name = path.basename(file).replace(/\.gz$/i, '') || 'payload';
        if (name === '..' || name === '.') throw new Error('unsafe gzip path');
        const data = gunzipSync(bytes, { maxOutputLength: 512 * 1024 * 1024 });
        await writeFile(path.join(root, name), data);
        break;
      }
      case 'tar':
      case 'zip': {
        const tar = inspectMembers(file);
        if (kind === 'zip' && process.platform === 'darwin') run('ditto', ['-x', '-k', file, root]);
        else run(tar, ['-xf', file, '-C', root]);
        break;
      }
      default:
        throw new Error('unsupported archive: ' + file);
    }
    return await visit(root, kind === 'deb' ? control : undefined);
  } finally {
    if (mounted) run('hdiutil', ['detach', root]);
    await rm(temp, { recursive: true, force: true });
  }
}
