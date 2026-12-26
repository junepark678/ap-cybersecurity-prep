import { describe, expect, it } from 'vitest';
import { blockText } from './blocks';
import { calculatorText } from './calculator';
import { calculatorLabText } from './calculator-lab';
import { text } from './catalogue';

// R14: no owner marks anywhere in the app's words. `apcy guard` refuses the spelled-out marks anywhere under app/,
// this file included, and in the built output, so this adds only what it does not catch: the bare abbreviation as
// a word of its own.
const MARKS = /AP\s*®|\bAP\b/i;
// R11 (UI-DEV-03): no administrative entry step is named anywhere.
const ENTRY_STEPS = /sign[ -]?in|log[ -]?in|check[ -]?in|room code|start code|pledge|proctor/i;

describe('the text catalogue', () => {
  const all = Object.entries({ ...text, ...blockText });

  it('carries no owner mark (R14)', () => {
    expect(all.filter(([, value]) => MARKS.test(value))).toEqual([]);
  });

  it('names no sign-in, check-in, code, pledge or proctor step (R11)', () => {
    expect(all.filter(([, value]) => ENTRY_STEPS.test(value))).toEqual([]);
  });

  it('keeps the window title neutral', () => {
    expect(text.windowTitle).toBe('Practice Exam');
    expect(text.practiceExamTitle).toBe('Practice Exam {number}');
  });
});

describe('the calculator words (#347)', () => {
  // No vendor or exam-owner mark (the room protocol), and no claim about scores: the calculator only computes.
  const VENDOR = /graphing calculator by|\bTI-?\d|casio|scor(e|ing)/i;
  const all = Object.entries({ ...calculatorText, ...calculatorLabText });

  it('carries no owner or vendor mark and no score claim', () => {
    expect(all.filter(([, value]) => MARKS.test(value) || VENDOR.test(value))).toEqual([]);
  });

  it('names no sign-in, check-in, code, pledge or proctor step (R11)', () => {
    expect(all.filter(([, value]) => ENTRY_STEPS.test(value))).toEqual([]);
  });
});
