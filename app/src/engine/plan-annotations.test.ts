import { describe, expect, it } from 'vitest';
import {
  PLAN_ANNOTATION_LIMIT, PLAN_NOTE_LIMIT, planSurfaces, validAttemptAnnotations, validPlanAnnotations, validSurface, withoutAnnotations,
  type PlanAnnotation, type PlanSurfaces,
} from './plan-annotations';

// ADR 0006 (#452): the v1 payload a plan item keeps, checked by shape and by the attempt's limits.
const record = (order: number, anchor: Partial<PlanAnnotation['anchor']> = {}, extra: Partial<PlanAnnotation> = {}): PlanAnnotation => ({
  anchor: { startBlock: '0', endBlock: '0', start: 0, end: 4, ...anchor },
  style: { colour: 'yellow', underline: false }, note: '', order, ...extra,
});
const choiceItem: PlanSurfaces = { options: 4, passage: false };
const passageItem: PlanSurfaces = { options: 4, passage: true };
const writtenItem: PlanSurfaces = { options: 0, passage: false };
const payload = (scopes: Record<string, unknown>) => ({ v: 1, scopes });

describe('surfaces (ADR 0006)', () => {
  it('has a stem always, a choice per option letter of a choice item, and a passage only where the item has one', () => {
    expect(planSurfaces({ kind: 'choice' }, 4)).toEqual({ options: 4, passage: false });
    expect(planSurfaces({ kind: 'typed' }, 4)).toEqual({ options: 0, passage: false });
    expect(planSurfaces({ kind: 'choice', passage: [{ type: 'paragraph', text: 'P' }] }, 5)).toEqual({ options: 5, passage: true });
    expect(planSurfaces({ kind: 'choice', passage: null }, 4).passage).toBe(false);
    for (const key of ['stem', 'choice:A', 'choice:D']) expect(validSurface(key, choiceItem), key).toBe(true);
    for (const key of ['passage', 'choice:E', 'choice:a', 'choice:', 'choice:AB', 'directions', 'explanation', 'Stem', 'stem ']) {
      expect(validSurface(key, choiceItem), key).toBe(false);
    }
    expect(validSurface('passage', passageItem)).toBe(true);
    expect(validSurface('choice:A', writtenItem), 'a written item has no choices').toBe(false);
  });
});

describe('a v1 payload', () => {
  it('accepts records on its surfaces, a span across blocks of one surface, and an empty surface', () => {
    expect(validPlanAnnotations(payload({}), choiceItem)).toBe(true);
    expect(validPlanAnnotations(payload({
      stem: [record(1), record(2, { startBlock: '0', endBlock: '3', start: 2, end: 90 }, { style: { colour: 'pink', underline: true }, note: 'n' })],
      'choice:B': [record(3)], 'choice:C': [],
    }), choiceItem)).toBe(true);
    expect(validPlanAnnotations(payload({ passage: [record(1, { startBlock: '2', endBlock: '2' })] }), passageItem)).toBe(true);
  });

  it('refuses another version, another shape, an unknown surface, or a malformed record', () => {
    const bad: [string, unknown, PlanSurfaces?][] = [
      ['future version', { v: 2, scopes: {} }],
      ['no version', { scopes: {} }],
      ['extra field', { v: 1, scopes: {}, extra: true }],
      ['legacy shape', { v: 1, items: [] }],
      ['array scopes', { v: 1, scopes: [] }],
      ['null', null],
      ['passage without one', payload({ passage: [record(1)] })],
      ['choice beyond the options', payload({ 'choice:E': [record(1)] })],
      ['choice on a written item', payload({ 'choice:A': [record(1)] }), writtenItem],
      ['directions', payload({ directions: [record(1)] })],
      ['records not an array', payload({ stem: record(1) })],
      ['anchor carries a scope', payload({ stem: [{ ...record(1), anchor: { ...record(1).anchor, scope: 'P:x:stem' } }] })],
      ['empty span', payload({ stem: [record(1, { start: 4, end: 4 })] })],
      ['reversed span', payload({ stem: [record(1, { start: 5, end: 4 })] })],
      ['negative offset', payload({ stem: [record(1, { start: -1 })] })],
      ['fractional offset', payload({ stem: [record(1, { end: 4.5 })] })],
      ['nested block path', payload({ stem: [record(1, { startBlock: '2.0', endBlock: '2.0' })] })],
      ['padded block path', payload({ stem: [record(1, { startBlock: '01', endBlock: '01' })] })],
      ['blocks out of order', payload({ stem: [record(1, { startBlock: '2', endBlock: '1' })] })],
      ['choice past its one block', payload({ 'choice:A': [record(1, { startBlock: '0', endBlock: '1' })] })],
      ['unknown colour', payload({ stem: [record(1, {}, { style: { colour: 'green' as 'pink', underline: false } })] })],
      ['underline not boolean', payload({ stem: [record(1, {}, { style: { colour: 'blue', underline: 1 as unknown as boolean } })] })],
      ['long note', payload({ stem: [record(1, {}, { note: 'x'.repeat(PLAN_NOTE_LIMIT + 1) })] })],
      ['zero order', payload({ stem: [record(0)] })],
      ['missing note', payload({ stem: [{ anchor: record(1).anchor, style: record(1).style, order: 1 }] })],
    ];
    for (const [name, value, surfaces = choiceItem] of bad) expect(validPlanAnnotations(value, surfaces), name).toBe(false);
    expect(validPlanAnnotations(payload({ stem: [record(1, {}, { note: 'x'.repeat(PLAN_NOTE_LIMIT) })] }), choiceItem)).toBe(true);
  });
});

describe('an attempt\'s payloads together', () => {
  type Item = { response?: unknown; marked?: boolean; eliminated?: string[]; annotations?: unknown };
  const surfaces = (id: string) => id === 'gone' ? null : choiceItem;
  it('need each order once across every item, and 400 records at most', () => {
    const items: Record<string, Item> = {
      a: { response: 'A', annotations: payload({ stem: [record(1)], 'choice:A': [record(3)] }) },
      b: { response: null, annotations: payload({ stem: [record(2)] }) },
      c: { response: null },
    };
    expect(validAttemptAnnotations(items, surfaces)).toBe(true);
    expect(validAttemptAnnotations({ ...items, c: { annotations: payload({ stem: [record(3)] }) } }, surfaces), 'order 3 twice').toBe(false);
    expect(validAttemptAnnotations({ ...items, gone: { annotations: payload({}) } }, surfaces), 'an item the plan lacks').toBe(false);
    expect(validAttemptAnnotations({ ...items, c: { annotations: { v: 2, scopes: {} } } }, surfaces), 'one future payload').toBe(false);

    const full = Array.from({ length: PLAN_ANNOTATION_LIMIT }, (_, index) => record(index + 1));
    expect(validAttemptAnnotations({ a: { annotations: payload({ stem: full }) } }, surfaces)).toBe(true);
    expect(validAttemptAnnotations({ a: { annotations: payload({ stem: full }) }, b: { annotations: payload({ stem: [record(401)] }) } }, surfaces)).toBe(false);
  });

  it('are removed from every item together, and nothing else is', () => {
    const items: Record<string, Item> = { a: { response: 'A', marked: true, eliminated: ['B'], annotations: payload({}) }, b: { response: null, marked: false, eliminated: [] } };
    expect(withoutAnnotations(items)).toEqual({ a: { response: 'A', marked: true, eliminated: ['B'] }, b: { response: null, marked: false, eliminated: [] } });
  });
});
