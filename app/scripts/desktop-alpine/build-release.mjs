// The container receives a fresh, council-checked compilation from the host.
import { resolve } from 'node:path';
import { buildApp } from '../build-app.mjs';
import { desktopExams } from '../read-package.ts';

await buildApp({
  release: true,
  releasePlansRoot: '/compiled/plans',
  releaseTrainerRoot: '/compiled/trainer',
  loadExams: () => desktopExams(resolve('..'), '/compiled'),
});
