import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
const out = process.env.APCY_E2E_OUT ?? '/tmp/apcy-e2e';
const assertionsPath = resolve(out, 'requirement-coverage-assertions.txt');
let ids = [];
try { ids = (await readFile(assertionsPath, 'utf8')).split(/\r?\n/).filter(Boolean); } catch { /* no geometry assertions yet */ }
const report = { assertedRequirementIds: [...new Set(ids)].sort(), note: 'IDs are recorded by expectBox and expectStyle assertions.' };
await mkdir(dirname(resolve(out, 'requirement-coverage.json')), { recursive: true });
await writeFile(resolve(out, 'requirement-coverage.json'), `${JSON.stringify(report, null, 2)}\n`);
