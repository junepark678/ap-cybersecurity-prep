import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../components';
import { isKey } from '../../components/focus';
import { cellLabel, gridRows, moveInGrid, ROW_LENGTH, type GridCell, type GridGroup, type GridKey } from './model';

const KEYS: GridKey[] = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End'];

export interface QuestionGridProps {
  cells: GridCell[];
  /** The grid's accessible name. */
  label: string;
  /** Draw the open-question marker and underline (the navigator); the review page has no current cell (DEC-45). */
  showCurrent: boolean;
  /** Move focus to the current cell when the grid opens (the navigator popover). */
  autoFocusCurrent?: boolean;
  onChoose: (cell: GridCell) => void;
}

/**
 * The numbered question cells in rows of ten (UI-NAV-07, DEC-42, DEC-43), shared by the navigator and the review card
 * (DEC-45), and Section II's five lettered part buttons in the parts menu and on S9 (DEC-60, #92). Each cell is a button whose look encodes its states without relying on colour: a dashed border when
 * unanswered and a solid fill and border when answered, a corner triangle when marked, and a marker above with an
 * underlined number when it is the open question. The focus ring is separate from all of them (DEC-10).
 *
 * Keyboard: the grid is one Tab stop (a roving tabindex). Arrow keys, Home and End move between cells; Enter or Space
 * opens the focused cell's question.
 */
export function QuestionGrid({ cells, label, showCurrent, autoFocusCurrent = false, onChoose }: QuestionGridProps) {
  const grid = useRef<HTMLDivElement>(null);
  const current = showCurrent ? cells.findIndex(cell => cell.current) : -1;
  const [active, setActive] = useState(Math.max(0, current));
  const focusable = Math.min(active, cells.length - 1);

  // Keep the whole active row in view, including the marker and the outline outside the button.
  useLayoutEffect(() => {
    const box = grid.current;
    const row = box?.querySelector(`[data-index="${focusable}"]`)?.closest('[role="row"]');
    if (!box || !row) return undefined;
    const reveal = () => {
      if (box.scrollHeight <= box.clientHeight) return;
      const [view, line] = [box.getBoundingClientRect(), row.getBoundingClientRect()];
      const edge = view.bottom - Number.parseFloat(getComputedStyle(box).paddingBottom);
      if (line.top < view.top) box.scrollTop -= Math.ceil(view.top - line.top);
      else if (line.bottom > edge) box.scrollTop += Math.ceil(line.bottom - edge);
    };
    reveal();
    const observer = new ResizeObserver(reveal);
    observer.observe(box);
    return () => observer.disconnect();
  }, [focusable]);

  function onKeyDown(event: KeyboardEvent) {
    const key = KEYS.find(name => isKey(event, name));
    if (!key) return;
    event.preventDefault();
    const next = moveInGrid(focusable, cells.length, key, event.ctrlKey || event.metaKey);
    setActive(next);
    grid.current?.querySelector<HTMLElement>(`[data-index="${next}"]`)?.focus();
  }

  return <div ref={grid} class="QuestionGrid" role="grid" aria-label={label} aria-rowcount={Math.ceil(cells.length / ROW_LENGTH)} onKeyDown={onKeyDown}>
    {gridRows(cells).map((row, r) => <div class="QuestionGrid__row" role="row" key={r}>
      {row.map(cell => {
        const here = showCurrent && cell.current;
        return <div class="QuestionGrid__slot" role="gridcell" key={cell.index}>
          {here ? <Icon icon="location" class="QuestionGrid__here" /> : null}
          <button type="button" data-index={cell.index}
            class={['QuestionCell', cell.answered ? 'QuestionCell--answered' : 'QuestionCell--blank', cell.marked && 'QuestionCell--marked', here && 'QuestionCell--current', cell.letter && 'QuestionCell--part', cell.readOnly && 'QuestionCell--readOnly'].filter(Boolean).join(' ')}
            data-part={cell.letter}
            tabIndex={cell.index === focusable ? 0 : -1}
            data-autofocus={autoFocusCurrent && here ? '' : undefined}
            aria-current={here ? 'location' : undefined}
            aria-label={cellLabel(cell, showCurrent)}
            onFocus={() => setActive(cell.index)}
            onClick={() => onChoose(cell)}>
            <span class="QuestionCell__number" aria-hidden="true">{cell.letter ?? cell.number}</span>
            {cell.marked ? <Icon icon="corner-mark" width={8} height={8} class="QuestionCell__mark" /> : null}
          </button>
        </div>;
      })}
    </div>)}
  </div>;
}

/**
 * A plan part's included earlier parts (#341, ADR 0003 section 5): each one's prompts as a read-only grid of its own
 * under the part's grid, titled by that part, so repeated numbers stay apart. A legacy section has none.
 */
export function GridGroups({ groups = [], showCurrent, onChoose }: { groups?: readonly GridGroup[]; showCurrent: boolean; onChoose: (cell: GridCell) => void }) {
  return <>{groups.map(group => <div class="GridGroup" key={group.title}>
    <h4 class="GridGroup__title">{group.title}</h4>
    <QuestionGrid cells={group.cells} label={group.title} showCurrent={showCurrent} onChoose={onChoose} />
  </div>)}</>;
}
