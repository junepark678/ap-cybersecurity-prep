// Striking a choice out in the Trainer (#714), as the exam does: a choice the learner has ruled out gets a line
// through it and fades, and stays there to read. What is struck is the learner's own note on the open question: it is
// written to no record and goes nowhere, and lasts as long as the app does. The phone has a swipe across
// the choice for it, and a button on each choice (`shell/phone/strike.ts`).
import { useEffect, useState } from 'preact/hooks';

/** Kept on this device, as its other notes are: whether each choice shows its button. */
const MODE = 'apcy:trainer-strikeout';
const watching = new Set<() => void>();
/** Where the device keeps nothing, it holds for as long as the app is open. */
let unkept = false;

export const strikeMode = {
  on(): boolean { try { return localStorage.getItem(MODE) === 'on'; } catch { return unkept; } },
  set(on: boolean): void {
    unkept = on;
    try { if (on) localStorage.setItem(MODE, 'on'); else localStorage.removeItem(MODE); } catch { /* It lasts as long as the app is open. */ }
    for (const told of watching) told();
  },
};

/** Whether Strikeout is on, also after it was changed from the menu. */
export function useStrikeMode(): boolean {
  const [on, setOn] = useState(strikeMode.on);
  useEffect(() => {
    const told = () => setOn(strikeMode.on());
    watching.add(told);
    told();
    return () => { watching.delete(told); };
  }, []);
  return on;
}

/** What is struck in the questions that were last on the page: one stays open under a sheet, or under another set. */
const KEPT = 8;
const open = new Map<string, readonly string[]>();
const NONE: readonly string[] = [];

export const strikes = {
  of: (question: string): readonly string[] => open.get(question) ?? NONE,
  keep(question: string, struck: readonly string[]): void {
    open.delete(question);
    if (struck.length) open.set(question, struck);
    for (const old of open.keys()) { if (open.size <= KEPT) break; open.delete(old); }
  },
};

/** The answer that is chosen and the choices that are struck. */
export interface Marks { selected: string | null; struck: readonly string[] }

/** Choosing a struck choice brings it back and chooses it: the exam's rule (`selectOption` in engine/commands.ts). */
export const afterChoice = ({ struck }: Marks, option: string): Marks => ({ selected: option, struck: struck.filter(id => id !== option) });

/** Striking the chosen choice takes the choice back: the exam's rule (`setEliminated` in engine/commands.ts). */
export function afterStrike({ selected, struck }: Marks, option: string, on: boolean): Marks {
  const others = struck.filter(id => id !== option);
  return on ? { selected: selected === option ? null : selected, struck: [...others, option] } : { selected, struck: others };
}
