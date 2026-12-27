// The signs of the numbers that the app itself sets on a phone (#706). The bank writes a negative number in a cell of a
// table as a keyboard does, with a hyphen, and so does the answer that a learner is told. A formula has a minus sign
// already, and the two stand side by side. The words of a question are not changed: only a number that stands alone.
import type { TrainerItem } from '../../trainer/types';

type Blocks = TrainerItem['stem'];
type Table = { type: 'table'; columns: readonly string[]; rows: readonly (readonly string[])[] };

/** A number and nothing else, with a hyphen for its sign: `-3`, `-1.999`, `-7/2`, `-8%`. */
const NEGATIVE = /^\s*-(?=\.?\d)[\d.,/]*%?\s*$/;

/** A negative number with a minus sign for its hyphen. Anything else, such as `rw-r--r--` or `-l`, is as it was. */
export const minus = (text: string): string => NEGATIVE.test(text) ? text.replace('-', '−') : text;

const isTable = (block: unknown): block is Table => typeof block === 'object' && block !== null && (block as { type?: unknown }).type === 'table'
  && Array.isArray((block as Table).columns) && Array.isArray((block as Table).rows);
const cells = (row: readonly string[]): readonly string[] => row.some(cell => typeof cell === 'string' && minus(cell) !== cell) ? row.map(cell => typeof cell === 'string' ? minus(cell) : cell) : row;

function table(block: Table): Table {
  const columns = cells(block.columns), rows = block.rows.map(cells);
  return columns === block.columns && rows.every((row, r) => row === block.rows[r]) ? block : { ...block, columns, rows };
}

const set = new WeakMap<Blocks, Blocks>();

/**
 * The blocks with the lone negative numbers in the cells of their tables set with a minus sign. The same blocks give
 * the same answer every time, and blocks with nothing to set are themselves, so that a part is still drawn once.
 */
export function typeset<T extends Blocks>(blocks: T): T {
  const known = set.get(blocks);
  if (known) return known as T;
  const next = blocks.map(block => isTable(block) ? table(block) : block);
  const result = next.every((block, b) => block === blocks[b]) ? blocks : next as unknown as T;
  set.set(blocks, result);
  return result;
}
