import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { ContentBlock } from '../../content/types';
import type { SectionId } from '../../engine';
import { Pill, Scrim } from '../../components';
import { focusables, isKey } from '../../components/focus';
import { Blocks } from '../../render';
import { t, text } from '../../text/catalogue';
import { directionsScope, isDirectionsChord, shortcutPlatform } from './directions';
import './Directions.css';

const modalOpen = () => Boolean(document.querySelector('[aria-modal="true"]'));

export interface DirectionsPanelProps {
  section: SectionId;
  title: string;
  exam: string;
  blocks: readonly ContentBlock[];
  onClose: () => void;
}

/**
 * The directions panel (UI-DIR-01 to UI-DIR-05, DEC-21). It drops from the Directions toggle into the frame's
 * `directionsPanel` slot: 862 × 593 px, its left edge 38 px from the window, its top just under the header rule, with
 * a pointer toward the toggle. The text area scrolls and takes focus on open, with the ring shown (DEC-10); the yellow
 * Close pill sits under it at the bottom right. While it is open focus stays in the header (the panel lives there and
 * the header stays operable, DEC-21): Tab and Shift+Tab cycle through the header's controls, and focus that lands
 * outside it comes back to the text. Escape and Close call `onClose`; when the panel goes, focus returns to the toggle.
 */
export function DirectionsPanel({ section, title, exam, blocks, onClose }: DirectionsPanelProps) {
  const root = useRef<HTMLDivElement>(null);
  const body = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  useLayoutEffect(() => {
    const panel = root.current!;
    const toggle = panel.parentElement?.querySelector<HTMLElement>(':scope > button') ?? null;
    const scope = panel.closest<HTMLElement>('.ExamFrame__header') ?? panel;
    // The pointer sits over the toggle's centre, wherever the panel's own left edge falls.
    const place = () => {
      if (!toggle) return;
      const [anchor, own] = [toggle.getBoundingClientRect(), panel.getBoundingClientRect()];
      panel.style.setProperty('--directions-caret-x', `${anchor.left + anchor.width / 2 - own.left}px`);
    };
    place();
    if (!modalOpen()) body.current?.focus({ preventScroll: true });
    const onKeyDown = (event: KeyboardEvent) => {
      if (modalOpen()) return;
      if (isKey(event, 'Escape')) { event.preventDefault(); event.stopPropagation(); close.current(); return; }
      if (!isKey(event, 'Tab')) return;
      const items = focusables(scope);
      if (!items.length) return;
      const active = document.activeElement;
      const outside = !scope.contains(active);
      if (event.shiftKey && (outside || active === items[0])) { event.preventDefault(); items[items.length - 1].focus(); }
      else if (!event.shiftKey && (outside || active === items[items.length - 1])) { event.preventDefault(); items[0].focus(); }
    };
    const onFocusIn = (event: FocusEvent) => {
      if (!modalOpen() && !scope.contains(event.target as Node)) body.current?.focus({ preventScroll: true });
    };
    document.addEventListener('keydown', onKeyDown, true);
    document.addEventListener('focusin', onFocusIn);
    window.addEventListener('resize', place);
    return () => {
      document.removeEventListener('keydown', onKeyDown, true);
      document.removeEventListener('focusin', onFocusIn);
      window.removeEventListener('resize', place);
      if (toggle?.isConnected && !modalOpen()) toggle.focus();
    };
  }, []);
  const label = t('directionsPanel', { section: title });
  return <div ref={root} class="DirectionsPanel" role="dialog" aria-label={label} data-section={section}>
    <span class="DirectionsPanel__caret" aria-hidden="true" />
    <div class="DirectionsPanel__inner">
      <div ref={body} class="DirectionsPanel__text" tabIndex={0} role="region" aria-label={t('directionsText', { section: title })}>
        <Blocks blocks={blocks} scope={directionsScope('panel', section)} exam={exam} variant="directions" class="Directions__blocks" />
      </div>
      <div class="DirectionsPanel__actions">
        <Pill variant="attention" size="close" onClick={() => close.current()}>{text.close}</Pill>
      </div>
    </div>
  </div>;
}

/** The dim over the content band and footer while the panel is open (UI-DIR-02). A press closes the panel and is consumed. */
export function DirectionsScrim({ onPress }: { onPress: () => void }) {
  return <Scrim variant="panel" contained onPress={onPress} />;
}

/**
 * The panel's open state for one section of a sitting: closed at the start of each section (DEC-20), toggled by the
 * header control and by its chord (UI-KEY-04), closed by Close, Escape and a scrim press (DEC-21). No chord is
 * handled while a modal dialog is open.
 */
export function useDirections(section: SectionId | null, onToggle?: () => void) {
  const [open, setOpen] = useState(false);
  const toggle = useCallback(() => {
    onToggle?.();
    setOpen(value => !value);
  }, [onToggle]);
  useEffect(() => { setOpen(false); }, [section]);
  useEffect(() => {
    if (!section) return undefined;
    const platform = shortcutPlatform(navigator.platform);
    const onKeyDown = (event: KeyboardEvent) => {
      if (!isDirectionsChord(event, platform) || modalOpen()) return;
      event.preventDefault();
      event.stopPropagation();
      toggle();
    };
    document.addEventListener('keydown', onKeyDown, true);
    return () => document.removeEventListener('keydown', onKeyDown, true);
  }, [section, toggle]);
  return { open: Boolean(section) && open, toggle, close: () => setOpen(false) };
}
