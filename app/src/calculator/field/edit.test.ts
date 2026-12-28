import { describe, expect, it } from 'vitest';
import { namesOf } from '../names';
import { backspace, caretAt, deleteForward, endOf, extend, insertText, leap, lineOf, linesOf, move, pressKey, rangeOf, rowAt, selectAll, startOf, tabbed, typeChar, vertical, type State } from './edit';
import { print } from './print';
import { read } from './read';
import { char, type Atom, type Row } from './tree';

/** `⇆` and `↹` are Tab and Shift+Tab, `←` `→` `⌫` `⌦` and `⇤` `⇥` (Home, End) are keys, `⇠` `⇢` with Shift; everything else is typed. */
function hand(keys: string, from: string | State = ''): State {
  let state = typeof from === 'string' ? caretAt(read(from).row, endOf(read(from).row)) : from;
  for (const key of keys) {
    if (key === '←') state = move(state, -1);
    else if (key === '→') state = move(state, 1);
    else if (key === '⇆' || key === '↹') state = tabbed(state, key === '⇆' ? 1 : -1) ?? state;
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
    ['log10(100)', 'log_10(100)'], ['2log10(x+1)/3', '2log_10(x+1)/3'], ['log(10(2))', 'log(10(2))'], ['log 10', 'log(10)'], ['log10', 'log(10)'], ['log100(2)', 'log(100(2))'],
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

describe('Tab (#720)', () => {
  it.each([
    // The places of an integral as they stand on the paper: from below to above, then what is under it.
    ['integral⇆', 'integral(,,¦)'], ['integral0⇆2⇆x^2⇆+1', 'integral(x^2,0,2)+1¦'], ['integral0⇆2⇆↹↹', 'integral(,0¦,2)'], ['1+integral0↹', '1+¦integral(,0,)'],
    ['1/2⇆+x', '1/2+x¦'], ['1/2↹', '(1¦)/2'], ['1/2↹↹', '¦1/2'], ['x^2⇆', 'x^2¦'], ['x^2↹', 'x¦^2'], ['sqrtx⇆', 'sqrt(x)¦'], ['sumk⇆1⇆10⇆k', 'sum(k¦,k,1,10)'],
    ['integral0⇆2⇆sqrtx^2⇆', 'integral(sqrt(x^2),0,2)¦'], ['x⇆', 'x¦']
  ])('%s leads to %s', (keys, line) => { expect(shown(hand(keys)).replace(/ /g, '')).toBe(line.replace(/ /g, '')); });
  it('leaves the field only outside every structure', () => {
    expect(tabbed(hand('x+1'), 1)).toBeNull();
    expect(tabbed(hand('1/2⇆'), 1)).toBeNull();
    expect(tabbed(hand('1/2↹↹'), -1)).toBeNull();
    expect(tabbed(hand('1/2'), 1)).not.toBeNull();
  });
});

describe('what a hand writes (#720)', () => {
  it.each([
    // The letter of an integral or of a derivative.
    ['integral0→x→cos(t^2)dt', 'integral(cos(t^2),0,x,t)'], ['integral0→1→e^t→dt+1', 'integral(e^t,0,1,t)+1'], ['integral0→1→x^2 dx/2', 'integral(x^2,0,1)/2'],
    ['integral0→1→x^2dx+1', 'integral(x^2,0,1)+1'], ['integral0→1→3dx', 'integral(3,0,1)'], ['integral0→1→a dtheta', 'integral(a,0,1,theta)'], ['integral0→1→r^2 dtheta+1', 'integral(r^2,0,1,theta)+1'], ['d/dtheta(theta^2)', 'derivative(theta^2,,theta)'], ['integral0→1→t dt', 'integral(t,0,1,t)'], ['int0→1→x^2', 'integral(x^2,0,1)'], ['int(x^2,0,1)', 'integral(x^2,0,1)'], ['int_0→2→x', 'integral(x,0,2)'],
    ['d/dxx^2', 'derivative(x^2)'], ['d/dx(x^2)+1', 'derivative(x^2)+1'], ['d/dt(t^2)', 'derivative(t^2,,t)'], ['2d/dx(x^3)', '2derivative(x^3)'],
    // The parts of a structure that make no differential.
    ['1/dx', '1/(dx)'], ['ad/bx', 'ad/(bx)'], ['d/dx⌫', 'd/(dx)'],
    ["f'(2)", "f'(2)"], ["f''(x)+1", "f''(x)+1"], ["1/f'(2)", "1/f'(2)"], ['f’(2)', "f'(2)"],
    ['sin^2 x', 'sin(x)^2'], ['log_2 8', 'log_2(8)'], ['sinx+1', 'sin(x+1)'], ['sin^2→x', 'sin(x)^2'], ['log_2→8', 'log_2(8)'], ['sin^2→x+1', 'sin(x+1)^2'],
    ['50%', '50%'], ['20%*80', '20%*80'], ['(5+5)%', '(5+5)%'], ['1,000/2', '1000/2'], ['12,345,678+1', '12345678+1'], ['(1,200)', '(1,200)'], ['max(1,200)', 'max(1,200)'], ['1,20', '1,20']
  ])('%s is %s', (keys, line) => { expect(text(hand(keys)).replace(/ /g, '')).toBe(line.replace(/ /g, '')); });
  it('keeps a d that has a value', () => {
    const names = namesOf(['d = 3']);
    const typed = [...'/d'].reduce((state, c) => typeChar(state, c, names), hand('d'));
    expect(print(typeChar(typed, 'x', names).row, names).text.replace(/ /g, '')).toBe('d/(dx)');
  });
});

describe('secants and infinity (N2, K3)', () => {
  it.each([
    ['sec x', 'sec(x)'], ['sec^2 x', 'sec(x)^2'], ['sec2x', 'sec(2x)'], ['csc(pi/2)', 'csc(pi/2)'], ['cot^-1→1', 'acot(1)'], ['arcsec2', 'asec(2)'], ['2sec(1)', '2sec(1)'],
    ['inf', 'infinity'], ['infinity', 'infinity'], ['-infinity', '-infinity'], ['∞', 'infinity'], ['infinit', 'infinity i n i t'], ['inf⌫', 'i n f'], ['inf⌫inity', 'infinity'],
    ['int1⇆infinity⇆1/x^2', 'integral(1/x^2,1,infinity)'], ['int1⇆inf⇆1/t^2→→dt', 'integral(1/t^2,1,infinity,t)']
  ])('%s is %s', (keys, line) => { expect(text(hand(keys)).replace(/ /g, '')).toBe(line.replace(/ /g, '')); });
});

describe('the keypad', () => {
  const press = (...keys: string[]) => keys.reduce((state, key) => (key === '→' ? move(state, 1) : key === '⌫' ? backspace(state) : pressKey(state, key)), hand(''));
  it.each([
    [['x', 'y'], 'x y'], [['x', 'pi'], 'x pi'], [['1', '2'], '12'], [['2', 'x'], '2x'], [['x', '2'], 'x 2'], [['2', 'e', '+', '3'], '2 e+3'], [['x', '^2', '+', '1'], 'x^2+1'],
    [['2', '10^', '3'], '2*10^3'], [['e^', 'x', '+', '1'], 'e^x+1'], [['sin', 'x', ')', '^2'], 'sin(x)^2'], [['1', '/', '2', '→', '+'], '1/2+'], [['sqrt', '2'], 'sqrt(2)'],
    [['x', '^-1'], 'x^(-1)'], [['a', '_', '1', '→', 'x'], 'a_1 x'], [['x', '<='], 'x<='], [['e', 'x'], 'e x'],
    [['s', 'e', 'c', 'x'], 'sec(x)'], [['2', 'x', 'c', 'o', 't', '1'], '2x cot(1)'], [['a', 'r', 'c', 'c', 's', 'c', '2'], 'acsc(2)'], [['i', 'n', 'f'], 'infinity'], [['s', 'e'], 's e'], [['s', 'e', 'c', '⌫'], 's e']
  ])('%j is %s', (keys, line) => { expect(text(press(...keys))).toBe(line); });
  it.each([
    [['ans(0.3333333333333333)', '*', '3'], 'ans(0.3333333333333333)*3'], [['ans(-1.4142135623730951)', '^2'], 'ans(-1.4142135623730951)^2'], [['2', 'ans(0.3333333333333333)'], '2*ans(0.3333333333333333)'],
    [['x', 'ans(0.3333333333333333)'], 'x ans(0.3333333333333333)'], [['ans(1.5e+20)', '5'], 'ans(150000000000000000000)*5'], [['sqrt', 'ans(1.5e+20)'], 'sqrt(ans(150000000000000000000))'], [['1', '/', 'ans(1e-9)'], '1/ans(1e-9)'],
    [['ans(0.3333333333333333)', '(', 'x'], 'ans(0.3333333333333333)(x)'], [['ans(12.5)'], '12.5'], [['2', 'ans(5)'], '2*5'], [['ans(-2.5)', '^2'], '(-2.5)^2'], [['3', 'ans(-2)'], '3(-2)'],
    [['2', '→', 'ans(0.3333333333333333)', '⌫'], '2'], [['1', '+', 'ans(0.30000000000000004)', '⌫'], '1+']
  ])('with the result of another row, %j is %s', (keys, line) => { expect(text(press(...keys))).toBe(line); });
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
  it.each([
    ['|x - 1| + |x|', 'abs(x-1)+abs(x)'], ['||x| - 2|', 'abs(abs(x)-2)'], ['2|x|', '2abs(x)'], ['∣x∣', 'abs(x)'], ['$1,250.50 * 3', '1250.50*3'], ['(1,200)', '(1,200)'], ['max(1,200)', 'max(1,200)'],
    ['5 – 3 — 1 ‑ 1 － 1', '5-3-1-1-1'], ['x\u00a0+\u20091\u200b', 'x+1'], ['sin x', 'sin(x)'], ['sin^2 x', 'sin(x)^2'], ['log_2 8', 'log_2(8)'], ['ln x + 1', 'ln(x)+1'], ['f’(2)', "f'(2)"],
    ['arcsin(1)', 'asin(1)'], ['arcsec(2)', 'asec(2)'], ['∫(1/x^2, 1, ∞)', 'integral(1/x^2,1,infinity)'], ['inf', 'infinity'], ['sec^-1 2', 'asec(2)'], ['int(x^2, 0, 1)', 'integral(x^2,0,1)'], ['50％', '50%'],
    ['log10(100)', 'log_10(100)'], ['1/log10(x)^2', '1/log_10(x)^2'], ['log10', 'log(10)'], ['log(10)', 'log(10)'], ['cbrt(8)', 'nthroot(8,3)'], ['2cbrt(x+1)/3', '2nthroot(x+1,3)/3'], ['1/cbrt(x)', '1/nthroot(x,3)']
  ])('%s is %s', (from, line) => { expect(text(insertText(hand(''), from)).replace(/ /g, '')).toBe(line); });
  it('is a row for each line', () => {
    expect(linesOf('y = x²\r\n\n a = 3\u2028|x|')).toEqual(['y = x²', ' a = 3', '|x|']);
    expect(lineOf('y = x² − $1,000')).toBe('y=x^2-1000');
  });
});

it('keeps the older state as it was', () => {
  const first = hand('x^2+1');
  const line = text(first);
  hand('⌫⌫⌫/3', first);
  expect(text(first)).toBe(line);
  expect(rowAt(first.row, [])).toBe(first.row);
});
