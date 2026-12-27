import { describe, expect, it } from 'vitest';
import { backspace, caretAt, deleteForward, endOf, extend, insertText, leap, move, pressKey, rangeOf, rowAt, selectAll, startOf, typeChar, vertical, type State } from './edit';
import { print } from './print';
import { read } from './read';
import { char, type Atom, type Row } from './tree';

/** `←` `→` `⌫` `⌦` and `⇤` `⇥` (Home, End) are keys, `⇠` `⇢` with Shift; everything else is typed. */
function hand(keys: string, from: string | State = ''): State {
  let state = typeof from === 'string' ? caretAt(read(from).row, endOf(read(from).row)) : from;
  for (const key of keys) {
    if (key === '←') state = move(state, -1);
    else if (key === '→') state = move(state, 1);
    else if (key === '⇠') state = extend(state, -1);
    else if (key === '⇢') state = extend(state, 1);
    else if (key === '⌫') state = backspace(state);
    else if (key === '⌦') state = deleteForward(state);
    else if (key === '⇤') state = caretAt(state.row, startOf());
    else if (key === '⇥') state = caretAt(state.row, endOf(state.row));
    else state = typeChar(state, key);
  }
  return state;
}
const text = (state: State) => print(state.row).text;
/** The line with the caret in it. */
function shown({ row, head }: State): string {
  const at = (inside: Row, depth: number): Row => {
    const step = head.path[depth];
    if (!step) return [...inside.slice(0, head.at), char('¦'), ...inside.slice(head.at)];
    return inside.map((atom: Atom, index) => (index === step.at && atom.t !== 'char' && atom.t !== 'word'
      ? { ...atom, slots: atom.slots.map((slot, which) => (which === step.slot ? at(slot, depth + 1) : slot)) } : atom));
  };
  return print(at(row, 0)).text;
}

