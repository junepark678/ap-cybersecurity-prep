import { CalculatorStore } from '../calculator/ui/store';
import type { CalculatorState } from '../calculator/ui/state';

type Held = Pick<Storage, 'getItem' | 'setItem'>;
const KEY = 'apcy:calculator';

/**
 * The calculator of the practice questions (#719): one for every question, graphing. What is typed stays for the next
 * question and after a restart, on this device only: it is in no log, no sync folder and no report. The desktop's
 * panel and the phone's rows (#718) are both over it; the phone keeps one for each program, under a `key` of its own.
 */
export function practiceStore(storage: Held, key = KEY): CalculatorStore {
  let stored: unknown;
  try { stored = JSON.parse(storage.getItem(key) ?? 'null') ?? undefined; } catch { stored = undefined; }
  return new CalculatorStore({
    stored, modes: ['graphing'],
    onChange(state: CalculatorState) { try { storage.setItem(key, JSON.stringify(state)); } catch { /* It then lasts as long as the app is open. */ } }
  });
}
