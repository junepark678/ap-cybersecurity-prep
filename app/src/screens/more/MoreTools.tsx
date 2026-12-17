import type { ComponentChildren, RefObject } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Checkbox, Dialog, EDITOR_SCOPE_ATTRIBUTE, Menu, Pill, type MenuItem } from '../../components';
import { t, text } from '../../text/catalogue';
import { useDispatch, useEngineState } from '../../shell/hooks';
import { SHORTCUTS, TAKEN, platformOf, takenFallback } from './keymap';
import { FONT_NOTICES, PACKAGE_NOTICES } from './licences';
import { screenOf } from './phase';
import './More.css';

/** The views the More rows open (UI-MORE-02): Help, Shortcuts and Assistive Technology, then two confirmations. */
/** The dialogs' names for the shell's key dispatcher: their own shortcut closes them (DEC-17). */
export const KEY_SCOPES = { help: 'help', shortcuts: 'shortcuts' } as const;

export type MoreView = 'help' | 'shortcuts' | 'assistive' | 'unscheduledBreak' | 'exit';

// DEC-17: the editor keeps its own selection and restores it on focus. Adding a DOM range
// inside contenteditable would take focus back from the button that opened the dialog.
function readingRange(): Range | null {
  const selection = document.getSelection();
  if (!selection?.rangeCount || selection.isCollapsed) return null;
  const range = selection.getRangeAt(0);
  for (const node of [range.startContainer, range.endContainer]) {
    // The workspace can already be inert under the parts menu.
    if ((node instanceof Element ? node : node.parentElement)?.closest(`[${EDITOR_SCOPE_ATTRIBUTE}]`)) return null;
  }
  return range.cloneRange();
}

export interface MoreTools {
  /** Whether the dropdown is open; the frame draws the More button's underline from it (UI-MORE-01, UI-MORE-03). */
  open: boolean;
  view: MoreView | null;
  /** The More button's handler: opens the menu, or closes it when it is open. */
  toggle(): void;
  /** Closes the menu and any view without acting, for the shell to call when another panel opens (DEC-14). */
  close(): void;
  /**
   * Help or Shortcuts by their shortcut (UI-KEY-13, DEC-17): opens the view over whatever is showing, or closes it when
   * that same view is open. The view returns focus to the control that had it, and the selection is kept.
   */
  show(view: 'help' | 'shortcuts'): void;
  /** The More button, which every dismissal returns focus to (DEC-16, DEC-17, DEC-27, DEC-28). */
  moreRef: RefObject<HTMLButtonElement | null>;
  /** The frame's More menu slot. */
  menu: ComponentChildren;
  /** The frame's overlay slot: the open view or confirmation. */
  overlay: ComponentChildren;
}

/**
 * Everything behind the header's More control (#86). The dropdown opens under the button (UI-MORE-03), its five rows
 * (UI-MORE-02, DEC-16) take Up, Down, Home and End, and Escape, Tab, focus leaving it or a press outside it closes it.
 * Help, Shortcuts and Assistive Technology open scrollable views (DEC-17); Unscheduled Break and Exit the Exam open
 * confirmations whose confirm button waits for a fresh acknowledgment (DEC-27, DEC-28) and then send the command to
 * the engine. A change of screen, such as a deadline passing, closes the menu and every view (DEC-24, "expiry wins").
 * `onOpen` lets the shell close Directions, the navigator or the annotation sheet first (DEC-14).
 */
