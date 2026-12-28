import { describe, expect, it } from 'vitest';
import { evaluateRows, type RowResult } from './index';

/** Slopes by the rules (#720): the wanted numbers are mpmath's, at 30 digits. */
const last = (...rows: string[]): RowResult => evaluateRows(rows.map((text, index) => ({ id: `r${index}`, text })))[rows.length - 1]!.result;
/** The number as the row shows it: ten digits. */
const shown = (...rows: string[]): number | string => {
  const result = last(...rows);
  return 'value' in result ? Number(result.value.toPrecision(10)) : 'code' in result ? result.code : 'none';
};

describe('a derivative inside an integral has an answer where it is zero (C)', () => {
  it.each<[string, string, number]>([
    ['f(x)=sin(x)', "integral(sqrt(1+f'(x)^2),0,pi)", 3.820197789],
    ['f(x)=sin(x)', "integral(f'(x)^2,0,pi)", 1.570796327],
    ['f(x)=sin(x)', "integral(abs(f'(x)),0,pi)", 2.0],
    ['f(x)=cos(x)', "integral(sqrt(1+f'(x)^2),0,1)", 1.123887723],
    ['f(x)=cos(x)', "integral(f'(x)^2,0,1)", 0.2726756433],
    ['f(x)=cos(x)', "integral(abs(f'(x)),0,1)", 0.4596976941],
    ['f(x)=x^2-4x', "integral(sqrt(1+f'(x)^2),0,4)", 9.293567525],
    ['f(x)=x^2-4x', "integral(f'(x)^2,0,4)", 21.33333333],
    ['f(x)=x^2-4x', "integral(abs(f'(x)),0,4)", 8.0],
    ['f(x)=x^3-3x', "integral(sqrt(1+f'(x)^2),0,1)", 2.296011208],
    ['f(x)=x^3-3x', "integral(f'(x)^2,0,1)", 4.8],
    ['f(x)=x^3-3x', "integral(abs(f'(x)),0,1)", 2.0],
    ['f(x)=x*e^(-x)', "integral(sqrt(1+f'(x)^2),0,2)", 2.102386533],
    ['f(x)=x*e^(-x)', "integral(f'(x)^2,0,2)", 0.2271054514],
    ['f(x)=x*e^(-x)', "integral(abs(f'(x)),0,2)", 0.4650883159],
    ['f(x)=tan(x)', "integral(sqrt(1+f'(x)^2),-pi/4,pi/3)", 3.334977799],
    ['f(x)=tan(x)', "integral(f'(x)^2,-pi/4,pi/3)", 4.797434948],
    ['f(x)=tan(x)', "integral(abs(f'(x)),-pi/4,pi/3)", 2.732050808],
    ['f(x)=sqrt(x)', "integral(sqrt(1+f'(x)^2),1,4)", 3.167840905],
    ['f(x)=sqrt(x)', "integral(f'(x)^2,1,4)", 0.3465735903],
    ['f(x)=sqrt(x)', "integral(abs(f'(x)),1,4)", 1.0],
    ['f(x)=(x^2-1)^2', "integral(sqrt(1+f'(x)^2),0,2)", 10.6155043],
    ['f(x)=(x^2-1)^2', "integral(f'(x)^2,0,2)", 130.4380952],
    ['f(x)=(x^2-1)^2', "integral(abs(f'(x)),0,2)", 10.0],
    ['f(x)=x^4-4x^3+6x^2-4x+1', "integral(sqrt(1+f'(x)^2),0,2)", 3.200458855],
    ['f(x)=x^4-4x^3+6x^2-4x+1', "integral(f'(x)^2,0,2)", 4.571428571],
    ['f(x)=x^4-4x^3+6x^2-4x+1', "integral(abs(f'(x)),0,2)", 2.0],
    ['f(x)=sin(x)', "integral(abs(f''(x)),0,pi)", 2.0],
    ['f(x)=sin(x)', "integral(f''(x)^2,0,pi)", 1.570796327],
    ['f(x)=sin(x)', "integral(x*f''(x),0,pi)", -3.141592654],
    ['f(x)=sin(x)', "2pi*integral(abs(f(x))*sqrt(1+f'(x)^2),0,pi)", 14.42359945],
    ['f(x)=x^3-3x', "integral(abs(f''(x)),-1,2)", 15.0],
    ['f(x)=x^3-3x', "integral(f''(x)^2,-1,2)", 108.0],
    ['f(x)=x^3-3x', "integral(x*f''(x),-1,2)", 18.0]
  ])('%s: %s', (f, row, want) => { expect(shown(f, row)).toBe(want); });

  it('has the speed on a path, and the length of a polar curve', () => {
    expect(shown('a(t)=t^2', 'b(t)=t^3-3t', "integral(sqrt(a'(t)^2+b'(t)^2),0,2)")).toBe(7.604605314);
    expect(shown('a(t)=cos(t)', 'b(t)=sin(t)', "integral(sqrt(a'(t)^2+b'(t)^2),0,2pi)")).toBe(6.283185307);
    expect(shown('a(t)=cos(t)^3', 'b(t)=sin(t)^3', "integral(sqrt(a'(t)^2+b'(t)^2),0,pi/2)")).toBe(1.5);
    expect(shown('a(t)=t-sin(t)', 'b(t)=1-cos(t)', "integral(sqrt(a'(t)^2+b'(t)^2),0,2pi)")).toBe(8.0);
    expect(shown('r(t)=2+2cos(t)', "integral(sqrt(r(t)^2+r'(t)^2),0,2pi)")).toBe(16.0);
    expect(shown('r(t)=2cos(t)', "integral(sqrt(r(t)^2+r'(t)^2),0,pi)")).toBe(6.283185307);
    expect(shown('r(t)=1+2sin(t)', "integral(sqrt(r(t)^2+r'(t)^2),0,2pi)")).toBe(13.36489322);
    expect(shown('r(t)=3sin(2t)', "integral(sqrt(r(t)^2+r'(t)^2),0,pi/2)")).toBe(7.266336165);
  });

  it('has one for a function that is an integral itself', () => {
    expect(shown('f(x)=integral(sin(t^2), 0, x)', "integral(sqrt(1+f'(x)^2), 0, 2)")).toBe(2.312300195);
    expect(shown('f(x)=1+integral(cos(t^2), 0, x)', "integral(sqrt(1+f'(x)^2), 0, 3)")).toBe(3.724022681);
    // It has no slope where it has no value.
    expect(shown('f(x)=integral(1/t, -1, x)', "integral(f'(x), 1, 2)")).toBe('undefinedInInterval');
  });

  it('takes the names of the question: x(t) and y(t)', () => {
    const path = ['x(t)=t^2', 'y(t)=t^3-3t'];
    expect(shown(...path, "x'(3)")).toBe(6);
    expect(shown(...path, "x''(3)")).toBe(2);
    expect(shown(...path, "integral(sqrt(x'(t)^2+y'(t)^2), 0, 2)")).toBe(shown('a(t)=t^2', 'b(t)=t^3-3t', "integral(sqrt(a'(t)^2+b'(t)^2), 0, 2)"));
  });

  it('has one over a corner, in the middle and beside it, and none over a pole', () => {
    expect(shown('f(x)=abs(x)', "integral(f'(x)^2, -1, 1)")).toBe(2);
    expect(shown('f(x)=x^(2/3)', "integral(sqrt(1+f'(x)^2), -1, 8)")).toBe(10.51312516);
    expect(shown('f(x)=1/x', "integral(f'(x)^2, -1, 1)")).toBe('undefinedInInterval');
    expect(shown('f(x)=abs(x-1)', "integral(f'(x)^2, 0, 3)")).toBe(3);
  });
});

