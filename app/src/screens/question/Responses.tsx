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

export function TypedPending() {
  return <div class="Response Response--typed" data-kind={TYPED}>
    <p class="Response__hint">{text.typedPending}</p>
  </div>;
}
