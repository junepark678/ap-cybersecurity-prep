import { createHash } from 'node:crypto';
import { lstat, readdir, readFile, readlink, realpath } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const defaultRoot = fileURLToPath(new URL('../dist', import.meta.url));
export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

const forbidden = /^(?:python|libpython|pip)|\.(?:py[cdowz]?|whl|egg|dist-info|egg-info)$|^(?:__pycache__|site-packages|dist-packages|pyvenv\.cfg|pyproject\.toml|uv\.lock|requirements.*\.txt)$/i;
const pythonCommand = /(?:^|[^\w])(?:pythonw?|pypy|pip)(?:\d+(?:\.\d+)*)?[tw]?(?:\.exe)?(?=$|[^\w])/i;
const metadata = /(?:package\.json|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb?|metadata|\.toml|\.ya?ml|\.json|\.ini|\.cfg)$/i;
const metadataPatterns = [
  /(?:^|[\s"'])python(?:\d+(?:\.\d+)*)?(?:-?\s*(?:>=|==|<=|~=|!=|>|<)\s*[\w.*+!-]+)?(?:\s*(?:[,;\]\}"']|$))/im,
  /(?:^|[\s"'])(?:python(?:-?version)?|requires-python)\s*[:=]\s*[^\r\n]+/im,
  /(?:^|[\s"'])(?:pip|setuptools|virtualenv)\s*(?:[<>=!~]|$)/im,
  /["'](?:libpython|python|pip|pyo3|cpython)[\w.-]*["']\s*:/i,
];
const launcher = /(?:^|\/)(?:AppRun[^/]*|preinst|postinst|prerm|postrm|config|.*\.(?:sh|bash|nsi|nsh|cmd|bat|ps1|desktop|service))$/i;

export function checkName(name) {
  for (const part of name.split(/[\\/]/)) {
    if (forbidden.test(part)) throw new Error(name + ': forbidden path');
  }
}

export function checkDependency(name) {
  if (typeof name !== 'string' || !name.trim()) throw new Error('invalid runtime dependency');
  if (/(?:python|pypy|pyinstaller|pyo3|pyoxidizer|(?:^|[^\w])pip\d*\b)/i.test(name)) {
    throw new Error(name + ': Python runtime/dependency metadata');
  }
}

export function decodeText(bytes) {
  const bom = bytes.subarray(0, 2).toString('hex');
  const encoding = bom === 'fffe' ? 'utf-16le' : bom === 'feff' ? 'utf-16be' : 'utf-8';
  if (encoding === 'utf-8' && bytes.includes(0)) return null;
  try {
    const text = new TextDecoder(encoding, { fatal: true }).decode(bytes);
    return text.includes('\0') ? null : text;
  } catch {
    return null;
  }
}

export function checkText(name, text) {
  const firstLine = text.split(/[\r\n]/, 1)[0];
  if (firstLine.startsWith('#!') && pythonCommand.test(firstLine)) throw new Error(name + ': Python shebang');
  if (metadata.test(name) && metadataPatterns.some(pattern => pattern.test(text))) {
    throw new Error(name + ': Python runtime/dependency metadata');
  }
  if (/(?:^|\/)control$/i.test(name)) {
    for (const line of text.replace(/\r?\n[ \t]+/g, ' ').split(/\r?\n/)) {
      if (/^(?:Depends|Pre-Depends|Recommends|Suggests):/i.test(line)) checkDependency(line);
    }
  }
  if (launcher.test(name) || firstLine.startsWith('#!')) {
    const commands = text.replace(/\\\r?\n/g, '').replace(/^\s*[#;].*$/gm, '');
    if (pythonCommand.test(commands) || /libpython|python\d*\.dll|python\.framework|\bpy\.exe\b/i.test(commands)) {
      throw new Error(name + ': Python launcher or installer command');
    }
  }
}

// Only allow the static assets the web build can ship. Never silently skip binary files.
export function staticAsset(name, bytes) {
  const signature = bytes.subarray(0, 4).toString('hex');
  return (/\.woff2$/i.test(name) && signature === '774f4632') ||
    (/\.png$/i.test(name) && signature === '89504e47') ||
    (/\.ico$/i.test(name) && signature === '00000100');
}

export async function readRegular(file) {
  const info = await lstat(file);
  if (!info.isFile() || !(info.mode & 0o444)) throw new Error('expected readable regular file: ' + file);
  return readFile(file);
}

// Do not follow links during traversal. Native bundles may use internal aliases.
// Hash the link text as well so an installed alias cannot silently change targets.
export async function walk(root, visit, { native = false, dmg = false, directory } = {}) {
  if (!(await lstat(root)).isDirectory()) throw new Error('input must be a real directory: ' + root);
  const base = await realpath(root);
  const manifest = Object.create(null);
  async function descend(dir, prefix) {
    for (const entry of (await readdir(dir)).sort()) {
      const name = prefix + entry;
      const file = path.join(dir, entry);
      if (entry.includes('\\') || /[\r\n]/.test(entry)) throw new Error('unsafe filename: ' + name);
      checkName(name);
      const info = await lstat(file);
      if (info.isDirectory()) {
        directory?.(name);
        await descend(file, name + '/');
      } else if (info.isSymbolicLink()) {
        if (!native) throw new Error('symlink is not allowed in dist: ' + name);
        const target = await readlink(file);
        checkName(target);
        if (!(dmg && name === 'Applications' && target === '/Applications')) {
          const rel = path.relative(base, await realpath(file));
          if (path.isAbsolute(target) || path.isAbsolute(rel) || rel.split(path.sep)[0] === '..') {
            throw new Error('external symlink: ' + name);
          }
        }
        manifest[name] = 'link:' + sha256(target);
      } else {
        const bytes = await readRegular(file);
        await visit(name, file, bytes, info);
        manifest[name] = sha256(bytes);
      }
    }
  }
  await descend(root, '');
  if (!Object.keys(manifest).length) throw new Error('empty input: ' + root);
  return manifest;
}

export function checkWebFile(name, bytes) {
  const text = decodeText(bytes);
  if (text !== null) checkText(name, text);
  else if (!staticAsset(name, bytes)) throw new Error(name + ': opaque file in dist');
  return text;
}
