import { describe, expect, it } from 'vitest';
import { FieldModel } from '../../../calculator/field/model';
import { pressKey } from '../../../calculator/field/edit';
import { evaluateRows } from '../../../calculator';
import { namesOf, NO_NAMES } from '../../../calculator/names';
import { parseTex } from '../../../content/math';
import { calculatorFunctions, calculatorKeys, calculatorLetters, readable, type Press } from './calc-keys';
import { paperKeys, type Program } from './keys';

const acts = (program: Program): Press[] => [
  ...calculatorKeys(program).flatMap(key => [key.act, ...(['up', 'down', 'left', 'right'] as const).flatMap(way => key[way]?.act ?? [])]),
  ...calculatorLetters(NO_NAMES, false).map(({ act }) => act), ...calculatorLetters(NO_NAMES, true).map(({ act }) => act), ...calculatorFunctions(program).map(({ act }) => act),
];
const read = (tex: string, program: Program = 'sat-math') => { const parsed = parseTex(tex); return parsed.ok ? readable(parsed.node, program) : null; };

describe('the keys of the calculator', () => {
  it('stand where the paper has the same ones, in both programs', () => {
    for (const program of ['bc', 'sat-math'] as const) {
      const places = paperKeys(program).map(({ id }) => id);
      const own = calculatorKeys(program);
      expect(own).toHaveLength(24);
      own.forEach(({ id }, at) => { if (places.includes(id)) expect(places[at], id).toBe(id); });
    }
    expect(calculatorKeys('bc').map(({ id }) => id)).toEqual(calculatorKeys('sat-math').map(({ id }) => id));
  });

  it('have an integral, a derivative and ∞ one flick away in Calculus, |x| in both, and the inverse functions behind sin', () => {
    const flick = (program: Program, id: string, way: 'up' | 'down' | 'right') => calculatorKeys(program).find(key => key.id === id)?.[way]?.act;
    expect(flick('bc', 'ln', 'right')).toEqual({ press: ['integral'] });
    expect(flick('bc', 'x', 'down')).toEqual({ press: ['derivative'] });
    expect(flick('bc', 'pi', 'right')).toEqual({ press: ['infinity'] });
    expect([flick('sat-math', 'ln', 'right'), flick('sat-math', 'x', 'down'), flick('sat-math', 'pi', 'right')]).toEqual([undefined, undefined, undefined]);
    expect(calculatorFunctions('bc').slice(3).map(({ id }) => id)).toEqual(['sec', 'csc', 'cot']);
    expect(calculatorFunctions('sat-math')).toHaveLength(3);
    for (const program of ['bc', 'sat-math'] as const) {
      expect(flick(program, 'bracket', 'up')).toEqual({ press: ['abs'] });
      expect(calculatorFunctions(program).slice(0, 3).map(({ act }) => act)).toEqual([{ press: ['asin'] }, { press: ['acos'] }, { press: ['atan'] }]);
    }
  });

  it('type what they show: every key is one the field takes', () => {
    for (const act of [...acts('bc'), ...acts('sat-math')]) {
      if (!('press' in act)) continue;
      let state = new FieldModel('', NO_NAMES).state;
      for (const key of act.press) if (!/^(?:Arrow|Backspace|Enter)/.test(key)) state = pressKey(state, key);
      if (!/^(?:Arrow|Backspace|Enter)/.test(act.press[0]!)) expect(state.row.length, act.press.join(' ')).toBeGreaterThan(0);
    }
  });

  it('give the letters that a row gives a meaning first', () => {
    const letters = calculatorLetters(namesOf(['r = 3', 'f(x) = x^2']), false).map(({ id }) => id);
    expect(letters.slice(0, 4)).toEqual(['r', 'f', 'a', 'b']);
    expect(new Set(letters).size).toBe(letters.length);
    expect(letters).toContain("'");
  });
});

describe('a formula of the question in the calculator', () => {
  it('is a row that says the same', () => {
    for (const [tex, line] of [
      ['y = 2x^{2} - 6x + 7', 'y=2x^2-6x+7'], ['\\frac{x + 1}{x - 2}', '(x+1)/(x-2)'], ['f(x) = 3\\sqrt{x} + |x - 2|', 'f(x)=3sqrt(x)+abs(x-2)'], ['a', 'a'], ['1,250x', '1,250x'],
      ['v(t) = 5e^{-2t}', 'v(t)=5e^(-2t)'], ['\\ln x', 'ln(x)'], ['x^{2} + y^{2} \\le 25', 'x^2+y^2<=25'], ['\\sin^{2}\\theta', 'sin(theta)^2'], ['\\pi r^{2}', 'pi r^2'], ["f'(2)", "f'(2)"],
    ] as const) expect(read(tex)?.replace(/ /g, ''), tex).toBe(line.replace(/ /g, ''));
    const v = read('v(t) = 5e^{-2t}', 'bc')!;
    expect(evaluateRows([{ id: 'v', text: v }, { id: 'n', text: 'v(0)' }])[1]!.result).toEqual({ value: 5 });
  });
  it('is not there to take where a row would read something else in it, or nothing', () => {
    for (const tex of ['x = 3 \\pm \\sqrt{2}', '\\lim_{x \\to 0} \\frac{\\sin x}{x}', '\\frac{dy}{dx} = xy', '\\int_{0}^{1} x \\, dx', '30^{\\circ}', '5 \\text{ cm}', 'x = 3 \\text{ or } x = 4', '\\sum_{n=1}^{\\infty} \\frac{1}{n}', '\\alpha'])
      expect(read(tex, 'bc'), tex).toBeNull();
    expect(read('d = 55t')).toBe('d=55t');
  });
});
