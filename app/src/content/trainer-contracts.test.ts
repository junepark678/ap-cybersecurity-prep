import { readdirSync, readFileSync } from 'node:fs';
import { createContext, runInContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import {
  validateTrainerIndexShape,
  validateTrainerItemShape,
  validateTrainerPackShape,
  validateTrainerSheetShape,
  validateTrainerSkillsShape
} from './generated/validators';

const root = new URL('../../../', import.meta.url);
const read = (path: string) => JSON.parse(readFileSync(new URL(path, root), 'utf8')) as unknown;
const validators = {
  'trainer-index': validateTrainerIndexShape,
  'trainer-item': validateTrainerItemShape,
  'trainer-pack': validateTrainerPackShape,
  'trainer-sheet': validateTrainerSheetShape,
  'trainer-skills': validateTrainerSkillsShape
};

describe('Trainer schema samples match Python verdict fixtures', () => {
  for (const [schema, validate] of Object.entries(validators)) {
    it(`${schema} valid and invalid samples`, () => {
      expect(validate(read(`schemas/samples/trainer/${schema}.valid.json`))).toBe(true);
      const invalidSamples = readdirSync(new URL('../../../schemas/samples/trainer/', import.meta.url))
        .filter(name => name.startsWith(`${schema}.invalid`));
      expect(invalidSamples.length).toBeGreaterThan(0);
      for (const sample of invalidSamples)
        expect(validate(read(`schemas/samples/trainer/${sample}`)), sample).toBe(false);
    });
  }

  it('uses the contract item id examples consistently', () => {
    const file = read('schemas/samples/trainer/trainer-item.valid.json') as { items: { id: string }[] };
    for (const id of ['cy-3-4-s01', 'bc-u3-chain-t1m-017', 'sat-rw-i-01-s01', 'sat-m-a-01-d01', 'x-fx-trainer-001']) {
      file.items[0].id = id;
      expect(validateTrainerItemShape(file), id).toBe(true);
    }
    for (const id of ['cy-3-4-s1', 'bc-u3-chain-t1m-17', 'x-fx-trainer-01', 'x-fx-trainer-001-extra']) {
      file.items[0].id = id;
      expect(validateTrainerItemShape(file), id).toBe(false);
    }
  });

  it('registers compiled index and pack data under the existing CSP-safe APCY_DATA mechanism', () => {
    const registry: Record<string, unknown> = {};
    const context = createContext({ self: { APCY_DATA: registry } },
      { codeGeneration: { strings: false, wasm: false } } as never);
    runInContext(readFileSync(new URL('../../e2e/fixtures/trainer/index.js', import.meta.url), 'utf8'), context);
    expect(validateTrainerIndexShape(registry['trainer/index'])).toBe(true);
    for (const program of ['cy', 'bc', 'sat-rw', 'sat-math']) {
      runInContext(readFileSync(new URL(`../../e2e/fixtures/trainer/packs/fx-trainer-${program}.js`, import.meta.url), 'utf8'), context);
      expect(validateTrainerPackShape(registry[`trainer/pack/fx-trainer-${program}`])).toBe(true);
    }
  });
});
