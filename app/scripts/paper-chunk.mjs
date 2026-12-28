// The scratch paper and the calculator of the phone (#721, #718) as a chunk of their own: `paper.js` and `paper.css`
// beside the page's bundle, fetched when a math question is drawn, so that what the phone loads at its start does not
// grow. The bundles are plain scripts (the page's policy allows nothing else to be simpler), so the chunk does not
// import what the page already holds: it takes it from the page (`src/shell/phone/paper/shared.ts`), and there is one
// Preact, one catalogue of words and one set of keys.
import { build } from 'esbuild';
import { stat } from 'node:fs/promises';
import { resolve } from 'node:path';

/** What the chunk takes from the page, by the name it has in `shared.ts`, and the names it may take of each. */
export const SHARED_SOURCES = {
  'components': { file: 'src/components/index', names: ['Icon'] },
  'content/math': { file: 'src/content/math', names: ['parseTex', 'splitMath'] },
  'render/math': { file: 'src/render/math', names: ['linear', 'mathElement', 'mathLayout', 'speak'] },
  'text/trainer': { file: 'src/text/trainer', names: ['fill', 'trainerText'] },
  'text/trainer-paper': { file: 'src/text/trainer-paper', names: ['paperText'] },
  'text/trainer-set': { file: 'src/text/trainer-set', names: ['setText'] },
  'shell/phone/finish': { file: 'src/shell/phone/finish', names: ['hiddenSides', 'useFinish'] },
  'shell/phone/Keys': { file: 'src/shell/phone/Keys', names: ['Keys', 'useTextZoom'] },
  'shell/phone/swipe': { file: 'src/shell/phone/swipe', names: ['EDGE', 'still'] },
};
export const SHARED_PACKAGES = ['preact', 'preact/hooks', 'preact/jsx-runtime'];

const NAMESPACE = 'apcy-shared';

/** Leads the imports of what the page holds to the page. An import of a name that the page does not give fails the build. */
function sharedPlugin(root) {
  const files = new Map(Object.entries(SHARED_SOURCES).map(([key, { file }]) => [resolve(root, file), key]));
  return { name: 'paper-shared', setup({ onResolve, onLoad }) {
    onResolve({ filter: /^preact(?:\/hooks|\/jsx-runtime)?$/ }, ({ path }) => ({ path, namespace: NAMESPACE }));
    onResolve({ filter: /^\./ }, ({ path, resolveDir, namespace }) => {
      if (namespace === NAMESPACE) return undefined;
      const at = resolve(resolveDir, path).replace(/\.tsx?$/, '');
      const key = files.get(at) ?? files.get(resolve(at, 'index'));
      return key ? { path: key, namespace: NAMESPACE } : undefined;
    });
    onLoad({ filter: /.*/, namespace: NAMESPACE }, async ({ path }) => {
      const names = SHARED_SOURCES[path]?.names ?? Object.keys(await import(path)).filter(name => name !== 'default');
      return { contents: `const held = globalThis.__apcyShared[${JSON.stringify(path)}];\nexport const { ${names.join(', ')} } = held;\n`, loader: 'js' };
    });
  } };
}

/** The desktop's calculator panel is not in the phone's build: the phone has no page to give it to. */
export const noDesktopCalculator = { name: 'no-desktop-calculator', setup({ onResolve }) {
  onResolve({ filter: /\/practice-calculator$/ }, ({ path, resolveDir }) => ({ path: resolve(resolveDir, `${path}-none.tsx`) }));
} };

/** What must not be in the bundle that the phone loads at its start. */
export const CHUNK_CODE = /^src\/(?:calculator\/|shell\/phone\/paper\/(?!slot\.|shared\.))/;

/** Builds `paper.js` and `paper.css` into `dist`, and says their sizes. */
export async function buildPaper(dist, define, root = process.cwd()) {
  const made = await build({
    define, metafile: true, plugins: [sharedPlugin(root)], entryPoints: [resolve(root, 'src/shell/phone/paper/chunk.ts')], bundle: true, format: 'iife',
    target: ['es2020', 'safari16.4', 'chrome111'], outfile: resolve(dist, 'paper.js'), minify: true, legalComments: 'none', external: ['fonts/*']
  });
  const [script, style] = await Promise.all(['paper.js', 'paper.css'].map(async name => (await stat(resolve(dist, name))).size));
  console.log(`build: paper chunk ${script} bytes of script, ${style} bytes of styles`);
  return made;
}
