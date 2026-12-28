// Measure the integrated calculator's incremental minified JS and CSS using release bundle settings.
import { build } from 'esbuild';

const withoutCalculator = {
  name: 'calculator-size-baseline',
  setup(builder) {
    builder.onResolve({ filter: /^\.\.\/calculator\/ui$/ }, () => ({ path: 'disabled', namespace: 'calculator-size' }));
    builder.onLoad({ filter: /.*/, namespace: 'calculator-size' }, () => ({
      contents: 'export class CalculatorStores {} export class CalculatorStore {} export function useCalculatorTool() { return {}; } export function CalculatorPanel() { return null; }',
    }));
  },
};

const seedOverCap = process.argv[2] === '--seed-over-cap';
if (process.argv.length !== (seedOverCap ? 3 : 2)) throw new Error('usage: node scripts/calculator-qualification-budget.mjs [--seed-over-cap]');
const cap = 384 * 1024;

const bundle = async (plugins, seed = false) => {
  const { outputFiles, metafile } = await build({
    entryPoints: ['src/main.tsx'], outfile: 'app.js', write: false,
    define: { __APCY_RELEASE__: 'true', __ATTEMPT_CRITERIA__: '{}' },
    bundle: true, format: 'iife', target: ['es2020', 'safari16.4', 'chrome111'],
    // A valid script comment simulates extra shipped bytes without changing the production entry.
    banner: seed ? { js: '/*' + 'x'.repeat(cap) + '*/' } : undefined,
    metafile: true, minify: true, legalComments: 'none', external: ['fonts/*'], plugins,
  });
  return {
    bytes: Object.fromEntries(outputFiles.map(file => [file.path.endsWith('.css') ? 'css' : 'js', file.contents.length])),
    inputs: Object.values(metafile.outputs).flatMap(output => Object.entries(output.inputs)),
  };
};

const { bytes: integrated, inputs } = await bundle([], seedOverCap);
const { bytes: baseline } = await bundle([withoutCalculator]);
const calculatorInputs = {};
for (const [path, { bytesInOutput }] of inputs) {
  if (!path.startsWith('src/calculator/')) continue;
  const part = path.split('/')[2];
  const category = ['field', 'fit', 'graph', 'plot', 'ui'].includes(part) ? part : 'core';
  calculatorInputs[category] = (calculatorInputs[category] ?? 0) + bytesInOutput;
}
const developmentInputs = [...new Set(inputs.map(([path]) => path)
  .filter(path => /(?:^|\/)(?:e2e|testing|fixtures|gallery)(?:\/|\.)|(?:corpus|reference).*\.json$|\.(?:test|spec)\.[jt]sx?$/.test(path)))];
const delta = { js: integrated.js - baseline.js, css: integrated.css - baseline.css };
const total = delta.js + delta.css;
console.log(JSON.stringify({ integrated, baseline, delta, total, limit: cap, calculatorInputs, developmentInputs }, null, 2));
if (total <= 0 || total > cap || developmentInputs.length) process.exitCode = 1;
