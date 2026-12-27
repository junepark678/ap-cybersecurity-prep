import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import * as blocksWords from './blocks';
import * as calculatorWords from './calculator';
import * as calculatorFieldWords from './calculator-field';
import * as calculatorWorkspaceWords from './calculator-workspace';
import * as catalogueWords from './catalogue';
import * as fitWords from './fit';
import * as graphWords from './graph';
import * as mathWords from './math';
import * as referenceWords from './reference';
import * as trainerWords from './trainer';
import * as trainerChooseWords from './trainer-choose';
import * as trainerGoalsWords from './trainer-goals';
import * as trainerLicencesWords from './trainer-licences';
import * as trainerNextWords from './trainer-next';
import * as trainerPaperWords from './trainer-paper';
import * as trainerPacksWords from './trainer-packs';
import * as trainerProgressWords from './trainer-progress';
import * as trainerSetWords from './trainer-set';
import * as trainerSheetsWords from './trainer-sheets';
import * as trainerSkillsWords from './trainer-skills';
import * as trainerStartWords from './trainer-start';
import * as trainerSyncWords from './trainer-sync';

// The questions are written in American English, so the words around them are too: on the phone, in the Trainer and in
// the exam. Names in the code, keys and `{placeholders}` are no words a learner sees and keep the spelling they have.
const BRITISH = new RegExp(String.raw`\b(${[
  'practis(e|ed|es|ing)', 'colour(s|ed|ing|ful)?', 'licenc(e|es|ed|ing)', 'catalogues?', 'centr(e|es|ed)', 'grey',
  'favourites?', 'behaviours?', 'neighbours?', 'honours?', 'labour', 'programmes?', 'maths', 'whilst', 'learnt', 'metres?', 'litres?',
  'defence', 'offence', 'judgement', 'ageing', 'fulfil', 'enrol', 'cancelled', 'cancelling', 'labelled', 'labelling', 'travell(ed|ing|er)',
  'modell(ed|ing)', 'analys(e|ed|es|ing)',
  '(organ|recogn|summar|memor|minim|maxim|optim|custom|initial|normal|synchron|apolog|emphas|categor|priorit|special|final|real|util|visual)is(e|ed|es|ing|ation)',
].join('|')})\b`, 'i');

/** The words without what is filled in or drawn as a name: `{colour}`, and a name between backticks. */
const shown = (value: string) => value.replace(/\{[^}]*\}/g, '').replace(/`[^`]*`/g, '');

function strings(value: unknown, at: string, found: [string, string][]) {
  if (typeof value === 'string') found.push([at, value]);
  else if (value && typeof value === 'object') for (const [key, inner] of Object.entries(value)) strings(inner, `${at}.${key}`, found);
}

/** The modules of words a learner sees, by file. */
const MODULES: Record<string, unknown> = {
  blocks: blocksWords, calculator: calculatorWords, 'calculator-field': calculatorFieldWords, 'calculator-workspace': calculatorWorkspaceWords, catalogue: catalogueWords, fit: fitWords, graph: graphWords, math: mathWords, reference: referenceWords,
  trainer: trainerWords, 'trainer-choose': trainerChooseWords, 'trainer-goals': trainerGoalsWords, 'trainer-licences': trainerLicencesWords,
  'trainer-next': trainerNextWords, 'trainer-packs': trainerPacksWords, 'trainer-paper': trainerPaperWords, 'trainer-progress': trainerProgressWords, 'trainer-set': trainerSetWords, 'trainer-sheets': trainerSheetsWords,
  'trainer-skills': trainerSkillsWords, 'trainer-start': trainerStartWords, 'trainer-sync': trainerSyncWords,
};

describe('the words a learner sees are American', () => {
  it('in the Trainer and in the exam', () => {
    // Every module of words but the pages that show the parts to who builds them, and the names of symbols, which are their names.
    const files = readdirSync(import.meta.dirname).filter(name => /^[a-z-]+\.ts$/.test(name) && !/-lab\.ts$|gallery\.ts$|^symbols\.ts$/.test(name));
    expect(Object.keys(MODULES).sort()).toEqual(files.map(name => name.slice(0, -3)).sort());
    const found: [string, string][] = [];
    strings(MODULES, 'text', found);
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
