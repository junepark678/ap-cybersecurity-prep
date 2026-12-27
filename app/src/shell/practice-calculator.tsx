import type { ComponentChildren } from 'preact';
import { useEffect, useRef, useState } from 'preact/hooks';
import { CalculatorPanel, CalculatorStore, type CalculatorState } from '../calculator/ui';
import { CALCULATOR_KEY, QuestionTool } from '../screens/trainer';

type Held = Pick<Storage, 'getItem' | 'setItem'>;
const KEY = 'apcy:calculator';

/**
 * The calculator of the practice questions (#719): one for every question, graphing. What is typed stays for the next
 * question and after a restart, on this device only: it is in no log, no sync folder and no report.
 */
export function practiceStore(storage: Held): CalculatorStore {
  let stored: unknown;
  try { stored = JSON.parse(storage.getItem(KEY) ?? 'null') ?? undefined; } catch { stored = undefined; }
  return new CalculatorStore({
    stored, modes: ['graphing'],
    onChange(state: CalculatorState) { try { storage.setItem(KEY, JSON.stringify(state)); } catch { /* It then lasts as long as the app is open. */ } }
  });
}

/**
 * Gives the question pages below it the calculator. Closing it puts the focus back where it was. While the focus is in
 * it, Tab goes round inside it and no key answers the question: Escape, or the calculator's key on one of its buttons,
 * leaves it.
 */
export function PracticeCalculator({ storage, children }: { storage: Held; children: ComponentChildren }) {
  const [store] = useState(() => practiceStore(storage));
  const [open, setOpen] = useState(false);
  // The caret goes into it when the learner opens it, and not when it comes back beside a later question.
  const [opening, setOpening] = useState(false);
  useEffect(() => { if (opening) setOpening(false); }, [opening]);
  const button = useRef<HTMLButtonElement>(null);
  const before = useRef<Element | null>(null);
  const close = () => {
    setOpen(false);
    const back = before.current instanceof HTMLElement && before.current.isConnected && before.current !== document.body ? before.current : button.current;
    back?.focus({ preventScroll: true });
  };
  const toggle = () => {
    if (open) { close(); return; }
    before.current = document.activeElement;
    setOpening(true);
    setOpen(true);
  };
  return <QuestionTool.Provider value={{ open, toggle, buttonRef: button, panel: open ? <CalculatorPanel store={store} onClose={close} autoFocus={opening} contained ownKey={CALCULATOR_KEY} /> : null }}>
    {children}
  </QuestionTool.Provider>;
}
