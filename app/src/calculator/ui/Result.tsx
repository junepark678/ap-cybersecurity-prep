import { SIGNS, wt } from '../../text/calculator-workspace';
import { fractionOf, numberText, showNumber, type Fraction } from './numbers';

/** A number as it is drawn: digits, and the power of ten raised. */
export function Digits({ value, digits }: { value: number; digits?: number }) {
  const shown = showNumber(value, digits);
  if (shown.exponent === null) return <span class="WkNumber">{shown.digits}</span>;
  return <span class="WkNumber">{shown.digits}<span class="WkNumber__times">{SIGNS.times}</span>{SIGNS.ten}<sup class="WkNumber__power">{String(shown.exponent).replace('-', SIGNS.minus)}</sup></span>;
}

/** The words a screen reader says for a number. */
export function spoken(value: number, fraction: Fraction | null = null): string {
  if (fraction) {
    const said = wt('over', { top: Math.abs(fraction.top), bottom: fraction.bottom });
    return fraction.top < 0 ? wt('minus', { value: said }) : said;
  }
  const shown = showNumber(value);
  const digits = shown.digits.replace(SIGNS.minus, '');
  const size = shown.exponent === null ? digits : wt('timesTen', { mantissa: digits, exponent: shown.exponent });
  return shown.digits.startsWith(SIGNS.minus) ? wt('minus', { value: size }) : size;
}

function Stacked({ fraction }: { fraction: Fraction }) {
  return <span class="WkFraction">
    {fraction.top < 0 ? <span class="WkFraction__sign">{SIGNS.minus}</span> : null}
    <span class="WkFraction__parts">
      <span class="WkFraction__top">{Math.abs(fraction.top)}</span>
      <span class="WkFraction__bottom">{fraction.bottom}</span>
    </span>
  </span>;
}

export interface ResultProps {
  readonly value: number;
  /** Shown as a fraction, where the number is one. */
  readonly asFraction: boolean;
  readonly onToggle: () => void;
  readonly id?: string;
}

/**
 * The number at the right end of a row. Where it is a simple fraction, a tap changes between the decimal and the
 * fraction; anywhere else it is only read.
 */
export function Result({ value, asFraction, onToggle, id }: ResultProps) {
  const fraction = fractionOf(value);
  const shown = asFraction && fraction ? <Stacked fraction={fraction} /> : <Digits value={value} />;
  const said = wt('result', { value: spoken(value, asFraction ? fraction : null) });
  const body = <><span class="WkResult__equals" aria-hidden="true">{SIGNS.equals}</span>{shown}</>;
  if (!fraction) return <output class="WkResult" id={id} aria-label={said} data-value={numberText(value)}>{body}</output>;
  return <button type="button" class="WkResult WkResult--turns" id={id} data-value={numberText(value)} data-fraction={asFraction ? '' : undefined}
    aria-label={`${said}. ${asFraction ? wt('asDecimal') : wt('asFraction')}`}
    onMouseDown={event => event.preventDefault()} onClick={onToggle}>{body}</button>;
}
