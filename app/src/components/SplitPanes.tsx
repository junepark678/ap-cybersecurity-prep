import type { ComponentChildren, Ref } from 'preact';
import { useRef, useState } from 'preact/hooks';
import { t, text } from '../text/catalogue';
import { classes } from './state';
import { clampRatio, keyRatio, percentOf, pointerRatio, SPLIT_RATIO } from './split';
import './SplitPanes.css';

/** What the split shows; the same for the stateful `SplitPanes` and the stateless `SplitLayout` it draws. */
export interface SplitContent {
  /** The evidence: a Section I stimulus (B1.4) or the Section II sources (B3.4). */
  left: ComponentChildren;
  /** The question pane, or the Section II parts. */
  right: ComponentChildren;
  /**
   * The identity of what each pane scrolls. While a key stays the same the pane's scroll element and everything in
   * it stay mounted, so its scroll offset, selections and anything drawn into its text survive (DEC-40: a set's
   * stimulus between its questions). A new key draws a new scroll element, which opens at the top.
   */
  leftKey: string;
  rightKey: string;
  /** Accessible names of the two scroll regions. */
  leftLabel: string;
  rightLabel: string;
  /** Fixed above the left scroll region, outside it: the Section II tab strip (DEC-55). */
  leftHeader?: ComponentChildren;
  /** A tab strip may label and control the scroll region beneath it. */
  leftTabId?: string;
}

export interface SplitLayoutProps extends SplitContent {
  /** The left share drawn now (0.3 to 0.7). */
  ratio: number;
  dragging?: boolean;
  /** A key on the focused divider (DEC-39). */
  onDividerKeyDown?: (event: KeyboardEvent) => void;
  onDividerPointerDown?: (event: PointerEvent) => void;
  onDividerPointerMove?: (event: PointerEvent) => void;
  onDividerPointerUp?: (event: PointerEvent) => void;
  onDividerDoubleClick?: (event: MouseEvent) => void;
  rootRef?: Ref<HTMLDivElement>;
  dividerRef?: Ref<HTMLDivElement>;
  /** Prefix for the ids that tie the divider to the pane it resizes. */
  id?: string;
}

/** The key a handler reads: by name, or by physical code where an engine reports Unidentified (ADR 0002 section 5). */
const keyName = (event: KeyboardEvent) => (event.key === 'Unidentified' ? event.code : event.key);

/**
 * The split layout as drawn, with no state of its own (DEC-38 to DEC-40): the left pane, the divider and the right
 * pane side by side, filling their container. The panes share the width beside the 16 px divider in the proportion
 * `ratio`, and each scrolls on its own; the container itself never scrolls. The divider is a full-height 2 px rule
 * with a centred grip, inside a 16 px hit area with the column-resize cursor, and it is a focusable separator that
 * reports its range and value.
 */
