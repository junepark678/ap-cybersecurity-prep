// Referential checks that a JSON Schema cannot express. They mirror the package-level rules of
// `apcy validate` (tools/apcy/validate.py and blocks.py), so the app and the repository validator
// give the same verdict on the same package.
//
// What is deliberately absent, because the browser has no way to know it (ADR 0001 section 4):
//   - the exam hash is read, never computed, so a package that no longer matches its records is
//     caught by `apcy validate` and the build, not here;
//   - figure files are separate files; the build copies them and checks they exist (see figureSources).
import { t } from '../text/catalogue.ts';

export interface Problem { path: string; reason: string }

// The generated types close over the block grammar loosely (a block is `{ type }` plus the rest),
// so blocks and records are read as plain JSON here and the schema has already vouched for them.
type Json = Record<string, any>;

/** Join a parent path and a member, in the notation `apcy validate` prints: a.b[0].c */
export function child(parent: string, member: string | number): string {
  if (typeof member === 'number') return `${parent}[${member}]`;
  return parent ? `${parent}.${member}` : member;
}

/** Every block, with its path, descending into message and excerpt bodies. */
function* iterBlocks(blocks: unknown, field: string): Generator<[string, Json]> {
  if (!Array.isArray(blocks)) return;
  for (const [index, block] of blocks.entries()) {
    if (!block || typeof block !== 'object') continue;
    const here = child(field, index);
    yield [here, block as Json];
    if (block.type === 'message' || block.type === 'excerpt') yield* iterBlocks(block.body, child(here, 'body'));
  }
}

/** Row numbers a reader can cite in these blocks: log rows, and table rows when numbered. */
function rowNumbers(blocks: unknown): number[] {
  const numbers: number[] = [];
  for (const [, block] of iterBlocks(blocks, '')) {
    if (block.type === 'log') for (const row of block.rows ?? []) { if (Number.isInteger(row?.n)) numbers.push(row.n); }
    else if (block.type === 'table' && block.row_numbers) {
      const first = block.first_row ?? 1;
      if (Number.isInteger(first)) for (let index = 0; index < (block.rows?.length ?? 0); index += 1) numbers.push(first + index);
    }
  }
  return numbers;
}

/** Table widths, ascending log rows and first_row placement. */
function blockProblems(blocks: unknown, field: string): Problem[] {
  const problems: Problem[] = [];
  for (const [here, block] of iterBlocks(blocks, field)) {
    if (block.type === 'table') {
      const width = block.columns?.length ?? 0;
      for (const [index, row] of (block.rows ?? []).entries()) {
        if (Array.isArray(row) && row.length !== width)
          problems.push({ path: child(child(here, 'rows'), index), reason: t('rowWidth', { found: row.length, expected: width }) });
      }
      if ('first_row' in block && !block.row_numbers) problems.push({ path: child(here, 'first_row'), reason: t('firstRowNeedsNumbers') });
    } else if (block.type === 'log') {
      let previous = 0;
      for (const [index, row] of (block.rows ?? []).entries()) {
        const number = row?.n;
        if (Number.isInteger(number)) {
          if (number <= previous) problems.push({ path: child(child(child(here, 'rows'), index), 'n'), reason: t('rowsIncrease') });
          previous = number;
        }
      }
    }
  }
  return problems;
}

/** Row numbers must be unique across all blocks of one source. */
function uniqueRowProblems(blocks: unknown, field: string): Problem[] {
  const seen = new Set<number>();
  const problems: Problem[] = [];
  for (const number of rowNumbers(blocks)) {
    if (seen.has(number)) problems.push({ path: field, reason: t('rowRepeat', { number }) });
    seen.add(number);
  }
  return problems;
}

/** A figure's file is a separate file; this lists every figure the package points at. */
export function figureSources(value: unknown, path = ''): { path: string; src: string }[] {
  if (!value || typeof value !== 'object') return [];
  if (Array.isArray(value)) return value.flatMap((item, index) => figureSources(item, child(path, index)));
  const record = value as Json;
  const found = record.type === 'figure' && typeof record.src === 'string' ? [{ path: child(path, 'src'), src: record.src }] : [];
  return found.concat(Object.entries(record).flatMap(([name, item]) => figureSources(item, child(path, name))));
}

const parentCode = (code: string): string => (code.includes('.') ? code.slice(0, code.lastIndexOf('.')) : code);

