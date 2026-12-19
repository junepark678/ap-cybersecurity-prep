#!/usr/bin/env node
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { checkWebFile, defaultRoot, walk } from './check-no-python-files.mjs';
import { scanNative, verify } from './native-scan.mjs';

const usage = [
  'node scripts/check-no-python.mjs [dist-directory]',
  'node scripts/check-no-python.mjs --release ZIP | --pdf FILE ...',
  'node scripts/check-no-python.mjs --native FILE',
  'node scripts/check-no-python.mjs --native FILE --bundle FILE --installed DIR --inventory FILE [--nsis SCRIPT] [--report FILE]',
  'node scripts/check-no-python.mjs --verify REPORT --native FILE --bundle FILE',
].join('\n');

try {
  if (/^--(?:release|pdf)(?:=|$)/.test(process.argv[2])) {
    const { scanRelease } = await import('./check-no-python-release.mjs');
    console.log('check-no-python: ' + scanRelease(process.argv.slice(2)));
  } else {
    const names = ['native', 'bundle', 'installed', 'inventory', 'nsis', 'report', 'verify'];
    const { values, positionals, tokens } = parseArgs({
      options: Object.fromEntries(names.map(name => [name, { type: 'string' }])),
      allowPositionals: true, tokens: true,
    });
    const keys = Object.keys(values);
    const options = Object.fromEntries(keys.map(key => [key, path.resolve(values[key])]));
    if (!keys.length) {
      if (positionals.length > 1) throw new Error(usage);
      await walk(path.resolve(positionals[0] || defaultRoot), (name, file, bytes) => checkWebFile(name, bytes));
      console.log('check-no-python: dist contains no prohibited Python paths, launchers, or runtime metadata');
    } else {
      if (positionals.length || !options.native || tokens.length !== keys.length ||
          (!options.bundle && keys.length !== 1)) throw new Error(usage);
      if (options.verify) {
        if (keys.length !== 3) throw new Error(usage);
        await verify(JSON.parse(await readFile(options.verify, 'utf8')), options);
        console.log('check-no-python: filenames and hashes match the scan report');
      } else {
        if (options.bundle && !(options.installed && options.inventory)) throw new Error(usage);
        const result = await scanNative(options);
        console.log(options.report ? 'check-no-python: verified ' + result.bundle.name : JSON.stringify(result, null, 2));
      }
    }
  }
} catch (error) {
  console.error('check-no-python: ' + error.message);
  process.exitCode = 1;
}
