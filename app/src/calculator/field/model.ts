import { LIMITS } from '../limits';
import { NO_NAMES, rowNames, type Names } from '../names';
import { caretAt, endOf, rangeOf, rowAt, settled, type Place, type State } from './edit';
import { print } from './print';
import { read } from './read';
import { withLetters, WORDY, type Row, type Spans } from './tree';

/** One field's own state: the tree with its caret, the line it stands for, and the steps that can be undone. */
export class FieldModel {
  state: State;
  /** The line of text as the caller has it, with the places of the tree's parts in it. */
  text: string;
  spans: Spans;
  private past: State[] = [];
  private future: State[] = [];
  /** Letters and digits typed one after the other are one step. */
  private run = false;

  /** What the rows define, and with it what this row does. */
  private given: Names;
  names: Names;

  constructor(text: string, names: Names = NO_NAMES) {
    this.given = names;
    this.names = rowNames(text, names);
    const { row, spans } = read(text, names);
    this.state = caretAt(row, endOf(row));
    this.text = text;
    this.spans = spans;
  }

  /** Another line from outside. The steps before it are gone, since they would bring back something else. */
  replace(text: string): void {
    this.names = rowNames(text, this.given);
    const { row, spans } = read(text, this.given);
    this.state = caretAt(row, endOf(row));
    this.text = text;
    this.spans = spans;
    this.past = [];
    this.future = [];
    this.run = false;
  }

  /** Other names: the line stays, and is read again where it now means something else than is drawn. */
  rename(names: Names): void {
    this.given = names;
    this.names = rowNames(this.text, names);
    const printed = print(this.state.row, names);
    if (printed.text === this.text) { this.spans = printed.spans; return; }
    const now = read(this.text, names);
    if (print(now.row, names).text !== printed.text) this.replace(this.text);
  }

  /** Takes the next state; returns whether the line changed. Text beyond what a row may hold is not taken. */
  take(next: State, typed?: string): boolean {
    if (next.row === this.state.row) {
      this.state = next;
      this.run = false;
      return false;
    }
    next = { ...next, row: withLetters(next.row, this.names) };
    const { text, spans } = print(next.row, this.given);
    if (text.length > LIMITS.maxCharacters && text.length > this.text.length) return false;
    const run = typed !== undefined && WORDY.test(typed) && !next.just;
    if (!this.run || typed === undefined || !WORDY.test(typed)) this.past.push(this.state);
    this.run = run;
    this.future = [];
    return this.set(next, text, spans);
  }

  /** One step back or forth; null when there is none. */
  step(direction: 'undo' | 'redo'): boolean | null {
    const [from, to] = direction === 'undo' ? [this.past, this.future] : [this.future, this.past];
    const next = from.pop();
    if (!next) return null;
    to.push(this.state);
    this.run = false;
    const { text, spans } = print(next.row, this.given);
    return this.set({ row: next.row, head: next.head, anchor: next.anchor }, text, spans);
  }

  private set(next: State, text: string, spans: Spans): boolean {
    const changed = text !== this.text;
    this.state = next;
    this.text = text;
    this.names = rowNames(text, this.given);
    this.spans = spans;
    return changed;
  }

  /** The field is left: groups that closed themselves are closed. */
  leave(): void {
    const row = settled(this.state.row);
    this.run = false;
    if (row === this.state.row) { this.state = caretAt(row, this.state.head); return; }
    this.state = caretAt(row, this.state.head);
    // The atoms are new, so their places are looked up again; the line is the same unless it was only opened.
    const printed = print(row, this.given);
    if (printed.text === this.text) this.spans = printed.spans;
    else this.spans = read(this.text, this.given).spans;
  }

  /** The selection as text for the clipboard. */
  selected(): string {
    const { path, from, to } = rangeOf(this.state);
    return print(rowAt(this.state.row, path).slice(from, to), this.names).text;
  }

  /** The gap at an offset of the line: the outermost one, when several stand there. */
  gapAt(offset: number): Place {
    let best: Place = endOf(this.state.row);
    let least = Infinity;
    const look = (row: Row, path: Place['path']): void => {
      const start = this.spans.get(row)?.start ?? 0;
      for (let at = 0; at <= row.length; at += 1) {
        const place = at ? this.spans.get(row[at - 1]!)?.end ?? start : row[0] ? this.spans.get(row[0])?.start ?? start : start;
        if (Math.abs(place - offset) < least) { least = Math.abs(place - offset); best = { path, at }; }
      }
      row.forEach((atom, at) => { if (atom.t !== 'char' && atom.t !== 'word') atom.slots.forEach((slot, index) => look(slot, [...path, { at, slot: index }])); });
    };
    look(this.state.row, []);
    return best;
  }
}
