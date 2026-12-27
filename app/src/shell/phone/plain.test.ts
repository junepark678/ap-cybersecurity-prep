import { readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { expect, it } from 'vitest';
import { parse } from 'yaml';
import { plainWords } from './plain';

it.each([
  [String.raw`Take \(|u|\) as \(u\).`, 'Take |u| as u.'],
  [String.raw`Use \(\sqrt{x^{2}} = x\) on the left.`, 'Use √(x²) = x on the left.'],
  [String.raw`Divide \(a_{n}\) by \(a_{n+1}\).`, 'Divide aₙ by aₙ₊₁.'],
  [String.raw`Put \(\frac{dx}{d\theta}\) on top, \(\frac{\infty}{\infty}\) or \(\frac{x+1}{2}\).`, 'Put dx/dθ on top, ∞/∞ or (x+1)/2.'],
  [String.raw`Square the gap: \(\pi (R - r)^{2}\), \(2\pi r\).`, 'Square the gap: π(R − r)², 2πr.'],
  [String.raw`Add \(\int v\,du\), forget \(\ln b\) in \(b^{x}\) or \(e^{kt}\), take \(f''\).`, 'Add ∫ v du, forget ln b in bˣ or e^(kt), take f′′.'],
  ['Read the clause as a sentence, half-done.', 'Read the clause as a sentence, half-done.'],
])('reads %s', (words, plain) => {
  expect(plainWords(words)).toBe(plain);
});

it('leaves no markup in the name of any trap of the bank', () => {
  const root = resolve(import.meta.dirname, '../../../../trainer/content');
  const sheets = readdirSync(root, { recursive: true, encoding: 'utf8' }).filter(name => name.endsWith('sheet.yaml'));
  const names = sheets.flatMap(name => (parse(readFileSync(resolve(root, name), 'utf8')) as { traps?: { wrong: string }[] }).traps ?? []).map(({ wrong }) => wrong);
  expect(names.length).toBeGreaterThan(300);
  const formulas = names.filter(name => name.includes('\\('));
  expect(formulas.length).toBeGreaterThan(20);
  for (const name of names) expect(plainWords(name)).not.toMatch(/[\\{}^_$*`]/);
});
