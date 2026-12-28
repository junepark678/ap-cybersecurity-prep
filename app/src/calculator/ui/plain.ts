import { COORDINATES } from '../ast';
import { parseRow } from '../parser';
import { planRowModel, type RowModel } from '../row-model';
import { finish } from '../scheduler';
import type { CalculatorExpression } from './state';

type Coordinate = typeof COORDINATES[number];
const isCoordinate = (name: string): name is Coordinate => (COORDINATES as readonly string[]).includes(name);

/** Letters that stand in for x and y: none that a path, a polar curve or a constant has a use for. */
const STAND_INS = 'QWZKJHGVUNMDBCAFLOPSqwzkjhgvunmdbcaflops';

/** `text` with the one letter at each of `places` replaced: the same length, so every span of the engine still fits. */
const withLetter = (text: string, places: readonly number[], letter: string): string =>
  places.reduce((now, at) => now.slice(0, at) + letter + now.slice(at + 1), text);

export interface PlainRows {
  readonly rows: readonly CalculatorExpression[];
  /** The letter that stands for x or y in `rows`, by that letter. */
  readonly letters: ReadonlyMap<string, Coordinate>;
}

/**
 * The rows of a calculator without a graph, as the engine takes them (#720 T5). There x and y are letters like any
 * other: `x = 3` gives x a value, and `2x + 1` under it is 7. The engine never gives x or y a value, since with a graph
 * `x = 3` is a line. So a row `x = …` or `y = …` whose right side has neither x nor y goes to the engine under a
 * letter that no row uses, and with it every x or y that means that value. A row that is still a curve or a region
 * (`y = 2x + 1`, `x^2 + y^2 = 4`) stays as it is and says that it needs a graph.
 */
export function plainRows(rows: readonly CalculatorExpression[], model: RowModel): PlainRows {
  const heads = model.rows.flatMap(row => {
    const comparison = row.parsed?.kind === 'relation' ? row.parsed.comparison : null;
    const left = comparison?.operands[0];
    return comparison && comparison.ops.length === 1 && comparison.ops[0] === '=' && left?.type === 'name' && isCoordinate(left.name)
      ? [{ index: row.index, name: left.name, at: left.span.start }] : [];
  });
  if (!heads.length) return { rows, letters: new Map() };

  const used = new Set(rows.flatMap(row => [...row.text]));
  const free = [...STAND_INS].filter(letter => !used.has(letter));
  const standIn = new Map<Coordinate, string>(COORDINATES.flatMap((name, index) => (free[index] ? [[name, free[index]] as const] : [])));
  // The head alone first: the row is a value if what is left of it is a definition with no x and no y in it.
  const tried = rows.map((row, index) => {
    const head = heads.find(candidate => candidate.index === index);
    const letter = head && standIn.get(head.name);
    return head && letter ? { ...row, text: withLetter(row.text, [head.at], letter) } : row;
  });
  const values = finish(planRowModel(tried, parseRow)).rows;
  const stated = heads.filter(head => standIn.has(head.name) && values[head.index]?.kind === 'variable'
    && !values[head.index]!.references.some(reference => !reference.isCall && isCoordinate(reference.name)));
  const given = new Set(stated.map(head => head.name));
  if (!given.size) return { rows, letters: new Map() };

  const plain = rows.map((row, index) => {
    let text = row.text;
    const head = stated.find(candidate => candidate.index === index);
    if (head) text = withLetter(text, [head.at], standIn.get(head.name)!);
    for (const name of given) {
      const places = (model.rows[index]?.references ?? []).filter(reference => reference.name === name && !reference.isCall).map(reference => reference.span.start);
      text = withLetter(text, places, standIn.get(name)!);
    }
    return text === row.text ? row : { ...row, text };
  });
  return { rows: plain, letters: new Map([...given].map(name => [standIn.get(name)!, name] as const)) };
}
