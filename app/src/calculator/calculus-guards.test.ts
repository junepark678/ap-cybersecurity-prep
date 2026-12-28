import { describe, expect, it } from 'vitest';
import { evaluateExpression } from './index';
import { isFailure } from './types';
import { valueOf } from './testing';

/**
 * Regression pins for the first review round of PR #428 (issue #359, findings R1-R6): each case here returned a
 * wrong number, or the wrong code, before its fix. The rest of the contract is in `calculus.test.ts` and
 * `calculus-contract.test.ts`.
 */

/** Asserts a failure with this code and no value anywhere in it. */
function expectCode(text: string, code: string): void {
  const result = evaluateExpression(text);
  expect(result, text).toMatchObject({ code, message: expect.any(String) });
  expect(result, text).not.toHaveProperty('value');
}

/** The contract's "value, or one named failure; never any other number" outcome. */
function expectValueOrCode(text: string, expected: number, relativeTolerance: number, code: string): void {
  const result = evaluateExpression(text);
  if (isFailure(result)) expectCode(text, code);
  else expect(Math.abs(valueOf(result) - expected), text).toBeLessThanOrEqual(relativeTolerance * Math.abs(expected));
}

describe('R1: an accepted leaf never hides an ordinary jump', () => {
  it('integrates floor(x + k/1000) on [0, 1] correctly for every k from 1 to 999', () => {
    const wrong: string[] = [];
    for (let k = 1; k <= 999; k += 1) {
      const expected = k / 1000;
      const text = `integral(floor(x+${expected}),0,1)`;
      const result = evaluateExpression(text);
      // Jumps use the contract's tolerance: 1e-8 of the integral of |f|.
      if (isFailure(result) || Math.abs(valueOf(result) - expected) > 1e-8 * expected) {
        wrong.push(`${text} -> ${isFailure(result) ? result.code : valueOf(result)}`);
      }
    }
    expect(wrong).toEqual([]);
  }, 30_000);

  it.each([
    ['integral(floor(3*x),0,2.5)', 49 / 6],
    ['integral(floor(x+0.749),0,1)', 0.749],
    ['integral(floor(x+0.749)+x,0,1)', 1.249]
  ])('%s', (text, expected) => {
    expect(Math.abs(valueOf(evaluateExpression(text)) - expected)).toBeLessThanOrEqual(1e-8 * expected);
  });
});

describe('R2: a derivative that does not fit is an overflow, never an infinity', () => {
  it.each(['derivative(1e308*(1+2*x),0)', 'derivative(1e308*exp(2*x),0)'])('%s', text => {
    expectCode(text, 'overflow');
  });

  it('does not feed an infinity to the expression around it', () => {
    expectCode('1/derivative(1e308*(1+2*x),0)', 'overflow');
    expectCode('2*derivative(1e308*exp(2*x),0)', 'overflow');
  });

  it('still returns a large slope that fits', () => {
    expect(valueOf(evaluateExpression('derivative(1e300*(1+2*x),0)')) / 2e300).toBeCloseTo(1, 12);
  });
});

describe('R3: strong curvature does not hide a corner', () => {
  it.each(['derivative(1e9*x^2+abs(x)+10*x,0)', 'derivative(x+1e6*x^2+0.001*abs(x),0)'])('%s', text => {
    expectCode(text, 'notConverged');
  });

  it('still differentiates the smooth part of the same curvature', () => {
    expect(valueOf(evaluateExpression('derivative(1e9*x^2+10*x,0)'))).toBeCloseTo(10, 6);
    expect(valueOf(evaluateExpression('derivative(1e9*x^2,0)'))).toBe(0);
  });
});

describe('R4: a nonzero result lost in the final conversion is ill-conditioned', () => {
  it.each([
    'integral(1e-10,0,3e-314)',
    'integral(1e-10,0,3e-314)*1e308',
    'integral(1e-9,0,3e-315)*1e308'
  ])('%s', text => {
    expectCode(text, 'illConditioned');
  });

  it('still returns an ordinary tiny result', () => {
    expect(valueOf(evaluateExpression('integral(1e-300,0,1e-5)*1e305'))).toBeCloseTo(1, 12);
  });
});

describe('R5: flatness is believed only when nothing else was seen', () => {
  it.each([
    ['derivative((1e12+1.1*x)-1e12,1)', 1.1],
    ['derivative((1e14+x)-1e14,1)', 1]
  ])('%s is never 0', (text, expected) => {
    expectValueOrCode(text, expected, 1e-6, 'notConverged');
  });

  it('still takes a function that is flat across the whole ladder as constant', () => {
    expect(valueOf(evaluateExpression('derivative(floor(x),0.5)'))).toBe(0);
    expect(valueOf(evaluateExpression('derivative(max(x,0),-1)'))).toBe(0);
  });
});

