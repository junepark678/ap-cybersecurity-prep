import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { TOKENS } from './tokens';
import { TRAINER_TOKENS, trainerTokensCss } from './trainer-tokens';

const value = (name: string) => [...TOKENS, ...TRAINER_TOKENS].find(token => token.name === name)!.value;
const luminance = (hex: string) => {
  const [r, g, b] = [1, 3, 5].map(at => Number.parseInt(hex.slice(at, at + 2), 16) / 255).map(s => s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const contrast = (a: string, b: string) => {
  const [light, dark] = [luminance(value(a)), luminance(value(b))].sort((x, y) => y - x);
  return (light + 0.05) / (dark + 0.05);
};

describe('the Trainer tokens', () => {
  it('are what the committed stylesheet says', () => {
    expect(readFileSync(resolve(import.meta.dirname, 'trainer-tokens.css'), 'utf8')).toBe(trainerTokensCss());
  });

  it('keep text at 4.5:1 and control outlines at 3:1 on every ground they are drawn on', () => {
    for (const ground of ['--colour-page', '--trainer-quiet']) for (const ink of ['--trainer-ink-quiet', '--colour-accent-pressed'])
      expect(contrast(ink, ground), `${ink} on ${ground}`).toBeGreaterThanOrEqual(4.5);
    for (const ground of TRAINER_TOKENS.map(({ name }) => name).filter(name => name.includes('-soft')))
      expect(contrast('--colour-ink', ground), `--colour-ink on ${ground}`).toBeGreaterThanOrEqual(4.5);
    for (const [ink, soft] of [['--trainer-right', '--trainer-right-soft'], ['--colour-danger', '--trainer-wrong-soft']])
      for (const ground of ['--colour-page', soft]) expect(contrast(ink, ground), `${ink} on ${ground}`).toBeGreaterThanOrEqual(4.5);
    expect(contrast('--colour-page', '--colour-accent')).toBeGreaterThanOrEqual(4.5);
    for (const mark of ['--trainer-edge-ink', '--trainer-band-shaky', '--trainer-band-building', '--trainer-band-solid'])
      expect(contrast(mark, '--colour-page'), mark).toBeGreaterThanOrEqual(3);
  });
});
