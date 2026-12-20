import { writeFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import corpus from './corpus.json';
import contract from './calculus-contract-corpus.json';
import { evaluateExpression, evaluateRows, type Angle, type RowInput } from './index';

/**
 * The calculus fixtures, the frozen contract corpus and the examples quoted in docs/app/calculator-numerics.md. Their
 * results are written out in full precision when `CALCULUS_FIXTURE_OUTPUT` names a file, so that a run in a
 * clean offline checkout can be compared byte for byte with a run in the working tree (see the doc).
 */
interface CorpusFixture { op: string; input: { expression: string; at?: number; interval?: number[] } }

const corpusExpressions = (corpus as CorpusFixture[]).flatMap(item => {
  if (item.op === 'derivative') return [`derivative(${item.input.expression},${item.input.at})`];
  if (item.op === 'integral') return [`integral(${item.input.expression},${item.input.interval![0]},${item.input.interval![1]})`];
  return [];
});

const examples = [
  'derivative(exp(x),1)', 'derivative(sin(x),pi)', 'derivative(x^2,1.1)', 'derivative(1e10+x,1)', 'derivative(1e9+abs(x),0)',
  'integral(exp(-x^2),0,1)', 'integral(exp(-x),0,10000)', 'integral(ln(x),0,1)', 'integral(1/x,1e308,1.5e308)',
  'integral(tan(x),-2,2)', 'integral(1e-12/x,0,1)', 'integral(5e307,0,4)', 'integral(1e15*(3*x^2-1),0,1)', 'integral(x,0,)'
];

/** The frozen contract corpus (calculus-contract-corpus.json): its expressions, in the angle mode of the row, and its row sets. */
interface ContractRow { expression?: string; angle?: Angle; rows?: RowInput[] }
const contractRows = contract as ContractRow[];

const outputs = (): { expression: string; result: unknown }[] => [
  ...[...corpusExpressions, ...examples].map(expression => ({ expression, result: evaluateExpression(expression) })),
  ...contractRows.map(row => row.rows
    ? { expression: row.rows.map(item => item.text).join(' | '), result: evaluateRows(row.rows)[row.rows.length - 1]!.result }
    : { expression: `${row.angle ?? 'radians'}: ${row.expression!}`, result: evaluateExpression(row.expression!, row.angle ?? 'radians') })
];

describe('calculus fixture output', () => {
  it('is identical every time it is computed', () => {
    expect(JSON.stringify(outputs())).toBe(JSON.stringify(outputs()));
  });
  it.runIf(process.env.CALCULUS_FIXTURE_OUTPUT)('is written out for comparison between checkouts', () => {
    writeFileSync(process.env.CALCULUS_FIXTURE_OUTPUT!, JSON.stringify(outputs(), null, 1) + '\n');
  });
});
