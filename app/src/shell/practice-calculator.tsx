import type { ComponentChildren } from 'preact';
import { useEffect, useRef, useState } from 'preact/hooks';
import { CalculatorPanel } from '../calculator/ui';
import { CALCULATOR_KEY, QuestionTool } from '../screens/trainer';
import { practiceStore } from './practice-store';

type Held = Pick<Storage, 'getItem' | 'setItem'>;
export { practiceStore };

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