describe('R6: rounding at the bottom of the subnormal range is not mistaken for a slope', () => {
  it('derivative(1e-320*x, 0) is a failure or its true value, never a wrong one', () => {
    expectValueOrCode('derivative(1e-320*x,0)*1e308', 1e-320 * 1e308, 1e-8, 'notConverged');
  });

  it('is exactly the same for a negative slope and a larger one', () => {
    expectValueOrCode('derivative(-1e-320*x,0)*1e308', -1e-320 * 1e308, 1e-8, 'notConverged');
    expectValueOrCode('derivative(3e-316*x,0)*1e300', 3e-316 * 1e300, 1e-8, 'notConverged');
  });
});

/** Review round 2 (R8-R11). */

describe('R8: smooth variation does not mask a jump in a leaf\'s end gap', () => {
  const offsets = Array.from({ length: 27 }, (_, j) => Math.round((0.011 + 0.037 * j) * 1000) / 1000);

  it('integrates floor(x+c)+a*x on [0, 1] for 27 values of c and slopes 1 to 32 (162 combinations)', () => {
    const wrong: string[] = [];
    for (const c of offsets) {
      for (const a of [1, 2, 4, 8, 16, 32]) {
        const text = `integral(floor(x+${c})+${a}*x,0,1)`;
        const expected = c + a / 2;
        const result = evaluateExpression(text);
        if (isFailure(result) || Math.abs(valueOf(result) - expected) > 1e-8 * expected) wrong.push(`${text} -> ${isFailure(result) ? result.code : valueOf(result)} (expected ${expected})`);
      }
    }
    expect(wrong).toEqual([]);
  });

  it('integrates floor(x+c)+sin(b*x) on [0, 1] for 12 values of c and frequencies 5 to 100 (60 combinations)', () => {
    const wrong: string[] = [];
    for (const c of offsets.filter((_, index) => index % 2 === 0).slice(0, 11).concat([0.7499])) {
      for (const b of [5, 10, 20, 50, 100]) {
        const text = `integral(floor(x+${c})+sin(${b}*x),0,1)`;
        const expected = c + (1 - Math.cos(b)) / b;
        const result = evaluateExpression(text);
        if (isFailure(result) || Math.abs(valueOf(result) - expected) > 1e-8 * (c + 1)) wrong.push(`${text} -> ${isFailure(result) ? result.code : valueOf(result)} (expected ${expected})`);
      }
    }
    expect(wrong).toEqual([]);
  });

  it.each([
    ['integral(floor(x+0.749)+8*x,0,1)', 4.749],
    ['integral(floor(x+0.7499)+sin(50*x),0,1)', 0.7499 + (1 - Math.cos(50)) / 50]
  ])('%s', (text, expected) => {
    expect(Math.abs(valueOf(evaluateExpression(text)) - expected)).toBeLessThanOrEqual(1e-8 * expected);
  });
});

describe('R9: truncation uncertainty does not hide a corner', () => {
  it.each([
    'derivative(1e10*x^2+1e8*abs(x)^5+abs(x)+10*x,0)',
    'derivative(1e10*x^2+abs(x)+10*x,0)',
    'derivative(1e12*x^2+1e9*abs(x)^3+abs(x)+10*x,0)'
  ])('%s', text => {
    expectCode(text, 'notConverged');
  });

  it('still differentiates the same curvature without the corner', () => {
    expect(valueOf(evaluateExpression('derivative(1e10*x^2+1e8*abs(x)^5+10*x,0)'))).toBeCloseTo(10, 6);
  });
});

describe('R10: a scaled derivative that loses precision converting back is not a number', () => {
  it('derivative(1e-300*(x/1e17), 1e17)*1e308 is its value or notConverged', () => {
    expectValueOrCode('derivative(1e-300*(x/1e17),1e17)*1e308', 1e-9, 1e-8, 'notConverged');
  });

  it('is never silently 0 or off for a family of exponents', () => {
    const wrong: string[] = [];
    for (let exponent = 15; exponent <= 30; exponent += 1) {
      const text = `derivative(1e-300*(x/1e${exponent}),1e${exponent})*1e308`;
      const result = evaluateExpression(text);
      if (isFailure(result)) {
        if (result.code !== 'notConverged') wrong.push(`${text} -> ${result.code}`);
      } else if (Math.abs(valueOf(result) - 10 ** (8 - exponent)) > 1e-8 * 10 ** (8 - exponent)) wrong.push(`${text} -> ${valueOf(result)}`);
    }
    expect(wrong).toEqual([]);
  });

  it('still returns a derivative that is small but fully precise', () => {
    expect(valueOf(evaluateExpression('derivative(1e-300*x,1)*1e300'))).toBeCloseTo(1, 12);
  });
});

describe('R11: a flat stencil of subnormal ordinates is not certified as a constant', () => {
  it('derivative(1e-320*(1+x/1000), 0)*1e308 is its value or notConverged, never 0', () => {
    expectValueOrCode('derivative(1e-320*(1+x/1000),0)*1e308', 1e-15, 1e-8, 'notConverged');
  });
});
