import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Popover } from './Popover';
import { isKey } from './focus';
import { revealIn } from './reveal';
import { classes } from './state';
import { text, t } from '../text/catalogue';
import { codePoint, symbolCategoryNames, symbolsIn, type Glyph, type SymbolCategory } from '../text/symbols';
import './SymbolPicker.css';

const CATEGORIES = Object.keys(symbolCategoryNames) as SymbolCategory[];

/** Keep the button and the entire picker in the pane, including when the timer notice or a resize takes space. */
function placePicker(root: HTMLElement, anchor: HTMLElement, grid: HTMLElement) {
  const popup = root.querySelector<HTMLElement>('.Popover')!;
  const pane = anchor.closest<HTMLElement>('.SplitPanes__scroll');
  // Below the 960 × 540 floor the frame can shrink while the pane keeps its size (DEC-02).
  const frame = anchor.closest<HTMLElement>('.ExamFrame') ?? document.documentElement;
  const place = () => {
    const origin = root.getBoundingClientRect(), button = anchor.getBoundingClientRect();
    const start = pane ? pane.getBoundingClientRect().left + pane.clientLeft : 0;
    const width = Math.min((pane ?? frame).clientWidth, frame.clientWidth);
    const height = Math.min((pane ?? frame).clientHeight, frame.clientHeight);
    const inset = 8;
    root.style.setProperty('--picker-height', `${height - button.height - 2 * inset}px`);
    popup.style.maxWidth = `${width - 2 * inset}px`;
    const left = Math.max(start + inset, Math.min(button.left, start + width - inset - popup.offsetWidth));
    popup.style.left = `${left - origin.left}px`;
    popup.style.setProperty('--picker-caret', `${button.left + button.width / 2 - left}px`);
    popup.style.marginTop = `${button.bottom - origin.top}px`;
    popup.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const focused = document.activeElement;
    if (focused && grid.contains(focused)) revealIn(grid, focused.getBoundingClientRect());
  };
  place();
  const observer = new ResizeObserver(place);
  observer.observe(frame);
  if (pane) observer.observe(pane);
  return () => observer.disconnect();
}

/**
 * The special-character popover (UI-FRQ-08): a category dropdown, a grid of glyphs and a footer naming the pointed-at
 * or focused glyph with its code point. Arrow keys, Home and End move in the grid; Enter, Space or a click chooses
 * (`onChoose`), Escape dismisses without inserting (DEC-62). Tab moves between the dropdown and the grid.
 */
export function SymbolPicker({ anchor, onChoose, onDismiss }: {
  anchor: HTMLElement; onChoose: (char: string) => void; onDismiss: () => void;
}) {
  const [category, setCategory] = useState<SymbolCategory>('all');
  const [active, setActive] = useState(0);
  const [pointed, setPointed] = useState<Glyph | null>(null);
  const [gridFocused, setGridFocused] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  const grid = useRef<HTMLDivElement>(null);
  const select = useRef<HTMLSelectElement>(null);
  const glyphs = symbolsIn(category);
  const focusCell = (index: number) => {
    const at = Math.max(0, Math.min(glyphs.length - 1, index));
    setPointed(null);
    setActive(at);
    grid.current?.querySelectorAll<HTMLButtonElement>('.SymbolPicker__glyph')[at]?.focus();
  };
  useLayoutEffect(() => placePicker(root.current!, anchor, grid.current!), [anchor]);

  const onGridKey = (event: KeyboardEvent) => {
    // auto-fill resolves to one track per visible column, including after a pane resize.
    const columns = getComputedStyle(grid.current!).gridTemplateColumns.split(' ').length;
    const moves: Record<string, number> = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: columns, ArrowUp: -columns };
    const step = moves[event.key] ?? moves[event.code];
    if (step !== undefined) { event.preventDefault(); focusCell(active + step); }
    else if (isKey(event, 'Home')) { event.preventDefault(); focusCell(event.ctrlKey ? 0 : active - (active % columns)); }
    else if (isKey(event, 'End')) { event.preventDefault(); focusCell(event.ctrlKey ? glyphs.length - 1 : active - (active % columns) + columns - 1); }
  };
  const onKeyDown = (event: KeyboardEvent) => {
    if (!isKey(event, 'Tab')) return;
    event.preventDefault();
    if (document.activeElement === select.current) focusCell(active);
    else select.current?.focus();
  };
  // WebKit sends a zero-motion mouse event when the picker opens or keyboard focus scrolls the
  // grid under a stationary pointer. Keep the footer on the focused glyph until the mouse moves.
  const point = (event: PointerEvent, glyph: Glyph) => {
    if (event.pointerType === 'mouse' && event.movementX === 0 && event.movementY === 0) return;
    setPointed(glyph);
  };
  const shown = pointed ?? (gridFocused ? glyphs[active] : null);
  return <div ref={root} class="SymbolPicker" onKeyDown={onKeyDown}>
    <Popover placement="below" label={text.symbolsTitle} onDismiss={onDismiss}>
      <div class="SymbolPicker__head">
        <span class="SymbolPicker__title">{text.symbolsTitle}</span>
        <label class="SymbolPicker__category">
          <span class="SymbolPicker__categoryLabel">{text.symbolsCategory}</span>
          <select ref={select} class="SymbolPicker__select" value={category}
            onChange={event => { setCategory((event.currentTarget as HTMLSelectElement).value as SymbolCategory); setActive(0); setPointed(null); }}>
            {CATEGORIES.map(id => <option key={id} value={id}>{symbolCategoryNames[id]}</option>)}
          </select>
        </label>
      </div>
      <div ref={grid} class="SymbolPicker__grid" role="group" aria-label={t('symbolsGrid', { category: symbolCategoryNames[category] })}
        onKeyDown={onGridKey} onPointerLeave={() => setPointed(null)} onFocusOut={() => setGridFocused(false)}>
        {glyphs.map((glyph, index) => <button key={glyph.char} type="button" data-autofocus={index === 0 ? '' : undefined} tabIndex={index === active ? 0 : -1}
          class={classes('SymbolPicker__glyph', shown?.char === glyph.char && 'is-pointed')} aria-label={glyph.name}
          data-code={codePoint(glyph.char)} aria-description={codePoint(glyph.char)}
          onPointerMove={event => point(event, glyph)}
          onFocus={() => { setActive(index); setGridFocused(true); setPointed(null); }}
          onClick={() => onChoose(glyph.char)}>
          <span aria-hidden="true">{glyph.char}</span>
        </button>)}
      </div>
      <p class="SymbolPicker__footer" role="status" aria-atomic="true">
        {shown ? <>
          <span class="SymbolPicker__name">{shown.name}</span>
          <span class="SymbolPicker__code">{codePoint(shown.char)}</span>
        </> : <span class="SymbolPicker__hint">{text.symbolsHint}</span>}
      </p>
    </Popover>
  </div>;
}
