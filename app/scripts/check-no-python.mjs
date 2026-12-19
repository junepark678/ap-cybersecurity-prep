#!/usr/bin/env node
import { lstat, readdir, readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const forbiddenName = /(?:\.py|\.pyc|\.pyo|\.pyd|\.pyw|\.pyz|\.whl|\.egg|\.dist-info|\.egg-info)$/i;
const forbiddenExact = /^(?:__pycache__|site-packages|dist-packages|pyvenv\.cfg|pyproject\.toml|uv\.lock|requirements[^/]*\.txt)$/i;
const forbiddenPrefix = /^(?:python|libpython|pip)/i;
const pythonShebang = /^#![^\r\n]*\bpython(?:\d+(?:\.\d+)*)?(?:w)?(?:\s|$)/i;
const metadataPatterns = [
  /(?:^|[\s"'])python(?:\d+(?:\.\d+)*)?(?:-?\s*(?:>=|==|<=|~=|!=|>|<)\s*[\w.*+!-]+)?(?:\s*(?:[,;\]\}"']|$))/im,
  /(?:^|[\s"'])(?:python(?:-?version)?|requires-python)\s*[:=]\s*[^\r\n]+/im,
  /(?:^|[\s"'])(?:pip|setuptools|virtualenv)\s*(?:[<>=!~]|$)/im,
];

function fail(message) {
  console.error(`check-no-python: ${message}`);
  process.exitCode = 1;
}

async function scan(root) {
  let rootInfo;
  try {
    rootInfo = await lstat(root);
  } catch (error) {
    throw new Error(`cannot inspect input ${root}: ${error.message}`);
  }
  if (rootInfo.isSymbolicLink() || !rootInfo.isDirectory()) throw new Error(`input must be a real directory: ${root}`);

  const violations = [];
  async function visit(dir, relative = '') {
    let names;
    try {
      names = await readdir(dir);
    } catch (error) {
      throw new Error(`cannot read ${relative || '.'}: ${error.message}`);
    }
    names.sort();
    for (const name of names) {
      const rel = relative ? `${relative}/${name}` : name;
      if (forbiddenName.test(name) || forbiddenExact.test(name) || forbiddenPrefix.test(name)) violations.push(`${rel}: forbidden path`);
      const full = path.join(dir, name);
      let info;
      try {
        info = await lstat(full);
      } catch (error) {
        throw new Error(`cannot inspect ${rel}: ${error.message}`);
      }
      if (info.isSymbolicLink()) throw new Error(`symlink is not allowed in dist: ${rel}`);
      if (info.isDirectory()) {
        await visit(full, rel);
      } else if (info.isFile()) {
        let contents;
        try {
          contents = await readFile(full);
        } catch (error) {
          throw new Error(`cannot read ${rel}: ${error.message}`);
        }
        // Inspect text formats only; broad prose matches would reject legitimate discussion.
        if (isTextFile(name, contents)) {
          const text = contents.toString('utf8');
          const firstLine = text.split(/\r?\n/, 1)[0];
          if (pythonShebang.test(firstLine)) violations.push(`${rel}: Python shebang`);
          if (isMetadataFile(name) && metadataPatterns.some((pattern) => pattern.test(text))) {
            violations.push(`${rel}: Python runtime/dependency metadata`);
          }
        }
      } else {
        throw new Error(`unsupported filesystem entry in dist: ${rel}`);
      }
    }
  }
  await visit(root);
  return violations;
}

function isMetadataFile(name) {
  return /(?:^|\.)?(?:package\.json|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb?|requirements[^/]*\.txt|pyproject\.toml|setup\.cfg|setup\.py|metadata|\.toml|\.ya?ml|\.json|\.ini|\.cfg)$/i.test(name);
}

function isTextFile(name, bytes) {
  if (/\.(?:html?|css|js|mjs|cjs|json|ya?ml|toml|ini|cfg|txt|xml|svg|webmanifest|lock)$/i.test(name)) return true;
  return !bytes.subarray(0, Math.min(bytes.length, 8192)).includes(0);
}

const [arg] = process.argv.slice(2);
const defaultRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../dist');
if (/^--(?:release|pdf)(?:=|$)/.test(arg)) {
  try {
    const { scanRelease } = await import('./check-no-python-release.mjs');
    console.log('check-no-python: ' + scanRelease(process.argv.slice(2)));
  } catch (error) {
    fail(error.message);
  }
} else if (process.argv.length > 3) {
  fail('usage: node scripts/check-no-python.mjs [dist-directory]');
} else {
  try {
    const violations = await scan(arg ? path.resolve(arg) : defaultRoot);
    if (violations.length) {
      for (const violation of violations) console.error(`check-no-python: ${violation}`);
      process.exitCode = 1;
    } else {
      console.log('check-no-python: dist contains no prohibited Python paths, launchers, or runtime metadata');
    }
  } catch (error) {
    fail(error.message);
  }
}
