import { useMemo } from 'preact/hooks';
import type { GraphRow } from '../graph';
import type { Names } from '../names';
import type { Angle } from '../types';
import { useEvaluation } from './evaluation';
import { useHeld } from './held';
import type { Look } from './layout';
import { readRows, shownOf, type Shown } from './reading';
import { Result } from './Result';
import { readSheet } from './sheet';
import type { CalculatorState } from './state';

/** One line as a page that is no calculator reads it. */
export interface Line {
  readonly id: string;
  /** What stands at its end: a number, a problem, or nothing. */
  readonly shown: Shown;
  /** It can be drawn: `rows` has it for the graph under the same id. */
  readonly curve: boolean;
}

export interface Lines {
  readonly lines: readonly Line[];
  /** For `GraphSurface`: every line, those that are only numbers hidden. */
  readonly rows: readonly GraphRow[];
  /** For each `MathField`, so that a line reads what another defines. */
  readonly names: Names;
}

/** The id of the line at `index`, counted from 0. */
export const lineId = (index: number): string => `e${index + 1}`;

/**
 * The rows' parts without the workspace (#717), for a paper whose lines are their own: what stands at the end of
 * each line, and what the graph draws of it. The lines are read together, so one uses what another defines. A line has its
 * color by its id: with `ids` it keeps it when a line before it goes.
 */
export function useLines(texts: readonly string[], angle: Angle, ids?: readonly string[]): Lines {
  const key = JSON.stringify([texts, ids]);
  const reading = useMemo(() => {
    const expressions = texts.map((text, index) => ({ id: ids?.[index] ?? lineId(index), text, visible: true }));
    const state: CalculatorState = { v: 1, angle, mode: 'graphing', expressions, viewport: null, tables: [] };
    return { expressions, ...readRows(state, readSheet(state), angle, true) };
  }, [key, angle]);
  const outputs = useHeld(useEvaluation(reading.engine, angle));
  const lines = reading.expressions.map((row): Line => {
    const curve = reading.curves.has(row.id);
    const offered = reading.offers.get(row.id)?.length ? true : false;
    return { id: row.id, curve, shown: shownOf(row, outputs.get(row.id), curve, reading.stated.has(row.id), offered) };
  });
  return { lines, rows: reading.graphRows, names: reading.names };
}

export interface LineValueProps {
  readonly value: number;
  readonly asFraction?: boolean;
  /** A tap on a number that is a simple fraction. */
  readonly onToggle?: () => void;
  readonly look?: Look;
  readonly dark?: boolean;
}

/** The number at the end of a line, drawn as the calculator draws it: ten digits at most, a fraction on a tap. */
export function LineValue({ value, asFraction = false, onToggle = () => {}, look = 'exam', dark = false }: LineValueProps) {
  const theme = dark ? 'dark' : 'light';
  return <span class="WkLine" data-look={look} data-theme={theme}>
    <Result value={value} asFraction={asFraction} onToggle={onToggle} />
  </span>;
}