describe('typing', () => {
  it.each([
    // Fractions take the factor before them, and stay open.
    ['1/2', '1/2'], ['1+2x/3', '1+2x/3'], ['1/2→+3', '1/2+3'], ['1/x+1', '1/(x+1)'], ['a*b/c', 'a*b/c'], ['(x+1)/2', '(x+1)/2'], ['/2', '2/()'],
    ['2sin(x)/3', '2sin(x)/3'], ['x^2/3', 'x^2/3'], ['-x/2', '-x/2'], ['y=x/2', 'y=x/2'],
    // Written as text, they mean what the text means.
    ['1/(x+1)+3', '1/(x+1)+3'], ['1/(x+1)^2', '1/(x+1)^2'], ['(x+1)/(x-1)=2', '(x+1)/(x-1)=2'], ['1/2 x', '1/2x'], ['1/x + 1', '1/x+1'], ['1/(x+1)/3', '(1/(x+1))/3'],
    ['1/(x+1)(x-1)', '1/((x+1)(x-1))'],
    // Powers end at an operator.
    ['x^2+1', 'x^2+1'], ['x^2-4x+1', 'x^2-4x+1'], ['e^-x+1', 'e^(-x)+1'], ['x^(n+1)+2', 'x^(n+1)+2'], ['x^(1/3)y', 'x^(1/3)y'], ['2^x=8', '2^x=8'], ['x^2 y', 'x^2y'],
    ['x^2→y', 'x^2y'], ['x**2', 'x^2'], ['e^2x', 'e^(2x)'], ['(x+1)^2', '(x+1)^2'], ['y<x^2', 'y<x^2'],
    // Subscripts belong to the name.
    ['a_1+2', 'a_1+2'], ['f_1(x)', 'f_1(x)'], ['log_2(8)', 'log_2(8)'], ['a_1^2', 'a_1^2'], ['x_1=3', 'x_1=3'],
    // Names turn with their last letter; the parentheses are there already.
    ['sin(x)+1', 'sin(x)+1'], ['sinx', 'sin(x)'], ['sin x + 1', 'sin(x)+1'], ['2pi', '2pi'], ['xpi', 'x pi'], ['pir^2', 'pi r^2'], ['asin(1/2)', 'asin(1/2)'], ['arctan(1)', 'atan(1)'],
    ['sin^2(x)', 'sin(x)^2'], ['cos^-1(x)', 'acos(x)'], ['ln(x)/x', 'ln(x)/x'], ['exp(-x^2)', 'exp(-x^2)'], ['theta', 'theta'], ['r=1+cos(theta)', 'r=1+cos(theta)'],
    ['min(1,2)', 'min(1,2)'], ['f(x)=x^2', 'f(x)=x^2'], ['sin((x+1)/2)', 'sin((x+1)/2)'], ['tan(x', 'tan(x)'],
    ['sqrt(x)+1', 'sqrt(x)+1'], ['sqrtx+1', 'sqrt(x+1)'], ['sqrt2→+1', 'sqrt(2)+1'], ['sqrt((x+1)(x-1))', 'sqrt((x+1)(x-1))'], ['y=sqrtx=3', 'y=sqrt(x)=3'], ['(sqrtx)+1', '(sqrt(x))+1'],
    ['abs(x)-2', 'abs(x)-2'], ['|x|-2', 'abs(x)-2'], ['floor(x)', 'floor(x)'], ['nthroot(8,3)+1', 'nthroot(8,3)+1'], ['nthroot3→8→', 'nthroot(8,3)'], ['cbrt(8)+1', 'nthroot(8,3)+1'],
    ['integral(x^2,0,1)+1', 'integral(x^2,0,1)+1'], ['integral0→1→x^2', 'integral(x^2,0,1)'], ['derivative(x^3,2)', 'derivative(x^3,2)'], ['derivativex^3→→2', 'derivative(x^3,2)'],
    ['integral((x+1)^2/2,a,b)', 'integral((x+1)^2/2,a,b)'], ['integral(1/x,1,2)', 'integral(1/x,1,2)'], ['derivative(sqrt(x)/2,4)', 'derivative(sqrt(x)/2,4)'], ['max(1/2,1/3)', 'max(1/2,1/3)'],
    ['sum(k^2,k,1,10)', 'sum(k^2,k,1,10)'], ['sumk=1→10→k^2', 'sum(k^2,k,1,10)'], ['max(sqrt(4),1)', 'max(sqrt(4),1)'], ['seq(2n+1,n,1,10)', 'seq(2n+1,n,1,10)'],
    // Relations and lists.
    ['y<=2x', 'y<=2x'], ['1<x>=3', '1<x>=3'], ['(cos(t),sin(t)):0<=t<=2pi', '(cos(t),sin(t)):0<=t<=2pi'],
    ['{x<0:-x,0<=x<2:x^2,4}', '{x<0:-x,0<=x<2:x^2,4}'], ['{-x,x<0,4}', '{x<0:-x,4}'],
    // Groups close where `)` is typed, and a stray one takes what stands before it.
    ['2(x+1)(x-1)', '2(x+1)(x-1)'], ['x+1)/2', '(x+1)/2'], ['y=x+1)', 'y=(x+1)'], ['x+1⇤(⇥)*2', '(x+1)*2'], ['1+2x⇤(→→→)', '(1+2)x'], ['2x⇤→(→+1)', '2(x+1)'],
    ['1.5e3', '1.5e3'], ['3!', '3!'], ['2−1×3', '2-1*3'], ['x²+1', 'x^2+1'], ['√2→π', 'sqrt(2)pi'], ['x (x-3)', 'x(x-3)'], ['x y', 'x y'],
    // Letters that are no name multiply; `f` with no row is still a function.
    ['xy', 'xy'], ['2xsin(x)', '2x sin(x)'], ['axb', 'axb'], ['xe^x', 'xe^x'], ['x(x-3)', 'x(x-3)'], ['a(b+c)^2', 'a(b+c)^2'], ['x^ab', 'x^(ab)'], ['1/ab', '1/(ab)'], ['f(x)', 'f(x)'], ['h (x)', 'h (x)'],
    ['log_b(x)', 'log_b(x)'], ['log_(1/2)(x)', 'log_(1/2)(x)'], ['log_10(100)', 'log_10(100)'], ['3 $', '3$']
  ])('%s is %s', (keys, line) => { expect(text(hand(keys))).toBe(line); });
});

