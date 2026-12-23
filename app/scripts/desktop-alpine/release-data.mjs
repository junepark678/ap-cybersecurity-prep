import { readFile, writeFile } from 'node:fs/promises';
import { sha256 } from '../check-no-python-files.mjs';
import { resolve } from 'node:path';
import { checkCatalogue, checkEmbedded, expectedPage } from '../desktop-ci/release.mjs';

const [compiled, report] = process.argv.slice(2);
if (compiled === '--embedded') {
  const data = await readFile(report);
  const { hashes } = JSON.parse(data);
  checkEmbedded('/native', '/build', hashes);
  await writeFile(process.argv[4], JSON.stringify({
    releaseData: sha256(data), native: sha256(await readFile('/native')),
  }) + '\n', { flag: 'wx' });
  console.log('embedded release catalogue and assets match the frozen web build');
} else {
  const { releasedIds } = await import('../released.ts');
  const { desktopExams } = await import('../read-package.ts');
  const { releasePlans } = await import('../release-plans.mjs');
  const { planCatalogue } = await import('../plan-catalogue.mjs');
  const root = resolve('..');
  const stagedPlans = await releasePlans(resolve(compiled, 'plans'));
  const allowed = JSON.parse(await readFile(resolve(import.meta.dirname, '../../src/content/generated/profiles.development.json'), 'utf8'));
  const expectedPlans = planCatalogue(stagedPlans, { release: true, developmentProfiles: allowed }).listed
    .map(({ sourceDirectory, ...plan }) => plan);
  if (expectedPlans.length !== stagedPlans.length) throw new Error('release plan catalogue dropped a production plan');
  const { catalogue, planCatalogue: plans, hashes } = await checkCatalogue('dist', await releasedIds(root), {
    ...await desktopExams(root, compiled), releasePlans: stagedPlans, planCatalogue: expectedPlans,
  });
  await writeFile(report, JSON.stringify({ catalogue, planCatalogue: plans, hashes, expected: expectedPage(catalogue, plans) }, null, 2) + '\n');
}
