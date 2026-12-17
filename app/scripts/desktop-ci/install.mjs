import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { copyFileSync, globSync, lstatSync, mkdirSync, readFileSync } from 'node:fs';
import { basename, join, resolve, sep } from 'node:path';

export function checksums(root, pattern) {
  const names = globSync(pattern, { cwd: root }).filter(name => lstatSync(join(root, name)).isFile()).sort();
  assert.ok(names.length, 'no files to hash in ' + root);
  return names.map(name => {
    const digest = createHash('sha256').update(readFileSync(join(root, name))).digest('hex');
    return digest + '  ' + name.split(sep).join('/') + '\n';
  }).join('');
}

export function run(command, args, options = {}) {
  return execFileSync(command, args, { stdio: 'inherit', timeout: 300_000, ...options });
}

export function one(root, pattern) {
  const matches = globSync(pattern, { cwd: root });
  assert.equal(matches.length, 1, 'expected exactly one ' + pattern + ' under ' + root + ', got ' + matches.length);
  return resolve(root, matches[0]);
}

function installDeb(bundle, work, installed) {
  // Keep the real package manager's database outside the tree being compared.
  // Its copy of the runner's package status lets dpkg check Depends normally.
  const database = join(work, 'dpkg');
  mkdirSync(database);
  copyFileSync('/var/lib/dpkg/status', join(database, 'status'));
  run('dpkg', ['--force-not-root', '--instdir=' + installed, '--admindir=' + database, '--install', bundle],
    { stdio: ['ignore', 'inherit', 'pipe'] }); // Ignore missing host file lists unless dpkg fails.
}

export function install(format, bundle, payload, work) {
  const root = join(work, 'installed');
  mkdirSync(root);
  switch (format) {
    case 'deb': {
      installDeb(bundle, work, root);
      const native = join(root, 'usr/bin/practice-exam');
      return { installed: root, native, application: native };
    }
    case 'appimage': {
      // The read-only image is the installation. Materialize the runtime's own
      // tree separately from the scanner's unsquashfs extraction and run AppRun.
      run(bundle, ['--appimage-extract'], { cwd: root, stdio: ['ignore', 'ignore', 'inherit'] });
      const installed = join(root, 'squashfs-root');
      return { installed, native: join(installed, 'usr/bin/practice-exam'), application: join(installed, 'AppRun') };
    }
    case 'nsis': {
      // The unquoted /D switch must be last, including when the path has spaces.
      run(bundle, ['/S', '/D=' + root], { windowsVerbatimArguments: true });
      const native = join(root, 'practice-exam.exe');
      return { installed: root, native, application: native };
    }
    case 'dmg':
    case 'zip': {
      if (format === 'dmg') {
        const app = one(payload, '*.app');
        run('ditto', [app, join(root, basename(app))]);
      } else {
        run('ditto', ['-x', '-k', bundle, root]);
      }
      const installed = one(root, '*.app');
      const native = one(installed, 'Contents/MacOS/*');
      run('lipo', ['-verify_arch', 'arm64', 'x86_64', native]);
      run('codesign', ['--verify', '--deep', '--strict', installed]);
      for (const arch of ['arm64', 'x86_64']) {
        // codesign prints signature information on stderr.
        const signed = spawnSync('codesign', ['-dvv', '--arch', arch, installed], { encoding: 'utf8' });
        assert.equal(signed.status, 0, signed.stderr);
        assert.match(signed.stderr, /Signature=adhoc/);
      }
      return { installed, native, application: installed };
    }
    default:
      throw new Error('unsupported format ' + format);
  }
}
