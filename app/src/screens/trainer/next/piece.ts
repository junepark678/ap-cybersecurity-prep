import type { Piece } from '../../../trainer/next-up';
import type { TrainerSheet } from '../../../trainer/types';

/** About what one screen of a phone holds, in letters, with every step shown. Each step takes room of its own. */
const MOST = 600, STEP = 40;

const letters = (value: unknown): number => typeof value === 'string' ? value.length
  : typeof value === 'object' && value ? Object.entries(value).reduce((sum, [key, part]) => sum + (key === 'type' || key === 'level' ? 0 : letters(part)), 0) : 0;

const room = (example: TrainerSheet['worked'][number]) => letters(example) + STEP * example.steps.length;

/**
 * What of a sheet is read between two questions: the key idea, or the shortest easy example. An example that takes more
 * than a screen is left to the sheet, and the key idea stands in for it.
 */
export function shortest({ key_idea: idea, worked, more }: TrainerSheet, kind: Piece['kind']): { idea: TrainerSheet['key_idea'] } | { example: TrainerSheet['worked'][number] } {
  const [example] = [...worked, ...(more ?? []).filter(({ level }) => level === 'easy')].sort((a, b) => room(a) - room(b));
  return kind === 'example' && room(example) <= MOST ? { example } : { idea };
}
