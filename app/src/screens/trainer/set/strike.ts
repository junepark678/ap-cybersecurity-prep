// Striking a choice out in the Trainer (#714), as the exam does: a choice the learner has ruled out gets a line
// through it and fades, and stays there to read. What is struck is the learner's own note on the open question: it is
// written to no record and goes nowhere, and lasts as long as the app does. The desktop has the exam's buttons and
// keys for it (`Answer.tsx`), the phone a swipe across the choice and the same buttons (`shell/phone/strike.ts`).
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

/** The exam's keys for striking out: the one for the mode, or the one for the choice at a place on the screen. */
export type StrikePress = 'mode' | number;
let taker: { question: string; press: (press: StrikePress) => void } | null = null;
const asking = new Set<() => void>();

/**
 * The way of the exam's keys to the open question. The shell's key dispatcher holds the keymap and its rules, and the
 * Trainer's screens do not reach it: the set screen takes the keys here while a question with choices waits for its
 * answer, and the shell presses them.
 */
export const strikeKeys = {
  /** Takes the keys for a question until the returned function is called. */
  take(question: string, press: (press: StrikePress) => void): () => void {
    const mine = taker = { question, press };
    for (const told of asking) told();
    return () => {
      if (taker !== mine) return;
      taker = null;
      for (const told of asking) told();
    };
  },
  /** The question that has the keys, or null. */
  question: (): string | null => taker?.question ?? null,
  press(press: StrikePress): void { taker?.press(press); },
};

/** The question that has the keys for striking out, or null. */
export function useStrikeKeys(): string | null {
  const [question, setQuestion] = useState(strikeKeys.question);
  useEffect(() => {
    const told = () => setQuestion(strikeKeys.question());
    asking.add(told);
    told();
    return () => { asking.delete(told); };
  }, []);
  return question;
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
