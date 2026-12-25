// The Trainer's content schemas (ADR 0010 sections 3.1 to 3.5): the generated app validators give each shared sample
// the verdict tests/trainer/test_schemas.py asks Python for, and accept the compiled fxtrainer fixture.
import { readFileSync } from 'node:fs';
import { createContext, runInContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import type { TrainerIndex, TrainerPack } from './generated/trainer';
import {
  validateTrainerIndexShape,
  validateTrainerItemShape,
  validateTrainerPackShape,
  validateTrainerSheetShape,
  validateTrainerSkillsShape
} from './generated/validators';
import { checkMathText, checkTex } from './math';

const root = new URL('../../../', import.meta.url);
const read = (path: string) => readFileSync(new URL(path, root), 'utf8');
const validators = {
  item: validateTrainerItemShape,
  sheet: validateTrainerSheetShape,
  skills: validateTrainerSkillsShape,
  pack: validateTrainerPackShape,
  index: validateTrainerIndexShape
};

describe.each(Object.entries(validators))('trainer-%s samples', (schema, validate) => {
  const { samples } = JSON.parse(read(`schemas/trainer-samples/trainer-${schema}.json`)) as
    { samples: { name: string; valid: boolean; value: unknown }[] };
  it.each(samples)('$name: $valid', ({ valid, value }) => {
    expect(validate(value)).toBe(valid);
  });
});

describe('the compiled fxtrainer fixture', () => {
  // As the app loads content: a classic script that only assigns into APCY_DATA, under a CSP without eval.
  const context = createContext({ self: {} }, { codeGeneration: { strings: false, wasm: false } });
  const run = (file: string) => runInContext(read(`app/e2e/fixtures/trainer/compiled/${file}`), context);
  run('index.js');
  const data = (context as { self: { APCY_DATA: Record<string, unknown> } }).self.APCY_DATA;
  const index = data['trainer/index'] as TrainerIndex;

  it('registers an index and packs the validators accept, with TeX the app can draw', () => {
    expect(validateTrainerSkillsShape(JSON.parse(read('trainer/skills.json')))).toBe(true);
    expect(validateTrainerIndexShape(index)).toBe(true);
    let formulas = 0;
    const visit = (value: unknown): void => {
      if (typeof value === 'string') expect(checkMathText(value), value).toBeNull();
      if (typeof value !== 'object' || value === null) return;
      if ('tex' in value) {
        formulas += 1;
        expect(checkTex(value.tex as string), value.tex as string).toBeNull();
      }
      Object.values(value).forEach(visit);
    };
    for (const { id, file } of index.packs) {
      run(file);
      const pack = data[`trainer/pack/${id}`] as TrainerPack;
      expect(validateTrainerPackShape(pack), id).toBe(true);
      visit(pack);
    }
    expect(formulas).toBeGreaterThan(0);
  });
});
