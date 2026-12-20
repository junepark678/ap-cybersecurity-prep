import { useLayoutEffect, useRef } from 'preact/hooks';
import { Popover, TextButton } from '../../components';
import { isKey } from '../../components/focus';
import { t, text } from '../../text/catalogue';
import type { FrameTool } from './model';

const MODES = { scientific: text.calculatorScientific, graphing: text.calculatorGraphing, switchable: text.calculatorSwitchable } as const;

/** The words for a calculator mode the policy allows ("graphing", "scientific or graphing"). */
export const calculatorMode = (mode: Extract<FrameTool, { id: 'calculator' }>['mode']) => MODES[mode];

/** The tool button that opened the panel: the frame draws it beside the panel in the same anchor. */
const openerOf = (element: Element | null) => element?.closest('.PopoverAnchor')?.querySelector<HTMLElement>(':scope > button') ?? null;

/**
 * The panel under a policy tool (#341). The active part's policy decides which tools the header shows (ADR 0003
 * section 5); the tools themselves belong to later issues, so the panel says what the part allows and that the tool
 * is not in this build. It never reaches the network or another app.
 *
 * Focus moves to Close when it opens. Close and Escape dismiss it and return focus to the tool button that opened it;
 * the tool button toggles it. When focus or a press goes anywhere else (Tab past Close, say) it closes and leaves
 * focus where it went, so it never stays open over the question without focus in it.
 */
export function ToolPanel({ tool, section, onClose }: { tool: FrameTool; section: string; onClose: () => void }) {
  const name = tool.id === 'calculator' ? text.toolCalculator : text.toolReference;
  const inner = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  useLayoutEffect(() => {
    const panel = inner.current?.closest<HTMLElement>('.Popover');
    if (!panel) return undefined;
    const opener = openerOf(panel);
    let restore = false;
    const outside = (target: EventTarget | null) => target instanceof Node && !panel.contains(target) && !opener?.contains(target);
    const onFocusIn = (event: FocusEvent) => { if (outside(event.target)) close.current(); };
    const onPress = (event: PointerEvent) => { if (outside(event.target)) close.current(); };
    const onKeyDown = (event: KeyboardEvent) => {
      // Escape inside the panel reaches the popover's own handler first; this one covers focus left on the page.
      if (event.defaultPrevented || !isKey(event, 'Escape') || document.querySelector('[aria-modal="true"]')) return;
      event.preventDefault();
      restore = true;
      close.current();
    };
    document.addEventListener('focusin', onFocusIn);
    window.addEventListener('pointerdown', onPress, true);
    window.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('focusin', onFocusIn);
      window.removeEventListener('pointerdown', onPress, true);
      window.removeEventListener('keydown', onKeyDown);
      // The panel is still in the document here. Focus inside it (Close, Escape) or lost to the page goes back to the
      // tool button; focus the student moved elsewhere stays there.
      const active = document.activeElement;
      if (opener?.isConnected && (restore || !active || active === document.body || panel.contains(active))) opener.focus({ preventScroll: true });
    };
  }, []);
  return <Popover placement="below" class="ToolPanel" label={t('toolPanel', { tool: name, section })} onDismiss={onClose}>
    <div ref={inner}>
      <p class="ToolPanel__text">{tool.id === 'calculator'
        ? t('calculatorAllowed', { section, mode: calculatorMode(tool.mode) }) : t('referenceAllowed', { section })}</p>
      <div class="ToolPanel__actions"><TextButton variant="underlined" onClick={onClose}>{text.close}</TextButton></div>
    </div>
  </Popover>;
}
