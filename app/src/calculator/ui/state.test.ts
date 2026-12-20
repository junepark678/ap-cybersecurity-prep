import { describe, expect, it } from 'vitest';
import { LIMITS } from '../limits';
import {
  canAddExpression, freshState, nextExpressionId, policyModes, readCalculatorState, STATE_VERSION, type CalculatorState
} from './state';

const stored = (patch: Record<string, unknown> = {}): Record<string, unknown> => ({
  v: 1, angle: 'degrees', mode: 'scientific',
  expressions: [{ id: 'e1', text: 'a=2', visible: true }, { id: 'e4', text: 'a^2', visible: false }],
  viewport: null, tables: [], ...patch
});

describe('the stored calculator state (ADR 0004 section 5)', () => {
  it('maps each module policy to the modes it allows, first the one a fresh calculator opens in', () => {
    expect(policyModes('off')).toEqual([]);
    expect(policyModes('scientific')).toEqual(['scientific']);
    expect(policyModes('graphing')).toEqual(['graphing']);
    expect(policyModes('switchable')).toEqual(['scientific', 'graphing']);
  });

  it('opens fresh with one empty expression and no reset when nothing is stored', () => {
    for (const value of [undefined, null]) {
      const reading = readCalculatorState(value, ['graphing']);
      expect(reading.reset).toBe(false);
      expect(reading.state).toEqual({
        v: STATE_VERSION, angle: 'radians', mode: 'graphing', expressions: [{ id: 'e1', text: '', visible: true }],
        viewport: null, tables: []
      });
    }
  });

  it('reads the exact version 1 shape back unchanged, holding source text only', () => {
    const value = stored({ viewport: { xMin: -10 }, tables: [{ any: 'shape' }] });
    const reading = readCalculatorState(value, ['scientific', 'graphing']);
    expect(reading.reset).toBe(false);
    expect(reading.state).toEqual(value);
    expect(Object.keys(reading.state).sort()).toEqual(['angle', 'expressions', 'mode', 'tables', 'v', 'viewport']);
  });

  it.each([
    ['another version', stored({ v: 2 })],
    ['a missing key', (() => { const value = stored(); delete value.tables; return value; })()],
    ['an extra key', stored({ results: ['4'] })],
    ['an unknown angle unit', stored({ angle: 'gradians' })],
    ['an unknown mode', stored({ mode: 'matrix' })],
    ['an expression with an extra key', stored({ expressions: [{ id: 'e1', text: '1', visible: true, value: 1 }] })],
    ['an expression with a bad id', stored({ expressions: [{ id: 'e 1', text: '1', visible: true }] })],
    ['two expressions with one id', stored({ expressions: [{ id: 'e1', text: '1', visible: true }, { id: 'e1', text: '2', visible: true }] })],
    ['a non-boolean visibility', stored({ expressions: [{ id: 'e1', text: '1', visible: 'yes' }] })],
    ['a viewport that is not an object', stored({ viewport: [1, 2] })],
    ['tables that are not a list', stored({ tables: {} })],
    ['a value that is not an object', 'v1:2+2']
  ])('replaces %s with a fresh state and reports the reset', (_, value) => {
    const reading = readCalculatorState(value, ['scientific']);
    expect(reading.reset).toBe(true);
    expect(reading.state).toEqual(freshState(['scientific']));
  });

  it('keeps the expressions and opens the allowed mode when the stored mode is not allowed', () => {
    const reading = readCalculatorState(stored({ mode: 'graphing' }), ['scientific']);
    expect(reading.reset).toBe(false);
    expect(reading.state.mode).toBe('scientific');
    expect(reading.state.expressions.map(item => item.text)).toEqual(['a=2', 'a^2']);
  });

  it('shows one empty expression for a stored empty list', () => {
    expect(readCalculatorState(stored({ expressions: [] }), ['scientific']).state.expressions).toEqual([{ id: 'e1', text: '', visible: true }]);
  });

  it('numbers new ids past every e<n> id, so an id is never reused', () => {
    expect(nextExpressionId([])).toBe('e1');
    expect(nextExpressionId([{ id: 'e1', text: '', visible: true }, { id: 'e9', text: '', visible: true }, { id: 'custom', text: '', visible: true }])).toBe('e10');
  });

  it('stops adding at the row limit', () => {
    const at = (count: number): CalculatorState => ({
      ...freshState(['scientific']), expressions: Array.from({ length: count }, (_, index) => ({ id: `e${index + 1}`, text: '', visible: true }))
    });
    expect(canAddExpression(at(LIMITS.maxRows - 1))).toBe(true);
    expect(canAddExpression(at(LIMITS.maxRows))).toBe(false);
  });
});