describe('Backspace', () => {
  it.each([
    ['sqrt⌫', 'sqrt¦'], ['sin⌫', 'sin¦'], ['pi⌫', 'pi¦'], ['1/⌫', '1¦'], ['x^⌫', 'x¦'], ['x^2+⌫', 'x^(2¦)'], ['x^2→⌫', 'x^(¦)'], ['x^2→⌫⌫', 'x¦'], ['(⌫', '¦'], ['(x)⌫', '(x¦)'],
    ['a<=⌫', 'a<¦'], ['x+1)⌫', 'x+1¦'], ['sqrt(x)⌫', 'sqrt((x¦))'], ['12⌫', '1¦'], ['1/2→⌫', '1/(2¦)'], ['1/2→⌫⌫', '1/(¦)'], ['1/2→⌫⌫⌫', '1¦'], ['sinx→⌫⌫⌫', '¦']
  ])('%s leaves %s', (keys, line) => { expect(shown(hand(keys))).toBe(line); });

  it('unwraps at the start of a structure', () => {
    expect(shown(hand('⇤→⌫', 'sqrt(x+1)'))).toBe('¦x+1');
    expect(shown(hand('⇤→→→⌫', 'a/b'))).toBe('a¦b');
    expect(shown(hand('⇤→⌫', '(x+1)y'))).toBe('¦x+1y');
    expect(shown(hand('⇤→→⌫', 'x^2'))).toBe('x¦2');
  });
  it('takes a large structure in two presses', () => {
    const once = hand('⇤→⌫', 'integral(x,0,1)');
    expect(rangeOf(once)).toMatchObject({ from: 0, to: 1 });
    expect(text(hand('⌫', once))).toBe('');
  });
  it('deletes forward', () => { expect(text(hand('⇤⌦⌦', 'x+1'))).toBe('1'); });
});

describe('moving', () => {
  it('goes through every row and back', () => {
    const line = 'sqrt(x)+1/(2y)+x^2+integral(x,0,1)+{x<0:1,2}';
    let state = hand('⇤', line);
    const there: string[] = [shown(state)];
    for (let guard = 0; guard < 200 && !(state.head.path.length === 0 && state.head.at === state.row.length); guard += 1) { state = move(state, 1); there.push(shown(state)); }
    const back: string[] = [shown(state)];
    for (let guard = 0; guard < 200 && !(state.head.path.length === 0 && state.head.at === 0); guard += 1) { state = move(state, -1); back.push(shown(state)); }
    expect(new Set(there).size).toBe(there.length);
    expect(back.reverse()).toEqual(there);
  });
  it('has one gap between two names', () => { expect(hand('←', 'x y').head.at).toBe(2); expect(hand('←←', 'x y').head.at).toBe(0); });
  it('goes up and down in a fraction and out of a power', () => {
    expect(vertical(hand('←←', '1/(2x)'), 'up')).toEqual({ path: [{ at: 0, slot: 0 }] });
    expect(vertical(hand('⇤', '1/2'), 'up')).toBeNull();
    expect(vertical(hand('←', 'x^2'), 'down')).toEqual({ path: [], at: 2 });
    expect(vertical(hand('←', 'x^2'), 'up')).toBeNull();
  });
  it.each([
    ['abs(x-2→+1', 'abs(x-2)+1'], ['sqrt(x-2→+1', 'sqrt(x-2)+1'], ['floor(x-2→+1', 'floor(x-2)+1'], ['x^(1/3→→+1', 'x^(1/3)+1'],
    ['1/abs(x-2→→+1', '1/abs(x-2)+1'], ['abs(x-2→←+1', 'abs(x-2+1)'], ['|x-2→+1', 'abs(x-2)+1'], ['sin(x-2→+1', 'sin(x-2)+1']
  ])('right leaves what %s opened, as a closing parenthesis does', (keys, line) => { expect(text(hand(keys))).toBe(line); });
  it('leaps over numbers, names and structures', () => {
    const state = hand('', '12+sqrt(x)');
    expect(leap(state, -1)).toEqual({ path: [], at: 3 });
    expect(leap(caretAt(state.row, { path: [], at: 2 }), -1)).toEqual({ path: [], at: 0 });
  });
});

