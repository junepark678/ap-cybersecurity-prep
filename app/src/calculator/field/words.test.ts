import { expect, it } from 'vitest';
import { read } from './read';
import { words } from './words';

it.each([
  ['x^2-4x+1', 'x squared minus 4 x plus 1'],
  ['y = 1/x', 'y equals 1 over x'],
  ['(x+1)/2', 'the fraction x plus 1, over 2, end fraction'],
  ['f(x) = sqrt(x)', 'f of x equals the square root of x, end root'],
  ['sin(x+1)', 'sine of, open paren x plus 1 close paren'],
  ['asin(x)', 'inverse sine of x'],
  ['asec(x)', 'inverse secant of x'],
  ['integral(csc(x), 1, infinity)', 'the integral from 1 to infinity of cosecant of x d x, end integral'],
  ['2pi r', '2 pi r'],
  ['a_1 <= abs(A)', 'a sub 1 is less than or equal to the absolute value of capital A, end absolute value'],
  ['1/()', 'the fraction 1, over blank, end fraction'],
  ['x^()', 'x to the power blank'],
  ['integral(x^2, 0, 1)', 'the integral from 0 to 1 of x squared d x, end integral'],
  ['integral(cos(t^2), 0, x)', 'the integral from 0 to x of cosine of, open paren t squared close paren d t, end integral'],
  ['derivative(x^2)', 'the derivative of x squared with respect to x, end derivative'],
  ["f'(2)+50%", 'f prime of 2 plus 50 percent'],
  ['sum(k, k, 1, 10)', 'the sum from k equals 1 to 10 of k, end sum'],
  ['derivative(x^3, 2)', 'the derivative of x cubed, at x equals 2, end derivative'],
  ['{x<0:-x,4}', 'piecewise: minus x, if x is less than 0; 4, otherwise; end piecewise'],
  ['e^(2x)', 'e to the power 2 x, end power'],
  ['xy(x+1)', 'x y open paren x plus 1 close paren'],
  ['log_2(x)', 'log sub 2 of x'],
  ['', '']
])('%s is said as %s', (text, said) => { expect(words(read(text).row)).toBe(said); });