function alignmentProblems(row: Json, prefix: string): Problem[] {
  const problems: Problem[] = [];
  if (parentCode(row.topic) !== row.unit) problems.push({ path: `${prefix}topic`, reason: t('alignTopic', { topic: row.topic, unit: row.unit }) });
  if (parentCode(row.lo) !== row.topic) problems.push({ path: `${prefix}lo`, reason: t('alignLo', { lo: row.lo, topic: row.topic }) });
  for (const [index, ek] of (row.ek as string[]).entries())
    if (parentCode(ek) !== row.lo) problems.push({ path: `${prefix}ek[${index}]`, reason: t('alignEk', { ek, lo: row.lo }) });
  if (parentCode(row.skill) !== String(row.skill_category))
    problems.push({ path: `${prefix}skill`, reason: t('alignSkill', { skill: row.skill, category: row.skill_category }) });
  return problems;
}

const partLabel = (part: Json): string => `${part.part}${part.sub ? `.${part.sub}` : ''}`;

/** Source ids, row citations, point totals and assessed unions, as `apcy validate` runs them. */
function scoringProblems(pack: Json): Problem[] {
  const problems: Problem[] = [];
  const scoring = pack.answers.scoring;
  const sources = new Map<string, Json>(pack.section2.sources.map((source: Json) => [source.id, source]));
  const totalLo = new Set<string>();
  const totalSkills = new Set<string>();
  const seenParts = new Set<string>();
  for (const [index, part] of (scoring.parts as Json[]).entries()) {
    const here = `answers.scoring.parts[${index}]`;
    const key = `${part.part}\u0000${part.sub}`;
    if (seenParts.has(key)) problems.push({ path: here, reason: t('partDuplicate', { part: partLabel(part) }) });
    seenParts.add(key);
    for (const lo of part.lo as string[]) totalLo.add(lo);
    if (part.skill) totalSkills.add(part.skill);
    const rules: Json[] = part.earn_rules ?? [];
    const earned = rules.reduce((sum, rule) => sum + (Number.isInteger(rule.points) ? rule.points : 0), 0);
    if (earned !== part.points) problems.push({ path: `${here}.points`, reason: t('pointsTotal', { points: part.points, earned }) });
    const ids = [...rules, ...(part.no_earn_rules ?? [])].map((rule: Json) => rule.id);
    if (ids.length !== new Set(ids).size) problems.push({ path: `${here}.earn_rules`, reason: t('ruleIdsRepeat') });
    for (const [rowIndex, citation] of (part.evidence_rows as Json[]).entries()) {
      const source = sources.get(citation.source);
      const where = `${here}.evidence_rows[${rowIndex}]`;
      if (!source) problems.push({ path: where, reason: t('evidenceSource', { source: citation.source }) });
      else if (!rowNumbers(source.blocks).includes(citation.row)) problems.push({ path: where, reason: t('evidenceRow', { row: citation.row, source: citation.source }) });
    }
  }
  const sameSet = (list: string[], set: Set<string>) => {
    const listed = new Set(list);
    return listed.size === set.size && [...listed].every((item) => set.has(item));
  };
  if (!sameSet(scoring.assessed_lo, totalLo)) problems.push({ path: 'answers.scoring.assessed_lo', reason: t('assessedLo') });
  if (!sameSet(scoring.assessed_skills, totalSkills)) problems.push({ path: 'answers.scoring.assessed_skills', reason: t('assessedSkills') });
  return problems;
}

function answerProblems(pack: Json): Problem[] {
  const problems: Problem[] = [];
  const answers = pack.answers;
  const expected: number[] = pack.section1.questions.map((question: Json) => question.number);
  for (const name of ['keys', 'explanations', 'alignment']) {
    const found = (answers[name] as Json[]).map((row) => row.number);
    if (found.length !== expected.length || found.some((number, index) => number !== expected[index]))
      problems.push({ path: `answers.${name}`, reason: t('numbersMismatch', { found: found.join(', '), expected: expected.join(', ') }) });
  }
  for (const [index, row] of (answers.explanations as Json[]).entries())
    problems.push(...blockProblems(row.explanation, `answers.explanations[${index}].explanation`));
  for (const [index, part] of (answers.scoring.parts as Json[]).entries())
    problems.push(...blockProblems(part.model_response, `answers.scoring.parts[${index}].model_response`));
  for (const [index, row] of (answers.alignment as Json[]).entries()) problems.push(...alignmentProblems(row, `answers.alignment[${index}].`));
  const visible = pack.section2.parts.map((part: Json) => [part.part, part.sub, part.points]);
  const scored = answers.scoring.parts.map((part: Json) => [part.part, part.sub, part.points]);
  if (JSON.stringify(visible) !== JSON.stringify(scored)) problems.push({ path: 'answers.scoring.parts', reason: t('scoringParts') });
  problems.push(...scoringProblems(pack));
  return problems;
}

