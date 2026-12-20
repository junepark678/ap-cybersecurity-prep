import { describe, expect, it } from 'vitest';
import { evaluateExpression, evaluateRows, type Failure } from '..';
import { describeOutput, failurePlace, failureTitle, formatValue, variableName } from './format';

describe('result formatting (#347)', () => {
  it.each([
    [0, '0'], [-0, '0'], [0.1 + 0.2, '0.3'], [1 / 3, '0.333333333333'], [2 ** 10, '1024'], [-2.5, '-2.5'],
    [123456789012, '123456789012'], [1e12, '1e12'], [1.5e15, '1.5e15'], [-2.5e-7, '-2.5e-7'], [0.000001, '0.000001'],
    [Math.PI, '3.14159265359']
  ])('shows %s as %s, in syntax the evaluator reads back', (value, shown) => {
    expect(formatValue(value)).toBe(shown);
    const back = evaluateExpression(shown);
    expect('value' in back && Math.abs(back.value - value) <= Math.abs(value) * 1e-11).toBe(true);
  });

  it('describes a value, a variable, a function definition, a blank row and a failure', () => {
    const rows = [
      { id: 'a', text: 'a=2' }, { id: 'b', text: 'a^2' }, { id: 'c', text: 'f(x)=x+1' }, { id: 'd', text: '' }, { id: 'e', text: '1/0' }
    ];
    const outputs = evaluateRows(rows);
    expect(outputs.map((output, index) => describeOutput(output, rows[index]!.text))).toEqual([
      'a = 2', '= 4', 'Defines f(x)', '', `Division by zero. ${(outputs[4]!.result as Failure).message}`
    ]);
  });

  it('titles every diagnostic code, falling back to a shared title', () => {
    expect(failureTitle('syntax')).toBe('Check the syntax');
    expect(failureTitle('unknownName')).toBe('Unknown name');
    expect(failureTitle('nonReal' as never)).toBe('No result');
  });

  it('says where a failure points, from character 1', () => {
    const failure = (start: number, end: number): Failure => ({ code: 'syntax', span: { start, end }, message: '' });
    expect(failurePlace(failure(2, 3), '1+*2')).toBe('Problem at character 3.');
    expect(failurePlace(failure(0, 4), 'sinx(1)')).toBe('Problem at characters 1 to 4.');
    expect(failurePlace(failure(3, 3), '1+(')).toBe('Problem at the end of the expression.');
  });

  it('reads the name a variable definition defines', () => {
    expect(variableName(' rate_2 = 3')).toBe('rate_2');
    expect(variableName('2+2')).toBeNull();
  });
});
