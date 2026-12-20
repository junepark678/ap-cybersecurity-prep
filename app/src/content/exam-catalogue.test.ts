import { describe, expect, it } from 'vitest';
import {
  catalogueTree, CATALOGUE_VERSION, describeCatalogueProblem, formIdentity, formTitle, qualifiedFormTitle, readCatalogue
} from './exam-catalogue';
import { entryFor, readRepoJson } from './test-support';

type Json = Record<string, any>;

const mini = entryFor(readRepoJson('exams/fixtures/fx-mini/package.json'));
const full = { ...entryFor(readRepoJson('exams/fixtures/fx-full/package.json')), order: 1 };
/** What scripts/build.mjs writes for the two development fixtures. */
const good = (): Json => ({ schema_version: CATALOGUE_VERSION, exams: [{ ...mini }, { ...full }] });
const withExam = (change: Json): Json => ({ ...good(), exams: [{ ...mini, ...change }] });
const withoutField = (field: string): Json => { const { [field]: _gone, ...rest } = mini as unknown as Json; return { ...good(), exams: [rest] }; };

/** The sentence a person reads for a catalogue. */
function sentence(value: unknown): string {
  const reading = readCatalogue(value);
  if (reading.ok) throw new Error('expected the catalogue to be refused');
  return describeCatalogueProblem(reading.problems[0]);
}