describe('a selection', () => {
  it.each([
    ['⇠⇠⇠/2', 'y=x+1', 'y=(x+1)/2'], ['⇠⇠⇠)', 'y=x+1', 'y=(x+1)'], ['⇠⇠⇠^2', 'x+1', '(x+1)^2'], ['⇠⇠⇠|', 'x+1', 'abs(x+1)'], ['⇠⇠5', '1+23', '1+5'], ['←⇠⇠⌫', '1/(2x)', '1/()'], ['←⇠⇠⇠⌫', '3+x^2', '3+']
  ])('%s on %s gives %s', (keys, from, line) => { expect(text(hand(keys, from))).toBe(line); });
  it('is whole structures across rows', () => {
    const state = hand('⇤', '1/2+x^3');
    const across: State = { row: state.row, anchor: { path: [{ at: 0, slot: 1 }], at: 0 }, head: { path: [{ at: 3, slot: 0 }], at: 1 } };
    expect(rangeOf(across)).toEqual({ path: [], from: 0, to: 4 });
  });
  it('is taken in by a name', () => {
    expect(text(pressKey(selectAll(hand('x+1')), 'sqrt'))).toBe('sqrt(x+1)');
    expect(text(pressKey(selectAll(hand('x+1')), 'sin'))).toBe('sin(x+1)');
    expect(shown(pressKey(selectAll(hand('x+1')), 'integral'))).toBe('integral(x+1,¦,)');
  });
});

describe('the keypad', () => {
  const press = (...keys: string[]) => keys.reduce((state, key) => (key === '→' ? move(state, 1) : key === '⌫' ? backspace(state) : pressKey(state, key)), hand(''));
  it.each([
    [['x', 'y'], 'x y'], [['x', 'pi'], 'x pi'], [['1', '2'], '12'], [['2', 'x'], '2x'], [['x', '2'], 'x 2'], [['2', 'e', '+', '3'], '2 e+3'], [['x', '^2', '+', '1'], 'x^2+1'],
    [['2', '10^', '3'], '2*10^3'], [['e^', 'x', '+', '1'], 'e^x+1'], [['sin', 'x', ')', '^2'], 'sin(x)^2'], [['1', '/', '2', '→', '+'], '1/2+'], [['sqrt', '2'], 'sqrt(2)'],
    [['x', '^-1'], 'x^(-1)'], [['a', '_', '1', '→', 'x'], 'a_1 x'], [['x', '<='], 'x<='], [['e', 'x'], 'e x']
  ])('%j is %s', (keys, line) => { expect(text(press(...keys))).toBe(line); });
  it('takes one key back at a time', () => {
    expect(text(press('x', 'y', '⌫'))).toBe('x');
    expect(text(press('x', '^2', '⌫'))).toBe('x');
    expect(text(press('x', 'sin', '⌫'))).toBe('x');
    expect(text(press('2', '10^', '⌫'))).toBe('2');
  });
});

describe('text from elsewhere', () => {
  it('is read', () => {
    expect(text(insertText(hand(''), ' y = x² − 4x +\n 1 '))).toBe('y=x^2-4x+1');
    expect(text(insertText(hand('2*'), '√(2)π'))).toBe('2*sqrt(2)pi');
    expect(text(insertText(selectAll(hand('x')), '1/2'))).toBe('1/2');
  });
});

it('keeps the older state as it was', () => {
  const first = hand('x^2+1');
  const line = text(first);
  hand('⌫⌫⌫/3', first);
  expect(text(first)).toBe(line);
  expect(rowAt(first.row, [])).toBe(first.row);
});
