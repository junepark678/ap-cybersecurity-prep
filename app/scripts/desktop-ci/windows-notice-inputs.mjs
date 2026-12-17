// Standalone review aid. Nothing here feeds the notice generator or inventory.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, realpathSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { isAbsolute, join, relative, resolve, sep } from 'node:path';
import { sha256 } from '../native-inventory-policy.mjs';
import { rawUrl } from '../native-inventory-upstream.mjs';
import { components, loader, nsis, template, utils } from './windows-inputs.mjs';

const [repository, commit] = components[utils].source.split('/tree/');
// The plugin release ZIP has a CRLF copy. The existing inventory fingerprint
// belongs to the LF file at the source commit. Require both independently.
const plugin = {
  url: rawUrl({ repository, commit }, 'LICENSE_MIT'),
  zipSize: 1131,
  zipSha256: '29ac80422dbee6104256b5ce1d45950511fc2a17536f230936daf4c6ac05be39',
};

export const packages = [
  { name: nsis, root: 'nsis-3.13/' },
  { name: utils, root: '', plugin },
  { name: template, root: 'tauri-bundler-2.11.1/' },
  { name: loader, root: '' },
].map(item => ({ ...item, ...components[item.name] }));

async function download(url) {
  const signal = AbortSignal.timeout(60_000);
  let response = await fetch(url, { signal, redirect: 'manual' });
  // GitHub issues short-lived asset URLs. Keep only the stable release URL.
  if (response.status === 302 && new URL(url).origin === 'https://github.com') {
    const asset = new URL(response.headers.get('location'));
    if (asset.origin !== 'https://release-assets.githubusercontent.com') throw new Error('unexpected redirect for ' + url);
    response = await fetch(asset, { signal, redirect: 'error' });
  }
  if (response.status !== 200) throw new Error(url + ': HTTP ' + response.status);
  const chunks = [];
  let size = 0;
  for await (const chunk of response.body) {
    size += chunk.length;
    if (size > 16 * 1024 * 1024) throw new Error(url + ': larger than 16 MiB');
    chunks.push(chunk);
  }
  return Buffer.concat(chunks);
}

function check(label, bytes, digest, size) {
  if (!Buffer.isBuffer(bytes)) throw new Error('missing input ' + label);
  if (size !== undefined && bytes.length !== size) throw new Error(label + ': unexpected size ' + bytes.length);
  const actual = sha256(bytes);
  if (actual !== digest) throw new Error(label + ': unexpected SHA-256 ' + actual);
}

// Git for Windows can put GNU tar first on PATH. It cannot read or write ZIP.
export function archiveTool(platform = process.platform, systemRoot = process.env.SystemRoot) {
  if (platform === 'win32') return join(systemRoot, 'System32', 'tar.exe');
  return platform === 'linux' ? 'bsdtar' : 'tar';
}

// Windows tar can fail to list ZIPs on stdin. Give libarchive a seekable
// copy of the verified bytes. Member names never choose output paths.
function readMembers(bytes, members) {
  const cwd = mkdtempSync(join(tmpdir(), 'windows notice archive '));
  try {
    writeFileSync(join(cwd, 'package'), bytes, { flag: 'wx', mode: 0o600 });
    const tar = (...args) => execFileSync(archiveTool(), args, { cwd, timeout: 30_000 });
    const listing = tar('-tf', 'package').toString('utf8').split(/\r?\n/);
    return new Map(members.map(member => {
      if (listing.filter(path => path === member).length !== 1) throw new Error('missing or duplicate member ' + member);
      return [member, tar('-xOf', 'package', member)];
    }));
  } finally {
    rmSync(cwd, { recursive: true, force: true });
  }
}

export async function retrieveNotices(fetchBytes = download, sources = packages) {
  const files = new Map();
  const inputs = [];
  for (const { name, source, archive, sha256: archiveSha256, root, notices, plugin } of sources) {
    const bytes = await fetchBytes(archive);
    check(archive, bytes, archiveSha256);
    const members = readMembers(bytes, notices.map(([file]) => root + file));
    for (const [file, prefix, size, digest] of notices) {
      const member = root + file;
      const packed = members.get(member);
      const input = { name, source, archive, archiveSha256, member, file, size, sha256: digest };
      let candidate = packed;
      if (plugin) {
        check(member, packed, plugin.zipSha256, plugin.zipSize);
        candidate = await fetchBytes(plugin.url);
        input.sourceFile = plugin.url;
        input.memberSize = plugin.zipSize;
        input.memberSha256 = plugin.zipSha256;
      }
      check(plugin?.url ?? member, candidate, digest, size);
      if (candidate.indexOf(prefix) !== 0) throw new Error('unexpected prefix for ' + member);
      if (plugin && !Buffer.from(candidate.toString('utf8').replaceAll('\n', '\r\n')).equals(packed)) {
        throw new Error('plugin ZIP differs from source beyond line endings');
      }
      if (files.has(file)) throw new Error('duplicate notice ' + file);
      files.set(file, candidate);
      inputs.push(input);
    }
  }
  if (files.size !== 5) throw new Error('expected five Windows notice inputs');
  return { files, report: { status: 'unverified', purpose: 'independent review only', inputs } };
}

export function saveForReview(files, manifest, temp = tmpdir()) {
  const base = realpathSync(temp);
  const fromRepo = relative(realpathSync(resolve(import.meta.dirname, '../../..')), base);
  if (!isAbsolute(fromRepo) && fromRepo !== '..' && !fromRepo.startsWith('..' + sep)) {
    throw new Error('temporary directory must be outside the repository');
  }
  const dir = mkdtempSync(join(base, 'windows-notices-'));
  try {
    const options = { flag: 'wx', mode: 0o600 };
    for (const [file, bytes] of files) {
      if (!/^[A-Za-z][A-Za-z_.-]*$/.test(file)) throw new Error('invalid notice filename ' + file);
      writeFileSync(join(dir, file), bytes, options);
    }
    writeFileSync(join(dir, 'provenance.json'), manifest, options);
    return dir;
  } catch (error) {
    rmSync(dir, { recursive: true, force: true });
    throw error;
  }
}

if (import.meta.main) {
  const args = process.argv.slice(2);
  if (args.length > 1 || (args.length && args[0] !== '--extract')) {
    throw new Error('usage: node windows-notice-inputs.mjs [--extract]');
  }
  const { files, report } = await retrieveNotices();
  const manifest = JSON.stringify(report, null, 2) + '\n';
  if (args.length) console.error('Private review directory: ' + saveForReview(files, manifest));
  process.stdout.write(manifest);
}
