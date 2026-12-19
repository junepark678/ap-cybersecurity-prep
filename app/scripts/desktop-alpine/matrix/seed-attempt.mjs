// A finished attempt for the launch matrix's print check (#307): the browser tests' own record builder
// (app/e2e/support/sitting.ts) runs the real engine over the dev content's fx-mini fixture, so the
// record is valid for exactly the exam the AppImage ships. Needs Node's type stripping (22.18 and
// later) and the source tree at `root` with app/ and exams/fixtures/.
import { existsSync } from 'node:fs';
import { registerHooks } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

let hooked = false;

// The app's sources import each other without extensions, as the bundler allows.
function resolveTypeScript() {
  if (hooked) return;
  hooked = true;
  registerHooks({
    resolve(specifier, context, next) {
      if ((specifier.startsWith('.') || specifier.startsWith('/')) && !/\.[cm]?[jt]sx?$|\.json$/.test(specifier)
          && context.parentURL?.endsWith('.ts')) {
        for (const suffix of ['.ts', '.tsx', '/index.ts']) {
          const url = new URL(specifier + suffix, context.parentURL);
          if (existsSync(fileURLToPath(url))) return next(url.href, context);
        }
      }
      return next(specifier, context);
    },
  });
}

/** `{ id, key, value }`: the localStorage entry that makes Home list a finished fx-mini attempt. */
export async function finishedAttempt(root = '/source', id = 'matrix-print') {
  resolveTypeScript();
  const sitting = await import(pathToFileURL(path.join(root, 'app/e2e/support/sitting.ts')).href);
  const record = sitting.finishedRecord({ id, name: 'Matrix', pack: sitting.questionPackage('fx-mini') });
  return { id, key: sitting.recordKey(id), value: JSON.stringify(record) };
}
