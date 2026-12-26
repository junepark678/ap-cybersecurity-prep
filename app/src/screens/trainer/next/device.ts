import type { Note } from '../../../trainer/next-up';

type Held = Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>;
const SWITCH = 'apcy:next-up', TOLD = 'apcy:next-up-told', QUESTION = 'apcy:next-up-question', READ = 'apcy:next-up-read';

/** Whether Next up is on. It belongs to this device: it is in no log and no sync folder. */
export interface NextSwitch {
  on(): boolean;
  set(on: boolean): void;
  /** True once: Next up is on although nobody switched it on here, and that has not been said yet. */
  news(): boolean;
}

/** One text under that name. Where nothing can be kept, it lasts as long as the app is open. */
function kept(storage: Held, name: string): Note {
  let held: string | null | undefined;
  return {
    read() {
      if (held === undefined) try { held = storage.getItem(name); } catch { held = null; }
      return held;
    },
    write(text) {
      if (text === held) return;
      held = text;
      try { if (text === null) storage.removeItem(name); else storage.setItem(name, text); } catch { /* See above. */ }
    },
  };
}

/** `byDefault`: how it stands until the learner moves it. The phone has it on. */
export function nextSwitch(storage: Held, byDefault: boolean): NextSwitch {
  const chosen = kept(storage, SWITCH), told = kept(storage, TOLD);
  const read = () => chosen.read() === null ? byDefault : chosen.read() === 'on';
  return {
    on: read,
    set(on) { chosen.write(on ? 'on' : 'off'); },
    news() {
      if (chosen.read() !== null || !byDefault || told.read() !== null) return false;
      told.write('1');
      return true;
    },
  };
}

/** The question on screen that nothing is written of in the log yet. */
export const questionNote = (storage: Held): Note => kept(storage, QUESTION);
/** The piece on screen that was to be read, and the skills that had theirs. */
export const readNote = (storage: Held): Note => kept(storage, READ);
