import { useEffect, useRef, useState } from 'preact/hooks';
import { Popover } from './Popover';
import { isKey } from './focus';
import { classes } from './state';
import { text, t } from '../text/catalogue';
import { codePoint, symbolCategoryNames, symbolsIn, type Glyph, type SymbolCategory } from '../text/symbols';
import './SymbolPicker.css';

const CATEGORIES = Object.keys(symbolCategoryNames) as SymbolCategory[];
const COLUMNS = 10;

/**
 * The special-character popover (UI-FRQ-08): a category dropdown, a grid of glyphs and a footer naming the pointed-at
 * or focused glyph with its code point. Arrow keys, Home and End move in the grid; Enter, Space or a click chooses
 * (`onChoose`), Escape dismisses without inserting (DEC-62). Tab moves between the dropdown and the grid.
 */
export function SymbolPicker({ onChoose, onDismiss }: { onChoose: (char: string) => void; onDismiss: () => void }) {
  const [category, setCategory] = useState<SymbolCategory>('all');
  const [active, setActive] = useState(0);
  const [pointed, setPointed] = useState<Glyph | null>(null);
  const pointer = useRef<{ x: number; y: number } | null>(null);
  const [gridFocused, setGridFocused] = useState(false);
  const grid = useRef<HTMLDivElement>(null);
  const select = useRef<HTMLSelectElement>(null);
  const glyphs = symbolsIn(category);
  const focusCell = (index: number) => {
    const at = Math.max(0, Math.min(glyphs.length - 1, index));
    setPointed(null);
    setActive(at);
    grid.current?.querySelectorAll<HTMLButtonElement>('.SymbolPicker__glyph')[at]?.focus();
  };
  // Open on the grid, so a glyph is one key away; the Popover itself would focus the dropdown.
  useEffect(() => { focusCell(0); }, []);

  const onGridKey = (event: KeyboardEvent) => {
    const moves: Record<string, number> = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: COLUMNS, ArrowUp: -COLUMNS };
    const step = moves[event.key] ?? moves[event.code];
    if (step !== undefined) { event.preventDefault(); focusCell(active + step); }
    else if (isKey(event, 'Home')) { event.preventDefault(); focusCell(event.ctrlKey ? 0 : active - (active % COLUMNS)); }
    else if (isKey(event, 'End')) { event.preventDefault(); focusCell(event.ctrlKey ? glyphs.length - 1 : active - (active % COLUMNS) + COLUMNS - 1); }
  };
  const onKeyDown = (event: KeyboardEvent) => {
    if (!isKey(event, 'Tab')) return;
    event.preventDefault();
    if (document.activeElement === select.current) focusCell(active);
    else select.current?.focus();
  };
  // WebKit emits pointermove at the same viewport coordinates when focus scrolls the grid.
  const point = (event: PointerEvent, glyph: Glyph) => {
    const { clientX: x, clientY: y } = event;
    if (pointer.current?.x === x && pointer.current.y === y) return;
    pointer.current = { x, y };
    setPointed(glyph);
  };
  const shown = pointed ?? (gridFocused ? glyphs[active] : null);
  return <div class="SymbolPicker" onKeyDown={onKeyDown}>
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
        onKeyDown={onGridKey} onPointerLeave={() => { pointer.current = null; setPointed(null); }} onFocusOut={() => setGridFocused(false)}>
        {glyphs.map((glyph, index) => <button key={glyph.char} type="button" tabIndex={index === active ? 0 : -1}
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
