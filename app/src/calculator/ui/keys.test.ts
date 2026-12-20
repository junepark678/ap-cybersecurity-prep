import { describe, expect, it } from 'vitest';
import { evaluateExpression } from '..';
import { calculatorText, ct } from '../../text/calculator';
import { applyKey, field, type EditKey } from './editing';
import { BLOCK_COLUMNS, FUNCTION_KEYS, keyGrid, NUMBER_KEYS } from './keys';

const ALL = [...FUNCTION_KEYS, ...NUMBER_KEYS];

describe('the scientific keypad (#347)', () => {
  it('gives every key a unique id and a spoken name from the catalogue', () => {
    expect(new Set(ALL.map(key => key.id)).size).toBe(ALL.length);
    for (const key of ALL) {
      expect(calculatorText[key.name]).toBeTruthy();
      expect(ct(key.name, key.nameValues)).not.toMatch(/[{}]/);
    }
  });

  it('types only ASCII, and shows the ASCII under every symbolic face (ADR 0004 sections 2 and 5)', () => {
    for (const key of ALL) {
      const action = key.action;
      if (action.kind === 'insert') expect(action.text).toMatch(/^[\x20-\x7e]+$/);
      if (action.kind === 'call') expect(action.name).toMatch(/^[a-z]+$/);
      if (!/^[\x20-\x7e]*$/.test(key.face)) expect(key.ascii, key.id).toMatch(/^[\x20-\x7e]+$/);
    }
  });

  it('calls only functions the evaluator knows, with the arguments it takes', () => {
    for (const key of FUNCTION_KEYS) {
      if (key.action.kind !== 'call') continue;
      const args = key.action.arguments === 2 ? '4,2' : '0.5';
      expect(evaluateExpression(`${key.action.name}(${args})`), key.id).toHaveProperty('value');
    }
  });

  it('lays both blocks out as one six-row grid of four columns each, the enter key across its block', () => {
    const grid = keyGrid();
    expect(grid).toHaveLength(6);
    for (const row of grid) expect(row).toHaveLength(2 * BLOCK_COLUMNS);
    expect(grid[0]!.map(key => key.id)).toEqual(['sin', 'cos', 'tan', 'pi', 'open', 'close', 'backspace', 'divide']);
    expect(grid[5]!.slice(BLOCK_COLUMNS).map(key => key.id)).toEqual(['enter', 'enter', 'enter', 'enter']);
    const placed = new Set(grid.flat().map(key => key.id));
    expect(placed.size).toBe(ALL.length);
  });

  it('stacks the number block under the function block as one twelve-row grid of four columns when the keypad is narrow', () => {
    const grid = keyGrid('stacked');
    expect(grid).toHaveLength(12);
    for (const row of grid) expect(row).toHaveLength(BLOCK_COLUMNS);
    expect(grid[5]!.map(key => key.id)).toEqual(['min', 'max', 'comma', 'equals']);
    expect(grid[6]!.map(key => key.id)).toEqual(['open', 'close', 'backspace', 'divide']);
    expect(grid[7]![0]!.id).toBe('digit-7');
    expect(grid[11]!.map(key => key.id)).toEqual(['enter', 'enter', 'enter', 'enter']);
    expect(new Set(grid.flat().map(key => key.id)).size).toBe(ALL.length);
  });

  it('builds a sample calculation from keys alone', () => {
    const byId = (id: string) => ALL.find(key => key.id === id)!.action as EditKey;
    const keys = ['sqrt', 'digit-2', 'right', 'square', 'plus', 'abs', 'minus', 'digit-3', 'right'].map(byId);
    const { text } = keys.reduce(applyKey, field('', 0, 0));
    expect(text).toBe('sqrt(2)^2+abs(-3)');
    expect(evaluateExpression(text)).toHaveProperty('value');
  });
});
