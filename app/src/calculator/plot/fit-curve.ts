import { fitText } from '../../text/fit';
import type { FittedModel } from '../fit/fit';
import type { Failure } from '../types';
import type { PlottableFunction } from './compile';

const SPAN = { start: 0, end: 0 };

/** Units of rounding of the terms a fitted curve sums, at x, that its value may be off by: its own evaluation and its fit. */
const FIT_ROUNDING = 16;

export function fitCurve(id: string, fit: FittedModel): PlottableFunction {
  const valueAt = (x: number): number | Failure => {
    const value = fit.predict(x);
    return Number.isFinite(value) ? value : { code: 'overflow', span: SPAN, message: fitText.outsideRange };
  };
  return {
    ok: true, fitted: true, id, label: fitText.curve, text: fitText[fit.model], valueAt,
    *evaluate(x, budget) {
      if (budget.remaining <= 0) return { code: 'budgetExceeded', span: SPAN, message: 'The calculation is too long to finish.' };
      budget.remaining -= 1;
      yield;
      return valueAt(x);
    },
    *definition() { return null; },
    // Its coefficients come out of sums over the rows, so their rounding is a few units of the terms it sums (`size`), and smooth.
    *rounding(x, budget) {
      if (budget.remaining <= 0) return { code: 'budgetExceeded', span: SPAN, message: 'The calculation is too long to finish.' };
      budget.remaining -= 1;
      yield;
      return FIT_ROUNDING * Number.EPSILON * fit.size(x);
    }
  };
}