export function useMoreTools({ onOpen }: { onOpen?: () => void } = {}): MoreTools {
  const dispatch = useDispatch();
  const { screen, untimed, lineReader } = useEngineState(state => ({
    screen: screenOf(state.phase),
    untimed: state.attempt?.options.timing === 'untimed',
    lineReader: state.attempt?.prefs.lineReader ?? false,
  }));
  const [open, setOpen] = useState(false);
  const [view, setView] = useState<MoreView | null>(null);
  const moreRef = useRef<HTMLButtonElement>(null);
  const menuRoot = useRef<HTMLDivElement>(null);
  const focusMore = () => moreRef.current?.focus({ preventScroll: true });
  const savedRange = useRef<Range | null>(null);
  // Capture before a pointer press can clear the question selection.
  useEffect(() => {
    const remember = (event: PointerEvent | KeyboardEvent) => {
      if (!moreRef.current?.contains(event.target as Node)) return;
      savedRange.current = readingRange();
    };
    document.addEventListener('pointerdown', remember, true);
    document.addEventListener('keydown', remember, true);
    return () => {
      document.removeEventListener('pointerdown', remember, true);
      document.removeEventListener('keydown', remember, true);
    };
  }, []);

  // Expiry and confirmed moves change the screen: whatever was open closes. Coming back from the break restores the
  // screen beneath with focus on More, where the break was started (DEC-27).
  const seen = useRef(screen);
  useEffect(() => {
    if (seen.current === screen) return;
    const from = seen.current;
    seen.current = screen;
    setOpen(false);
    setView(null);
    if (from.startsWith('unscheduledBreak:') && /^(question|review):/.test(screen)) focusMore();
  }, [screen]);

  // A press anywhere outside the menu and its button closes it, and so does focus landing anywhere else; the press
  // itself goes on to its target.
  useEffect(() => {
    if (!open) return undefined;
    const outside = (event: Event) => {
      const target = event.target as Node | null;
      if (target && (menuRoot.current?.contains(target) || moreRef.current?.contains(target))) return;
      setOpen(false);
    };
    document.addEventListener('pointerdown', outside, true);
    document.addEventListener('focusin', outside, true);
    return () => {
      document.removeEventListener('pointerdown', outside, true);
      document.removeEventListener('focusin', outside, true);
    };
  }, [open]);

  const dismissMenu = () => { setOpen(false); focusMore(); };
  // Focus goes to More before the view opens, so the dialog takes More as the control to return to (DEC-17).
  const choose = (next: MoreView) => () => { focusMore(); setOpen(false); setView(next); };
  const restoreRange = useRef<Range | null>(null);
  const closeView = () => {
    if (view === 'help' || view === 'shortcuts') restoreRange.current = savedRange.current;
    savedRange.current = null;
    setView(null);
  };
  useLayoutEffect(() => {
    const range = restoreRange.current;
    if (view || !range) return;
    restoreRange.current = null;
    // WebKit discards a selection applied while the question is still inert.
    queueMicrotask(() => {
      if (range.collapsed || !range.commonAncestorContainer.isConnected) return;
      const selection = document.getSelection();
      selection?.removeAllRanges();
      selection?.addRange(range);
    });
  }, [view]);

  const rows: MenuItem[] = [
    { id: 'help', icon: 'help', label: text.moreHelp, onSelect: choose('help') },
    { id: 'shortcuts', icon: 'keyboard', label: text.moreShortcuts, onSelect: choose('shortcuts') },
    { id: 'assistive', icon: 'accessibility', label: text.moreAssistive, onSelect: choose('assistive') },
    { id: 'unscheduled-break', icon: 'break', label: text.moreUnscheduledBreak, onSelect: choose('unscheduledBreak') },
    { id: 'exit', icon: 'exit', label: text.moreExit, onSelect: choose('exit') },
  ];
  const menu = open ? <div ref={menuRoot} class="MoreMenu">
    <Menu items={rows} label={text.moreMenu} onDismiss={dismissMenu} autoFocus />
  </div> : null;

  let overlay: ComponentChildren = null;
  if (view === 'help') overlay = <HelpDialog onClose={closeView} />;
  else if (view === 'shortcuts') overlay = <Dialog scrollable class="MoreView" keyScope={KEY_SCOPES.shortcuts} title={text.shortcutsTitle} closeLabel={text.close} onClose={closeView}><ShortcutsBody /></Dialog>;
  else if (view === 'assistive') overlay = <Dialog class="MoreView" title={text.assistiveTitle} closeLabel={text.close} onClose={closeView}>
    <AssistiveBody lineReader={lineReader} onLineReader={value => { dispatch({ type: 'setPref', key: 'lineReader', value }); }} />
  </Dialog>;
  else if (view === 'unscheduledBreak') overlay = <Confirm variant="break" title={untimed ? text.ubkTitleUntimed : text.ubkTitle}
    acknowledge={untimed ? text.ubkAcknowledgeUntimed : text.ubkAcknowledge} confirmLabel={text.ubkConfirm}
    after={<p>{text.ubkDevice}</p>} onCancel={closeView}
    onConfirm={() => { setView(null); dispatch({ type: 'startUnscheduledBreak', confirmed: true }); }} />;
  else if (view === 'exit') overlay = <Confirm variant="exit" title={text.exitTitle}
    acknowledge={untimed ? text.exitAcknowledgeUntimed : text.exitAcknowledge} confirmLabel={text.moreExit}
    before={<><p>{text.exitResume}</p><p>{untimed ? text.exitClockUntimed : text.exitClock}</p></>} onCancel={closeView}
    onConfirm={() => { setView(null); dispatch({ type: 'exitToHome', confirmed: true }); }} />;

  return {
    open, view, moreRef, menu, overlay,
    toggle: () => { if (!open) { onOpen?.(); setView(null); } setOpen(!open); },
    close: () => { setOpen(false); setView(null); },
    show: (next) => {
      if (view === next) { closeView(); return; }
      if (menuRoot.current?.contains(document.activeElement)) focusMore();
      onOpen?.();
      // The selection the student had stays theirs (DEC-17), as when More was pressed.
      savedRange.current = readingRange();
      setOpen(false);
      setView(next);
    },
  };
}

/**
 * A confirmation in the dialog pattern (UI-DLG-01, UI-DLG-06): Cancel on the left, the confirm pill on the right,
 * disabled until the acknowledgment is ticked. Each opening starts unticked. The unscheduled-break variant puts the
 * checkbox before its body line (UI-UBK-02); ours otherwise follow the move-on order, body then checkbox (UI-DLG-08).
 */