/**
 * Referential checks on a package whose shape the schema has already accepted. `pack` is a question
 * part, with an `answers` member when the answers have been loaded.
 */
export function semanticProblems(pack: Json): Problem[] {
  const problems: Problem[] = [];
  for (const section of ['section1', 'section2']) problems.push(...blockProblems(pack[section].directions, `${section}.directions`));

  const stimuli = new Map<string, Json>();
  for (const [index, stimulus] of (pack.section1.stimuli as Json[]).entries()) {
    if (stimuli.has(stimulus.id)) problems.push({ path: `section1.stimuli[${index}].id`, reason: t('stimulusDuplicate', { id: stimulus.id }) });
    stimuli.set(stimulus.id, stimulus);
    problems.push(...blockProblems(stimulus.blocks, `section1.stimuli[${index}].blocks`));
  }

  const used = new Set<string>();
  for (const [index, question] of (pack.section1.questions as Json[]).entries()) {
    const here = `section1.questions[${index}]`;
    const number: number = question.number;
    if (number !== index + 1) problems.push({ path: `${here}.number`, reason: t('questionNumber', { expected: index + 1, found: number }) });
    const expectedId = `${pack.exam}-q${String(number).padStart(2, '0')}`;
    if (question.id !== expectedId) problems.push({ path: `${here}.id`, reason: t('questionId', { expected: expectedId }) });
    const slot = question.stimulus;
    const ref: string | null = slot && typeof slot === 'object' && 'ref' in slot ? slot.ref : null;
    if (ref !== null) {
      if (!stimuli.has(ref)) problems.push({ path: `${here}.stimulus.ref`, reason: t('stimulusDangling', { id: ref }) });
      else used.add(ref);
    }
    // layout is a rendering hint: a shared set is always split, a question with no stimulus is always
    // single, and an inline stimulus (a log or a table, say) may go either way.
    const inline = slot && typeof slot === 'object' && 'blocks' in slot;
    const allowed = ref !== null ? ['split'] : inline ? ['single', 'split'] : ['single'];
    if (!allowed.includes(question.layout))
      problems.push({ path: `${here}.layout`, reason: t(allowed.length === 2 ? 'layoutEither' : allowed[0] === 'split' ? 'layoutSplit' : 'layoutSingle', { found: question.layout }) });
    problems.push(...blockProblems(question.stem, `${here}.stem`));
    for (const [letter, option] of Object.entries(question.options)) problems.push(...blockProblems(option, `${here}.options.${letter}`));
    if (inline) problems.push(...blockProblems(slot.blocks, `${here}.stimulus.blocks`));
  }
  for (const id of stimuli.keys()) if (!used.has(id)) problems.push({ path: 'section1.stimuli', reason: t('stimulusUnused', { id }) });

  const section2 = pack.section2;
  const seenSources = new Set<string>();
  for (const [index, source] of (section2.sources as Json[]).entries()) {
    if (seenSources.has(source.id)) problems.push({ path: `section2.sources[${index}].id`, reason: t('sourceDuplicate', { id: source.id }) });
    seenSources.add(source.id);
    problems.push(...blockProblems(source.blocks, `section2.sources[${index}].blocks`));
    problems.push(...uniqueRowProblems(source.blocks, `section2.sources[${index}].blocks`));
  }
  const seenParts = new Set<string>();
  for (const [index, part] of (section2.parts as Json[]).entries()) {
    problems.push(...blockProblems(part.prompt, `section2.parts[${index}].prompt`));
    const key = `${part.part}\u0000${part.sub}`;
    if (seenParts.has(key)) problems.push({ path: `section2.parts[${index}]`, reason: t('partDuplicate', { part: partLabel(part) }) });
    seenParts.add(key);
  }
  if (pack.answers) problems.push(...answerProblems(pack));
  return problems;
}
