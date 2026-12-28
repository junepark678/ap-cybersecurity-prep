import { useEffect, useRef } from 'preact/hooks';

const shown = (element: Element): boolean => element.isConnected && element.getClientRects().length > 0;

/**
 * The net under the focus (#720 N1). A button that goes while it has the focus (a chip that was pressed, a choice of
 * a menu, the end of a slider once it is typed) leaves the focus on the page, and the next key is then the page's:
 * beside a practice question it answers the question. So when what had the focus inside `root` is gone and nothing
 * else has taken it, `restore` puts it back. A focus that the person took elsewhere stays where it is.
 */
export function useFocusNet(root: { readonly current: HTMLElement | null }, restore: () => void): void {
  const latest = useRef(restore);
  latest.current = restore;
  useEffect(() => {
    const element = root.current;
    if (!element || typeof MutationObserver !== 'function') return;
    /** What has the focus inside, as far as is known. */
    let held: Element | null = element.contains(document.activeElement) ? document.activeElement : null;
    let frame = 0;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const check = () => {
      if (!held) return;
      const active = document.activeElement;
      if (active && active !== document.body && active !== document.documentElement) {
        held = element.contains(active) ? active : null;
        return;
      }
      // Nothing has the focus. If what had it is still there, it was given up; if the calculator is not seen, there is nothing to do.
      const gone = !shown(held);
      held = null;
      if (gone && shown(element)) latest.current();
    };
    // A removal is seen at once; a button that is only hidden loses the focus with the next frame.
    const changed = () => {
      check();
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(check);
    };
    const focusIn = (event: FocusEvent) => { held = event.target as Element; };
    // Some engines say that the focus left as the element goes: by the next task it is known which it was.
    const focusOut = () => { clearTimeout(timer); timer = setTimeout(check, 0); };
    // A press outside the calculator takes the focus away on purpose.
    const pressed = (event: PointerEvent) => { if (!(event.target instanceof Node && element.contains(event.target))) held = null; };
    const observer = new MutationObserver(changed);
    observer.observe(element, { childList: true, subtree: true });
    element.addEventListener('focusin', focusIn);
    element.addEventListener('focusout', focusOut);
    document.addEventListener('pointerdown', pressed, true);
    return () => {
      observer.disconnect();
      cancelAnimationFrame(frame);
      clearTimeout(timer);
      element.removeEventListener('focusin', focusIn);
      element.removeEventListener('focusout', focusOut);
      document.removeEventListener('pointerdown', pressed, true);
    };
  }, []);
}