describe('readCatalogue', () => {
  it('accepts the catalogue the build writes for the fixtures, with the 8 and 60 question counts', () => {
    const reading = readCatalogue(good());
    expect(reading).toEqual({ ok: true, exams: [mini, full] });
    expect(mini.question_count).toBe(8);
    expect(full.question_count).toBe(60);
  });

  it('keeps only the known fields of an exam', () => {
    const reading = readCatalogue(good());
    expect(reading.ok && Object.keys(reading.exams[0]).sort()).toEqual(['answers', 'hash', 'id', 'order', 'question_count', 'questions', 'title']);
  });

  const refusals: [string, unknown, string][] = [
    ['nothing at all', null, 'The exam catalogue is invalid at (whole file): the value must have type object.'],
    ['a string', 'catalogue', 'The exam catalogue is invalid at (whole file): the value must have type object.'],
    ['an array', [], 'The exam catalogue is invalid at (whole file): the value must have type object.'],
    ['no schema version', { exams: good().exams }, 'The exam catalogue is invalid at schema_version: the field schema_version is missing.'],
    ['object version', { ...good(), schema_version: { toString: null } }, 'The exam catalogue is invalid at schema_version: the value must have type number.'],
    ['another schema version', { ...good(), schema_version: 2 }, 'The exam catalogue is invalid at schema_version: the catalogue version 2 is not supported; expected 1.'],
    ['no exams', { schema_version: 1 }, 'The exam catalogue is invalid at exams: the field exams is missing.'],
    ['exams that is not a list', { schema_version: 1, exams: {} }, 'The exam catalogue is invalid at exams: the value must have type array.'],
    ['an empty list of exams', { schema_version: 1, exams: [] }, 'The exam catalogue is invalid at exams: the value is outside the allowed size or range.'],
    ['a stray top-level field', { ...good(), extra: 1 }, 'The exam catalogue is invalid at extra: the field extra is not allowed here.'],
    ['a null exam', { schema_version: 1, exams: [null] }, 'The exam catalogue is invalid at exams[0]: the value must have type object.'],
    ['a number for an exam', { schema_version: 1, exams: [mini, 7] }, 'The exam catalogue is invalid at exams[1]: the value must have type object.'],
    ['a list for an exam', { schema_version: 1, exams: [[]] }, 'The exam catalogue is invalid at exams[0]: the value must have type object.'],
    ['an exam with no question count', withoutField('question_count'), 'The exam catalogue is invalid at exams[0].question_count: the field question_count is missing.'],
    ['a question count that is text', withExam({ question_count: '8' }), 'The exam catalogue is invalid at exams[0].question_count: the value must have type integer.'],
    ['a question count that is not whole', withExam({ question_count: 7.5 }), 'The exam catalogue is invalid at exams[0].question_count: the value must have type integer.'],
    ['a question count of null', withExam({ question_count: null }), 'The exam catalogue is invalid at exams[0].question_count: the value must have type integer.'],
    ['a question count of zero', withExam({ question_count: 0 }), 'The exam catalogue is invalid at exams[0].question_count: the value is outside the allowed size or range.'],
    ['a negative question count', withExam({ question_count: -3 }), 'The exam catalogue is invalid at exams[0].question_count: the value is outside the allowed size or range.'],
    ['no title', withoutField('title'), 'The exam catalogue is invalid at exams[0].title: the field title is missing.'],
    ['a title that is not text', withExam({ title: 5 }), 'The exam catalogue is invalid at exams[0].title: the value must have type string.'],
    ['a blank title', withExam({ title: '  ' }), 'The exam catalogue is invalid at exams[0].title: the value is outside the allowed size or range.'],
    ['an id with capitals', withExam({ id: 'FX-Mini' }), 'The exam catalogue is invalid at exams[0].id: the value is not in the expected format.'],
    ['an id that is not text', withExam({ id: 3 }), 'The exam catalogue is invalid at exams[0].id: the value must have type string.'],
    ['a hash that is too short', withExam({ hash: 'abc' }), 'The exam catalogue is invalid at exams[0].hash: the value is not in the expected format.'],
    ['an order that is not a number', withExam({ order: 'first' }), 'The exam catalogue is invalid at exams[0].order: the value must have type integer.'],
    ['a script path that climbs out of exams/', withExam({ questions: 'exams/../app.js' }), 'The exam catalogue is invalid at exams[0].questions: the value is not in the expected format.'],
    ['a script path on another site', withExam({ answers: 'https://example.invalid/a.js' }), 'The exam catalogue is invalid at exams[0].answers: the value is not in the expected format.'],
    ['a script path that is protocol-relative', withExam({ questions: '//example.invalid/a.js' }), 'The exam catalogue is invalid at exams[0].questions: the value is not in the expected format.'],
    ['a script path with a query', withExam({ questions: 'exams/a.js?x=1' }), 'The exam catalogue is invalid at exams[0].questions: the value is not in the expected format.'],
    ['one file for questions and answers', withExam({ answers: mini.questions }), 'The exam catalogue is invalid at exams[0].answers: the questions file and the answers file must be different files.'],
    ['an answer-side field in an exam', withExam({ key: 'A' }), 'The exam catalogue is invalid at exams[0].key: the field key is not allowed here.'],
    ['the same exam twice', { schema_version: 1, exams: [mini, { ...mini }] }, 'The exam catalogue is invalid at exams[1].id: the exam id fx-mini is listed more than once.']
  ];
  for (const [name, value, message] of refusals) {
    it(`refuses ${name} with one readable sentence`, () => {
      expect(sentence(value)).toBe(message);
      // none of the ways a careless message shows through
      expect(message).not.toMatch(/\{|\}|undefined|NaN|\[object|Error:/);
    });
  }

  it('reports every problem, in file order, not only the first', () => {
    const reading = readCatalogue({ schema_version: 1, exams: [{ ...mini, question_count: 'x' }, null, { ...full, hash: 'no' }] });
    expect(reading.ok).toBe(false);
    expect(!reading.ok && reading.problems.map((problem) => problem.path)).toEqual(['exams[0].question_count', 'exams[1]', 'exams[2].hash']);
  });

  it('returns for any value instead of throwing', () => {
    for (const value of [undefined, 0, NaN, true, () => 1, Symbol('x'), Object.create(null), { exams: [Object.create(null)] }, { schema_version: 1, exams: [{ __proto__: null }] }])
      expect(() => readCatalogue(value)).not.toThrow();
  });
});

describe('programs, editions and display numbers (#341)', () => {
  const second = (change: Json = {}): Json => ({ ...mini, order: 2, program: 'second', program_title: 'Second Program', number: 1, ...change });
  const two = (): Json => ({ schema_version: CATALOGUE_VERSION, exams: [{ ...full, number: 1 }, second()] });

  it('accepts two programs that each have an exam 1, and keeps the optional fields', () => {
    const reading = readCatalogue(two());
    expect(reading.ok).toBe(true);
    if (!reading.ok) return;
    expect(reading.exams.map(formIdentity)).toEqual([
      { program: 'cyber', edition: '1', form: 'fx-full' }, { program: 'second', edition: '1', form: 'fx-mini' }]);
    expect(reading.exams.map(formTitle)).toEqual(['Practice Exam 1', 'Practice Exam 1']);
    expect(reading.exams.map(exam => qualifiedFormTitle(exam, reading.exams)))
      .toEqual(['Cybersecurity: Practice Exam 1', 'Second Program: Practice Exam 1']);
    expect(catalogueTree(reading.exams).map(program => [program.id, program.title, program.editions.map(edition => edition.exams.map(exam => exam.id))]))
      .toEqual([['cyber', 'Cybersecurity', [['fx-full']]], ['second', 'Second Program', [['fx-mini']]]]);
  });

  it('refuses two forms numbered alike in one program and edition, but not across editions', () => {
    expect(sentence({ ...two(), exams: [{ ...full, number: 1 }, { ...mini, number: 1 }] })).toContain('exams[1].number');
    const editions = readCatalogue({ ...two(), exams: [{ ...full, number: 1 }, { ...mini, number: 1, edition: '2', edition_title: 'Second edition' }] });
    expect(editions.ok).toBe(true);
    if (editions.ok) expect(editions.exams.map(exam => qualifiedFormTitle(exam, editions.exams)))
      .toEqual(['Cybersecurity, Edition 1: Practice Exam 1', 'Cybersecurity, Second edition: Practice Exam 1']);
  });

  it('checks each optional field', () => {
    for (const [change, path] of [
      [{ program: 'Not Kebab' }, 'program'], [{ edition: 7 }, 'edition'], [{ program_title: ' ' }, 'program_title'],
      [{ number: 0 }, 'number'], [{ number: 1.5 }, 'number'],
    ] as const) expect(sentence(withExam(change))).toContain(`exams[0].${path}`);
  });

  it('keeps the legacy forms\' order and names: an unqualified title in a one-program catalogue', () => {
    const released = [1, 2, 3, 4, 5].map(number => ({ ...mini, id: `exam-${number}`, order: number }));
    const reading = readCatalogue({ schema_version: CATALOGUE_VERSION, exams: released });
    expect(reading.ok && reading.exams.map(exam => qualifiedFormTitle(exam, reading.exams)))
      .toEqual([1, 2, 3, 4, 5].map(number => `Practice Exam ${number}`));
  });
});