describe('a slope shows the digits that are known', () => {
  it.each<[string, string, number]>([
    ['f(x)=x^3-3x+1', "f'(1.000001)", 0.000006000003], ['f(x)=x^3-3x+1', "f'(1.0001)", 0.00060003], ['f(x)=x^3-3x+1', "f'(1)", 0], ['f(x)=x^3-3x+1', "f'(1.000000000001)", 6e-12],
    ['f(x)=sin(x)', "f'(pi/2)", 0], ['f(x)=x^5', "f'''(2)", 240], ['f(x)=x^(4/3)', "f'(0)", 0], ['f(x)=1e6+sin(x)', "f'(0)", 1],
    ['f(x)=integral(sin(t^2), 0, x)', "f''(2)", -2.614574483]
  ])('%s: %s', (f, row, want) => { expect(shown(f, row)).toBe(want); });

  it.each(['asin(x);0.3;1.048284837', 'acos(x);0.3;-1.048284837', 'atan(x);2;0.2', 'asec(x);-2;0.2886751346', 'acsc(x);2;-0.2886751346', 'acot(x);2;-0.2', 'sec(x);1;2.882474697', 'csc(x);1;-0.7630597222', 'cot(x);1;-1.412282927', 'tan(x);1;3.42551882',
    'log(x);2;0.2171472410', 'log_2(x);3;0.4808983470', 'nthroot(x,3);-8;0.08333333333', 'x^(2/3);-8;-0.3333333333', 'x^(-2);2;-0.25', 'x^x;2;6.772588722', '2^x;3;5.545177444', 'x^100;1.01;267.8033494', 'abs(x);-2;-1', 'max(x,x^2);3;6', 'min(x,x^2);3;1',
    'mean(x,x^2);3;3.5', 'floor(x)x;2.5;2', '{x<1:x,x^2};2;4', '5!x;1;120', 'sum(x^k,k,1,4);2;49'])('knows the slope of %s', text => {
    const [f, at, want] = text.split(';') as [string, string, string];
    expect(shown(`f(x)=${f}`, `f'(${at})`)).toBeCloseTo(Number(want), 8);
  });

  it('is in degrees where the angle is', () => {
    const [, row] = evaluateRows([{ id: 'f', text: 'f(x)=sin(x)+atan(x)' }, { id: 'r', text: "f'(60)" }], 'degrees');
    expect((row!.result as { value: number }).value).toBeCloseTo(Math.PI / 360 + 180 / Math.PI / 3601, 12);
  });

  it.each([['abs(x)', 0], ['x^(2/3)', 0], ['max(x,2-x)', 1], ['floor(x)', 2], ['{x<1:x^2,2x-1}', 1], ['{x<1:x,x^2}', 1], ['asin(x)', 1]])('has none for %s at %d', (f, at) => {
    expect(shown(`f(x)=${f}`, `f'(${at})`)).toMatch(/notConverged|invalidDomain/);
  });
  it('has none where an end of the function is', () => { expect(shown('f(x)=(x-1)^(3/2)', "f'(1)")).toBe('invalidDomain'); });
});