export function SplitLayout({ left, right, leftKey, rightKey, leftLabel, rightLabel, leftHeader, leftTabId, ratio, dragging = false, id = 'split',
  onDividerKeyDown, onDividerPointerDown, onDividerPointerMove, onDividerPointerUp, onDividerDoubleClick, rootRef, dividerRef }: SplitLayoutProps) {
  const share = clampRatio(ratio);
  const percent = percentOf(share);
  return <div class={classes('SplitPanes', dragging && 'SplitPanes--dragging')} ref={rootRef} data-ratio={percent}
    style={{ gridTemplateColumns: `minmax(0, ${share}fr) var(--divider-hit) minmax(0, ${clampRatio(1 - share)}fr)` }}>
    <div class="SplitPanes__pane SplitPanes__pane--left" id={`${id}-left`}>
      {leftHeader}
      <div key={leftKey} class="SplitPanes__scroll SplitPanes__scroll--left" tabIndex={0}
        id={leftTabId ? `${id}-panel` : undefined} role={leftTabId ? 'tabpanel' : 'region'}
        aria-labelledby={leftTabId} aria-label={leftTabId ? undefined : leftLabel}>{left}</div>
    </div>
    <div class="SplitPanes__divider" ref={dividerRef} role="separator" tabIndex={0} aria-orientation="vertical" aria-controls={`${id}-left`}
      aria-label={text.resizePanes} aria-valuemin={percentOf(SPLIT_RATIO.min)} aria-valuemax={percentOf(SPLIT_RATIO.max)} aria-valuenow={percent}
      aria-valuetext={t('paneShares', { left: percent, right: 100 - percent })}
      onKeyDown={onDividerKeyDown} onPointerDown={onDividerPointerDown} onPointerMove={onDividerPointerMove}
      onPointerUp={onDividerPointerUp} onPointerCancel={onDividerPointerUp} onDblClick={onDividerDoubleClick}>
      <span class="SplitPanes__rule" aria-hidden="true" />
      <span class="SplitPanes__grip" aria-hidden="true" />
    </div>
    <div class="SplitPanes__pane SplitPanes__pane--right">
      <div key={rightKey} class="SplitPanes__scroll SplitPanes__scroll--right" role="region" aria-label={rightLabel} tabIndex={0}>{right}</div>
    </div>
  </div>;
}

export interface SplitPanesProps extends SplitContent {
  /** The stored left share (0.3 to 0.7). */
  ratio: number;
  /**
   * A finished change of the divider: once per key press or double-click, and once when a drag ends. The owner stores
   * it (the engine's `dividerRatio` preference keeps it for the section) and passes it back as `ratio`.
   */
  onRatio: (ratio: number) => void;
  id?: string;
}

/**
 * The split layout with its divider working (DEC-39): a drag moves it live within 30% to 70% and stores the result
 * when the pointer is released; Left and Right move it five points, Home and End reach the limits, and Enter or a
 * double-click resets it to equal halves. Section I item sets (B1.4) and the Section II screen (B3.4) both use it.
 */
export function SplitPanes({ ratio, onRatio, ...content }: SplitPanesProps) {
  const root = useRef<HTMLDivElement>(null);
  const divider = useRef<HTMLDivElement>(null);
  const [live, setLive] = useState<number | null>(null);
  const drag = useRef<{ pointer: number; ratio: number; offset: number } | null>(null);
  const shown = live ?? ratio;
  const follow = (event: PointerEvent) => {
    const box = root.current?.getBoundingClientRect();
    const own = divider.current?.getBoundingClientRect().width ?? 0;
    return box ? pointerRatio(event.clientX - (drag.current?.offset ?? 0), box.left, box.width, own) : shown;
  };
  const finish = (event: PointerEvent) => {
    const current = drag.current;
    if (!current || current.pointer !== event.pointerId) return;
    drag.current = null;
    setLive(null);
    if (current.ratio !== ratio) onRatio(current.ratio);
  };
  return <SplitLayout {...content} ratio={shown} dragging={live !== null} rootRef={root} dividerRef={divider}
    onDividerKeyDown={event => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const next = keyRatio(keyName(event), ratio);
      if (next === null) return;
      event.preventDefault();
      if (next !== ratio) onRatio(next);
    }}
    onDividerPointerDown={event => {
      if (event.button !== 0 || !event.isPrimary) return;
      const target = event.currentTarget as HTMLElement;
      const box = target.getBoundingClientRect();
      target.setPointerCapture(event.pointerId);
      drag.current = { pointer: event.pointerId, ratio, offset: event.clientX - box.left - box.width / 2 };
    }}
    onDividerPointerMove={event => {
      if (drag.current?.pointer !== event.pointerId) return;
      drag.current.ratio = follow(event);
      setLive(drag.current.ratio);
    }}
    onDividerPointerUp={finish}
    onDividerDoubleClick={() => { if (ratio !== SPLIT_RATIO.initial) onRatio(SPLIT_RATIO.initial); }} />;
}
