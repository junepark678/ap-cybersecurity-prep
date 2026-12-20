import { resolve } from 'node:path';
import { buildApp } from './build-app.mjs';
import { installedExams } from './read-package.ts';

const release = process.argv[2] === '--release';
if (process.argv.length !== (release ? 3 : 2)) throw new Error('usage: node scripts/build.mjs [--release]');
await buildApp({ release, loadExams: () => installedExams(release, resolve('..')) });