function Confirm({ variant, title, acknowledge, confirmLabel, before, after, onCancel, onConfirm }: {
  variant: 'break' | 'exit'; title: string; acknowledge: string; confirmLabel: string;
  before?: ComponentChildren; after?: ComponentChildren; onCancel: () => void; onConfirm: () => void;
}) {
  const [checked, setChecked] = useState(false);
  return <Dialog class={`MoreConfirm MoreConfirm--${variant}`} title={title} closeLabel={text.close} onClose={onCancel}
    actions={<>
      <Pill variant="secondary" size="nav" onClick={onCancel}>{text.cancel}</Pill>
      <Pill variant="primary" size="nav" disabled={!checked} onClick={onConfirm}>{confirmLabel}</Pill>
    </>}>
    {before}
    <Checkbox checked={checked} onChange={setChecked}>{acknowledge}</Checkbox>
    {after}
  </Dialog>;
}

const HELP_SECTIONS = [
  ['helpMovingHeading', 'helpMovingBody'],
  ['helpClockHeading', 'helpClockBody'],
  ['helpToolsHeading', 'helpToolsBody'],
  ['helpLeavingHeading', 'helpLeavingBody'],
] as const;

/** The same guide and licences open from More and the completion strip (DEC-17, DEC-31). */
export function HelpDialog({ onClose, finished = false }: { onClose: () => void; finished?: boolean }) {
  return <Dialog scrollable class="MoreView" keyScope={KEY_SCOPES.help} title={text.helpTitle} closeLabel={text.close} onClose={onClose}>
    <HelpBody finished={finished} />
  </Dialog>;
}

function HelpBody({ finished }: { finished: boolean }) {
  return <div class="MoreHelp">
    <p>{finished ? text.helpFinished : text.helpIntro}</p>
    {HELP_SECTIONS.map(([heading, body]) => <section key={heading}>
      <h3>{text[heading]}</h3>
      <p>{text[body]}</p>
    </section>)}
    <section class="MoreHelp__licences">
      <h3>{text.helpLicencesHeading}</h3>
      <p>{text.helpLicencesBody}</p>
      <ul>{[...Object.values(PACKAGE_NOTICES), ...Object.values(FONT_NOTICES)].map(key => <li key={key}>{text[key]}</li>)}</ul>
      <details>
        <summary tabIndex={0}>{text.helpNoticesSummary}</summary>
        <pre>{text.helpNoticesText}</pre>
      </details>
    </section>
  </div>;
}

/** The column the page's platform reads: the user agent's own report first, as the key dispatcher reads it. */
function shortcutColumn(): 'mac' | 'windows' {
  if (typeof navigator === 'undefined') return 'windows';
  const reported = (navigator as Navigator & { userAgentData?: { platform?: string } }).userAgentData?.platform;
  return platformOf(reported || navigator.platform || navigator.userAgent);
}

/**
 * The keymap for the system in use, each action with its primary chord and its Control + comma fallback (DEC-64),
 * then the chords a system may keep from every app with the way round each (ADR 0002 section 5). Both lists are the
 * generated keymap's, so they match what the dispatcher binds.
 */
function ShortcutsBody() {
  const column = shortcutColumn();
  return <div class="MoreShortcuts">
    <p>{text.shortcutsIntro}</p>
    <table>
      <thead><tr><th>{text.shortcutsAction}</th><th>{text.shortcutsKeys}</th><th>{text.shortcutsFallback}</th></tr></thead>
      <tbody>{SHORTCUTS.map(row => <tr key={row.requirement} data-requirement={row.requirement}>
        <th>{text[row.label]}</th>
        <td><kbd>{row[column]}</kbd></td>
        <td>{row.fallback === null ? text.shortcutsNoFallback : <kbd>{row.fallback}</kbd>}</td>
      </tr>)}</tbody>
    </table>
    <section class="MoreShortcuts__taken" aria-labelledby="more-shortcuts-taken">
      <h3 id="more-shortcuts-taken">{text.shortcutsTakenHeading}</h3>
      <p>{text.shortcutsTakenIntro}</p>
      <ul>{TAKEN.map(item => <li key={`${item.system}-${item.chord}`} data-system={item.system} data-chord={item.chord}>
        {t(item.note, { chord: item.chord, fallback: takenFallback(item, text.shortcutsOr) })}
      </li>)}</ul>
    </section>
  </div>;
}

/** DEC-16: the accommodations sentence, the Line Reader switch (drawn by the line reader's own issue) and zoom keys. */
function AssistiveBody({ lineReader, onLineReader }: { lineReader: boolean; onLineReader: (on: boolean) => void }) {
  return <div class="MoreAssistive">
    <p>{text.assistiveUnavailable}</p>
    <Checkbox checked={lineReader} onChange={onLineReader}>{text.assistiveLineReader}</Checkbox>
    <p class="MoreAssistive__hint">{text.assistiveLineReaderHint}</p>
    <p>{text.assistiveZoom}</p>
  </div>;
}
