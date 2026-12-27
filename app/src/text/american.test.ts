import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

// The questions are written in American English, so the words around them are too: on the phone, in the Trainer and in
// the exam. Names in the code, keys and `{placeholders}` are no words a learner sees and keep the spelling they have.
const BRITISH = new RegExp(String.raw`\b(${[
  'practis(e|ed|es|ing)', 'colour(s|ed|ing|ful)?', 'licenc(e|es|ed|ing)', 'catalogues?', 'centr(e|es|ed)', 'grey',
  'favourites?', 'behaviours?', 'neighbours?', 'honours?', 'labour', 'programmes?', 'maths', 'whilst', 'learnt', 'metres?', 'litres?',
  'defence', 'offence', 'judgement', 'ageing', 'fulfil', 'enrol', 'cancelled', 'cancelling', 'labelled', 'labelling', 'travell(ed|ing|er)',
  'modell(ed|ing)', 'analys(e|ed|es|ing)', '(organ|recogn|summar|memor|minim|maxim|optim|custom|initial|normal|synchron|apolog|emphas|categor|prior' +
  'it|special|final|real|util|visual)is(e|ed|es|ing|ation)',
].join('|')})\b`, 'i');

/** The words without what is filled in or drawn as a name: `{colour}`, and a name between backticks. */
const shown = (value: string) => value.replace(/\{[^}]*\}/g, '').replace(/`[^`]*`/g, '');

function strings(value: unknown, at: string, found: [string, string][]) {
  if (typeof value === 'string') found.push([at, value]);
  else if (value && typeof value === 'object') for (const [key, inner] of Object.entries(value)) strings(inner, `${at}.${key}`, found);
}

describe('the words a learner sees are American', () => {
  it('in the Trainer and in the exam', () => {
    // Without the pages that show the parts to who builds them, and the names of symbols, which are their names.
    const modules = import.meta.glob<Record<string, unknown>>(['./*.ts', '!./*.test.ts', '!./*-lab.ts', '!./*gallery.ts', '!./symbols.ts'], { eager: true });
    const found: [string, string][] = [];
    for (const [file, module] of Object.entries(modules)) strings(module, file, found);
    expect(found.length).toBeGreaterThan(1000);
    expect(found.filter(([, value]) => BRITISH.test(shown(value)))).toEqual([]);
  });

  it('on the phone', () => {
    const folder = join(import.meta.dirname, '../../src-tauri/gen/android/app/src/main/res/values');
    const found = readdirSync(folder).filter(name => name.endsWith('.xml')).flatMap(name =>
      [...readFileSync(join(folder, name), 'utf8').matchAll(/<(?:string|item)\b[^>]*>([^<]*)<\//g)].map(([, value]) => [name, value!] as const));
    expect(found.length).toBeGreaterThan(200);
    expect(found.filter(([, value]) => BRITISH.test(value))).toEqual([]);
  });

  it('and the rule knows the spellings it is for', () => {
    for (const word of ['Practise', 'practised', 'Wallpaper colours', 'Licences', 'licence notices', 'exam catalogue', 'its centre marked'])
      expect(BRITISH.test(word), word).toBe(true);
    for (const word of ['Practice', 'practiced', 'colors', 'colored', 'central', 'Licenses', 'license', 'catalog', 'center', 'analysis', 'realistic', 'programs', 'meters'])
      expect(BRITISH.test(word), word).toBe(false);
  });
});
