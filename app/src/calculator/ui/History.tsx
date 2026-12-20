import { useRef } from 'preact/hooks';
import { Disclosure, TextButton } from '../../components';
import { calculatorText, ct } from '../../text/calculator';
import type { HistoryEntry } from './store';

export interface HistoryProps {
  readonly entries: readonly HistoryEntry[];
  readonly open: boolean;
  readonly idPrefix: string;
  /** False at the row limit: an entry cannot be added as a new expression. */
  readonly canReuse: boolean;
  readonly onToggle: () => void;
  readonly onReuse: (entry: HistoryEntry) => void;
  /** Clears the history and says so. Focus moves to the History disclosure, as Clear history goes with the entries. */
  readonly onClear: () => void;
}

/**
 * The history of committed results, newest first: each Enter in an expression with a result adds its text and
 * result. An entry's button adds its text back as a new expression. History belongs to this calculator for as long
 * as the window keeps it, never to the stored attempt (ADR 0004 section 5 stores source text only).
 */
export function History({ entries, open, idPrefix, canReuse, onToggle, onReuse, onClear }: HistoryProps) {
  const panelId = `${idPrefix}-history`;
  const section = useRef<HTMLElement>(null);
  const clear = () => {
    // Before the button goes, so focus never falls to the page.
    section.current?.querySelector<HTMLButtonElement>('.Disclosure')?.focus();
    onClear();
  };
  return <section class="CalcHistory" ref={section} aria-label={calculatorText.history}>
    <Disclosure open={open} onToggle={onToggle} controls={panelId} label={entries.length === 1 ? calculatorText.historyCountOne : ct('historyCount', { count: entries.length })}>
      {calculatorText.history}
      <span class="CalcHistory__count" aria-hidden="true">{entries.length}</span>
    </Disclosure>
    <div class="CalcHistory__panel" id={panelId} hidden={!open}>
      {entries.length
        ? <ul class="CalcHistory__list">{entries.map(entry => <li key={entry.key}>
          <button type="button" class="CalcHistory__entry" aria-label={ct('historyReuse', { text: entry.text, result: entry.result })}
            aria-disabled={canReuse ? undefined : 'true'} onClick={() => { if (canReuse) onReuse(entry); }}>
            <code class="CalcHistory__text">{entry.text}</code>
            <span class="CalcHistory__result">{entry.result}</span>
          </button>
        </li>)}</ul>
        : <p class="CalcHistory__empty">{calculatorText.historyEmpty}</p>}
      <div class="CalcHistory__foot">
        <p class="CalcHistory__note">{calculatorText.historyNote}</p>
        {entries.length ? <TextButton variant="link" onClick={clear}>{calculatorText.historyClear}</TextButton> : null}
      </div>
    </div>
  </section>;
}
