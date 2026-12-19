import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { checkCatalogue, checkEmbedded, expectedPage } from '../desktop-ci/release.mjs';

const [compiled, report] = process.argv.slice(2);
if (compiled === '--embedded') {
  const { hashes } = JSON.parse(await readFile(report, 'utf8'));
  checkEmbedded('/native', '/build', hashes);
  console.log('embedded release catalogue and assets match the frozen web build');
} else {
  const { releasedIds } = await import('../released.ts');
  const { installedExams } = await import('../read-package.ts');
  const root = resolve('..');
  const { catalogue, hashes } = await checkCatalogue('dist', await releasedIds(root), await installedExams(true, root, compiled));
  await writeFile(report, JSON.stringify({ catalogue, hashes, expected: expectedPage(catalogue) }, null, 2) + '\n');
}
