import { render, type ComponentChild } from 'preact';
import { useEffect, useRef } from 'preact/hooks';

/** The document's title while the grading copy prints. The desktop shell names the PDF by it (app/src-tauri/src/print.rs). */
export const GRADING_PRINT = 'practice-grading';

/** WebKitGTK passes a new title on from a later task. By now it has, so the shell reads it when the print begins. */
const TITLE_MS = 50;

/** Room kept beside a formula drawn smaller, for the punctuation that stays on its line. */
const PUNCTUATION = 12;

/** On screen a formula wider than its line scrolls. Paper cannot, so there it is drawn as much smaller as it has to be. */
function fitFormulas(copy: HTMLElement) {
  for (const formula of copy.querySelectorAll<MathMLElement>('math')) {
    // The wrapper of an inline formula is no line: beside attached punctuation it is a flex item, as wide as the formula.
    let line = (formula.closest('.Math__inline') ?? formula).parentElement!;
    while (/^(inline|contents)/.test(getComputedStyle(line).display)) line = line.parentElement!;
    const { paddingLeft, paddingRight } = getComputedStyle(line);
    const room = line.clientWidth - parseFloat(paddingLeft) - parseFloat(paddingRight);
    const { width } = formula.getBoundingClientRect();
    if (width > room) formula.style.fontSize = `${parseFloat(getComputedStyle(formula).fontSize) * (room - PUNCTUATION) / width}px`;
  }
}

/** Every face the copy uses has loaded, every figure is drawn or has failed and shows its description, and it all fits. */
async function drawn(copy: HTMLElement) {
  void copy.offsetHeight; // Lay it out, which is what asks for its faces.
  await Promise.allSettled([document.fonts?.ready, ...[...copy.querySelectorAll('img')].map(image => image.decode())]);
  fitFormulas(copy);
}

/**
 * Prints a grading copy. The copy is drawn into an element of its own beside the app, unseen on screen; while that
 * element is there, printing shows it alone (GradingCopy.css). It stays after `window.print()` returns, because
 * WebKitGTK draws the pages only later: the next print, or leaving the results, takes it away. `clear` does so before
 * the summary prints.
 */
export function useGradingPrint() {
  const host = useRef<HTMLElement | null>(null);
  const preparing = useRef(false);
  const clear = () => {
    if (!host.current) return;
    render(null, host.current);
    host.current.remove();
    host.current = null;
  };
  useEffect(() => clear, []);
  const print = async (copy: ComponentChild) => {
    if (preparing.current) return; // A second click before the dialog opens asks for the same print.
    preparing.current = true;
    clear();
    const element = document.createElement('div');
    element.className = 'GradingPrint';
    document.body.append(element);
    host.current = element;
    const title = document.title;
    try {
      render(copy, element);
      await drawn(element);
      document.title = GRADING_PRINT;
      await new Promise(resolve => { setTimeout(resolve, TITLE_MS); });
      if (host.current === element) window.print();
    } finally {
      document.title = title;
      preparing.current = false;
    }
  };
  return { print, clear };
}
