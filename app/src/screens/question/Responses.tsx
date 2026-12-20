import { Checkbox } from '../../components';
import { t, text } from '../../text/catalogue';

/**
 * Response placeholders for plan items (#341). A numeric answer is kept exactly as typed: its grammar and checking
 * belong to #372, so nothing here parses, rounds or judges it. A paper item takes no typed answer; the student marks
 * it done so review shows it as answered. A typed item names the response box it will open once the form can be sat.
 */

const TEXT = 'text';
const DECIMAL = 'decimal';
const OFF = 'off';
const NUMERIC = 'numeric';
const PAPER = 'paper';
const TYPED = 'typed';

export interface NumericResponseProps {
  /** Unique on the page: the field's id and the prefix of its hint's id. */
  id: string;
  number: number;
  value: string;
  onInput: (value: string) => void;
  /** An earlier part's prompt shown to read (ADR 0003 section 5): the answer shows and cannot change. */
  readOnly?: boolean;
}

export function NumericResponse({ id, number, value, onInput, readOnly = false }: NumericResponseProps) {
  const hint = `${id}--hint`;
  return <div class="Response Response--numeric" data-kind={NUMERIC}>
    <label class="Response__label" for={id}>{t('numericName', { number })}</label>
    <input class="Response__field" id={id} type={TEXT} inputMode={DECIMAL} autoComplete={OFF} spellcheck={false}
      aria-describedby={hint} value={value} readOnly={readOnly}
      onInput={event => onInput((event.currentTarget as HTMLInputElement).value)} />
    <p class="Response__hint" id={hint}>{text.numericHint}</p>
  </div>;
}

export interface PaperResponseProps {
  done: boolean;
  onDone: (done: boolean) => void;
  /**
   * An earlier part's prompt shown to read: the done mark shows and cannot change, and the guidance says so in place
   * of asking for the mark.
   */
  readOnly?: boolean;
}

export function PaperResponse({ done, onDone, readOnly = false }: PaperResponseProps) {
  return <div class="Response Response--paper" data-kind={PAPER} data-readonly={readOnly ? '' : undefined}>
    <p class="Response__lead">{readOnly ? text.paperReadOnlyLead : text.paperLead}</p>
    <p class="Response__hint">{readOnly ? text.paperReadOnlyHint : text.paperHint}</p>
    <Checkbox checked={done} disabled={readOnly} onChange={onDone}>{text.paperDone}</Checkbox>
  </div>;
}

export interface TypedResponseProps {
  /** Unique on the page: the field's id and the prefix of its hint's id. */
  id: string;
  number: number;
  value: string;
  /** The most UTF-16 units the response may hold, named in the hint. */
  limit: number;
  onInput: (value: string) => void;
  /** A paste the host checks before it lands, so one that would pass the limit can be refused whole. */
  onPaste?: (event: ClipboardEvent, field: HTMLTextAreaElement) => void;
  /** An earlier part's prompt shown to read: the response shows and cannot change. */
  readOnly?: boolean;
}

/**
 * A typed plan item's response box (#435): plain text in paragraphs, one per line, kept as the student types it. The
 * plan session (#339) holds the response and its limit; the hint names the limit.
 */
export function TypedResponse({ id, number, value, limit, onInput, onPaste, readOnly = false }: TypedResponseProps) {
  const hint = `${id}--hint`;
  return <div class="Response Response--typed Response--editor" data-kind={TYPED}>
    <label class="Response__label" for={id}>{t('planTypedName', { number })}</label>
    <textarea class="Response__field Response__area" id={id} spellcheck={false} aria-describedby={hint} value={value} readOnly={readOnly}
      onPaste={onPaste ? event => onPaste(event, event.currentTarget as HTMLTextAreaElement) : undefined}
      onInput={event => onInput((event.currentTarget as HTMLTextAreaElement).value)} />
    <p class="Response__hint" id={hint}>{t('planResponseLimit', { limit: limit.toLocaleString('en-US') })}</p>
  </div>;
}

export function TypedPending() {
  return <div class="Response Response--typed" data-kind={TYPED}>
    <p class="Response__hint">{text.typedPending}</p>
  </div>;
}
