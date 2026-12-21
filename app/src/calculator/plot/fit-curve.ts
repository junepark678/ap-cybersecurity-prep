import { fitText } from '../../text/fit';
import type { FittedModel } from '../fit/fit';
import type { Failure } from '../types';
import type { PlottableFunction } from './compile';

const SPAN = { start: 0, end: 0 };

export function fitCurve(id: string, fit: FittedModel): PlottableFunction {
  const valueAt = (x: number): number | Failure => {
    const value = fit.predict(x);
    return Number.isFinite(value) ? value : { code: 'overflow', span: SPAN, message: fitText.outsideRange };
  };
  return {
    ok: true, id, label: fitText.curve, text: fitText[fit.model], valueAt, sizeAt: fit.size,
    *evaluate(x, budget) {
      if (budget.remaining <= 0) return { code: 'budgetExceeded', span: SPAN, message: 'The calculation is too long to finish.' };
      budget.remaining -= 1;
      yield;
      return valueAt(x);
    },
    *definition() { return null; }
  };
}
