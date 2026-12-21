// Measure the integrated calculator's incremental minified JS and CSS using release bundle settings.
import { build } from 'esbuild';

const withoutCalculator = {
  name: 'calculator-size-baseline',
  setup(builder) {
    builder.onResolve({ filter: /^\.\.\/calculator\/ui$/ }, () => ({ path: 'disabled', namespace: 'calculator-size' }));
    builder.onLoad({ filter: /.*/, namespace: 'calculator-size' }, () => ({
      contents: 'export class CalculatorStores {} export function useCalculatorTool() { return {}; }',
    }));
  },
};

const bundle = async plugins => {
  const { outputFiles } = await build({
    entryPoints: ['src/main.tsx'], outfile: 'app.js', write: false,
    define: { __APCY_RELEASE__: 'true', __ATTEMPT_CRITERIA__: '{}' },
    bundle: true, format: 'iife', target: ['es2020', 'safari16.4', 'chrome111'],
    minify: true, legalComments: 'none', external: ['fonts/*'], plugins,
  });
  return Object.fromEntries(outputFiles.map(file => [file.path.endsWith('.css') ? 'css' : 'js', file.contents.length]));
};

const integrated = await bundle([]);
const baseline = await bundle([withoutCalculator]);
const delta = { js: integrated.js - baseline.js, css: integrated.css - baseline.css };
const total = delta.js + delta.css;
const limit = 150 * 1024;
console.log(JSON.stringify({ integrated, baseline, delta, total, limit }, null, 2));
if (total <= 0 || total > limit) process.exitCode = 1;
