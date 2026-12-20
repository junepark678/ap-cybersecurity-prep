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
  const root = resolve('..');
  const { catalogue, hashes } = await checkCatalogue('dist', await releasedIds(root), await desktopExams(root, compiled));
  await writeFile(report, JSON.stringify({ catalogue, hashes, expected: expectedPage(catalogue) }, null, 2) + '\n');
}
