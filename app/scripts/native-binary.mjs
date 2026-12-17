import { spawnSync } from 'node:child_process';
import { checkDependency, sha256 } from './check-no-python-files.mjs';

// Never run a binary to discover its imports (including via ldd or --appimage-extract).
export function run(tool, args, options = {}) {
  const result = spawnSync(tool, args, {
    encoding: 'utf8', maxBuffer: 128 * 1024 * 1024, timeout: 180_000,
    env: { ...process.env, LC_ALL: 'C' }, ...options,
  });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(tool + ' failed: ' + (result.stderr || result.stdout || result.signal));
  return result;
}

export function binaryType(bytes) {
  const magic = bytes.subarray(0, 4).toString('hex');
  if (magic === '7f454c46') return 'ELF';
  if (/^(?:feedfac[ef]|c[ef]faedfe|cafebab[ef]|b[ef]bafeca)$/.test(magic)) return 'Mach-O';
  if (magic.startsWith('4d5a')) return 'PE';
  return null;
}

const markers = /libpython|libpypy|pythonw?[\d.]*t?\.(?:dll|exe)|python-exec|Python\.framework|PYTHONHOME|_frozen_importlib|(?:^|[^a-z])_?Py(?:Init_\w+|_(?:BytesMain|Main|Initialize|RunMain|Import|Finalize|Config|FrozenMain)|Import_|Run_|GILState_|Object_|Eval_)|PyInstaller|_MEIPASS|PYZ-00\.pyz|PyOxidizer|__nuitka|pyi-runtime-tmpdir/i;
export function checkRuntime(name, bytes) {
  // Tauri's x86_64 AppRun sets PYTHONHOME unconditionally, even for this
  // Rust-only payload. Only this exact launcher has that known false positive.
  // Its ELF imports, inventory entry and every file it launches are still checked.
  if (name.endsWith('/AppRun.wrapped') &&
      sha256(bytes) === 'f30140a43a0a59e46db21bdefdf749b9e9f2c6946e92afabbacf98b8ae73fb4f') return;
  // Bound transient string memory on large installers. Overlap the longest
  // marker, and check wide strings at either alignment.
  const block = 1024 * 1024;
  for (let start = 0; start < bytes.length; start += block) {
    const chunk = bytes.subarray(start, start + block + 256);
    if (markers.test(chunk.toString('latin1')) || chunk.includes(Buffer.from('MEI\x0c\x0b\x0a\x0b\x0e')) ||
        markers.test(chunk.toString('utf16le')) || markers.test(chunk.toString('utf16le', 1))) {
      throw new Error(name + ': Python binary signature or frozen runtime');
    }
  }
}

function inspect(tool, args, file) {
  const { stdout, stderr } = run(tool, [...args, file]);
  if (stderr.trim() || !stdout.trim()) throw new Error('cannot inspect ' + file + ': ' + stderr);
  if (markers.test(stdout)) throw new Error(file + ': Python symbol or linked runtime');
  return stdout;
}

export function inspectBinary(file, bytes) {
  const type = binaryType(bytes);
  if (!type) throw new Error(file + ': missing native binary signature');
  checkRuntime(file, bytes);
  let imports;
  if (type === 'ELF') {
    const elf = inspect('readelf', ['--wide', '--file-header', '--dynamic', '--symbols'], file);
    if (!/Type:\s+(?:EXEC|DYN)\b/.test(elf)) throw new Error('invalid ELF executable: ' + file);
    imports = [...elf.matchAll(/\(NEEDED\).*?\[([^\]]+)\]/g)].map(match => match[1]);
  } else if (type === 'Mach-O') {
    const mach = process.platform === 'darwin'
      ? inspect('otool', ['-arch', 'all', '-l'], file)
      : inspect('llvm-objdump', ['--macho', '--arch=all', '--private-headers'], file);
    if (!mach.includes('LC_SEGMENT')) throw new Error('invalid Mach-O: ' + file);
    imports = [...mach.matchAll(/^\s*name (.+?) \(offset \d+\)/gm)].map(match => match[1]);
  } else {
    // llvm-readobj reports both Import and DelayImport blocks with --coff-imports.
    const pe = inspect('llvm-readobj', ['--file-headers', '--coff-imports'], file);
    if (!pe.includes('ImageOptionalHeader') ||
        (/DelayImportDescriptorRVA: 0x[1-9A-F]/i.test(pe) && !pe.includes('DelayImport {'))) {
      throw new Error('incomplete PE import inspection: ' + file);
    }
    imports = [...pe.matchAll(/(?:Delay)?Import \{\s+Name: (.+)/g)].map(match => match[1].trim());
  }
  for (const dependency of imports) checkDependency(dependency);
  return { type, imports: [...new Set(imports)].sort() };
}
