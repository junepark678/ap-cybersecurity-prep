import { validNumericKey } from '../contracts/route-keys';
import { AB_STRANDS, AB_UNITS, EXAM_PROFILES } from './generated/profiles';
import {
  validateVersionedAnswersShape, validateVersionedManifestShape, validateVersionedPlanShape,
  validateVersionedQuestionsShape, validateVersionedRouteKeysShape
} from './generated/validators';
import type { VersionedAnswers } from './generated/versioned-answers';
import type { VersionedQuestions } from './generated/versioned-questions';
import type { VersionedManifest } from './generated/versioned-manifest';
import type { VersionedPlan } from './generated/versioned-plan';
import { ENVELOPE_FORMAT, scriptSource, type ExamDataSource } from './loader';
import { checkMathText, checkTex, type MathProblem } from './math';

export interface VersionedProblem { code: string; path: string }

type Plan = VersionedManifest['plan'];
type Profile = VersionedManifest['profile'];
type Item = Plan['modules'][number]['items'][number];
type Route = Extract<Plan['slots'][number], { type: 'route' }>;
type AssetKind = keyof VersionedManifest['asset_hashes'];
type QuestionItem = VersionedQuestions['items'][number];
/** A content block of a v2 stem, as the generated schema types spell it. */
export type VersionedBlock = QuestionItem['stem'][number];
/** A written part of a paper item (#360): its letter, which is its identity, and its own stem. */
export type VersionedPart = NonNullable<QuestionItem['parts']>[number];

/**
 * An item's written parts by letter: the manifest names them, and a question asset or an authoring plan holds each
 * part's stem (#360). Undefined for an item without parts.
 */
export function partLetters(item: { parts?: readonly (string | { part: string })[] }): string[] | undefined {
  return item.parts?.map(part => typeof part === 'string' ? part : part.part);
}

/** The letter a written part must have at `index`: a, b, c and on, in order (#360). */
export const partLetter = (index: number) => String.fromCharCode(97 + index);

function isScorable(item: Pick<Item, 'kind' | 'pretest'>): boolean {
  return (item.kind === 'choice' || item.kind === 'numeric') && !item.pretest;
}

const sameSequence = (a: readonly string[], b: readonly string[]) => a.length === b.length && a.every((id, i) => id === b[i]);

/** Resolved against the manifest so answer validation works without loading the question asset. */
function checkRubricFeedback(item: Item, scoring: NonNullable<VersionedAnswers['items'][string]['scoring']>, path: string, profile: Profile) {
  const { criteria, feedback } = scoring;
  if (!feedback) return;
  const { parts } = feedback;
  const where = `${path}.scoring.feedback`;
  if (item.kind !== 'paper' || item.pretest || !item.parts ||
      !sameSequence(item.parts, parts.map(part => part.part)))
    throw new VersionedDataError('rubric.feedback-parts', `${where}.parts`);
  if (!criteria || !sameSequence(criteria.map(criterion => criterion.id), parts.flatMap(part => part.criteria.map(criterion => criterion.id))))
    throw new VersionedDataError('rubric.feedback-criteria', `${where}.parts`);
  if (criteria.reduce((total, criterion) => total + criterion.points, 0) !== scoring.points)
    throw new VersionedDataError('rubric.feedback-points', where);

  for (const part of parts) {
    const partPath = `${where}.parts.${part.part}`;
    if (profile.calculus_strand_scope === 'ab' && !AB_UNITS.includes(part.unit))
      throw new VersionedDataError('profile.unit', `${partPath}.unit`);
    const groups = [...new Set(part.criteria.map(criterion => criterion.skill_group))];
    if (!sameSequence(groups, part.skill_groups)) throw new VersionedDataError('rubric.feedback-skills', `${partPath}.skill_groups`);
    for (const criterion of part.criteria) {
      const examplePath = `${partPath}.criteria.${criterion.id}.examples`;
      const { earning, not_earning: nonEarning } = criterion.examples;
      const earnedResponse = earning.response.trim();
      const unearnedResponse = nonEarning.response.trim();
      if (!earnedResponse || !unearnedResponse || earnedResponse === unearnedResponse)
        throw new VersionedDataError('rubric.feedback-examples', examplePath);
      for (const [kind, example, prefix] of [['earning', earning, 'Earned:'], ['not_earning', nonEarning, 'Not earned:']] as const) {
        if (!example.verdict.startsWith(prefix) || !example.verdict.slice(prefix.length).trim())
          throw new VersionedDataError('rubric.feedback-verdict', `${examplePath}.${kind}.verdict`);
        for (const field of ['response', 'verdict'] as const) {
          const problem = checkMathText(example[field]);
          if (problem) throw new VersionedDataError(problem.code, `${examplePath}.${kind}.${field}`);
        }
      }
    }
  }
}

function checkPlanSemantics(plan: Plan | VersionedPlan, profile: Profile): VersionedProblem[] {
  const problems: VersionedProblem[] = [];
  const report = (code: string, path: string) => { problems.push({ code, path }); };
  for (const program of ['calculus-ab', 'calculus-bc']) {
    if ((plan.program === program) !== (profile.id === `${program}/1`)) {
      report('profile.program', 'program');
      break;
    }
  }
  const modules = new Map(plan.modules.map(module => [module.id, module]));
  if (modules.size !== plan.modules.length) report('module.duplicate-id', 'modules');
  if (/^exam-[0-9]+$/.test(plan.form)) report('form.reserved', 'form');
  if (plan.modules.reduce((count, module) => count + module.items.length, 0) > profile.max_form_items)
    report('profile.form-size', 'modules');

  const positions = new Map<string, number>();
  const alternatives = new Set<string>();
  for (const [index, slot] of plan.slots.entries()) {
    const ids = slot.type === 'module' ? [slot.module] : slot.type === 'route' ? [slot.lower, slot.upper] : [];
    if (slot.type === 'route') {
      alternatives.add(slot.lower);
      alternatives.add(slot.upper);
    }
    for (const id of ids) {
      if (!modules.has(id)) report('module.unknown', `slots[${index}]`);
      if (positions.has(id)) report('module.duplicate', `modules.${id}`);
      positions.set(id, index);
    }
  }

  const seenItems = new Set<string>();
  for (const module of plan.modules) {
    const path = `modules.${module.id}`;
    const position = positions.get(module.id);
    if (position === undefined) report('module.orphan', path);
    for (const included of module.includes) {
      const target = positions.get(included);
      if (!modules.has(included) || alternatives.has(included) || target === undefined || position === undefined || target >= position)
        report('module.includes', `${path}.includes`);
    }
    for (const [index, line] of module.directions.entries()) {
      const problem = checkMathText(line);
      if (problem) report(problem.code, `${path}.directions[${index}]`);
    }
    const { calculator, reference } = module.tools;
    if (!profile.policies.review.includes(module.review)) report('profile.policy', `${path}.review`);
    if (!profile.policies.calculator.includes(calculator.mode)) report('profile.policy', `${path}.calculator`);
    if (!profile.policies.onEnter.includes(calculator.onEnter)) report('profile.policy', `${path}.onEnter`);
    if (!profile.policies.reference.includes(reference)) report('profile.policy', `${path}.reference`);

    const expectedId = new RegExp(`^${plan.form}-${module.id}-q[0-9]{2,3}$`);
    // A handwritten question's number heads its response booklet pages (#360): unique among a module's paper items. A
    // manifest's item summaries carry no number; the compiler has checked them.
    const paperNumbers = new Set<number>();
    for (const item of module.items as readonly (Item | VersionedPlan['modules'][number]['items'][number])[]) {
      const itemPath = `${path}.items.${item.id}`;
      if (!expectedId.test(item.id)) report('item.id', itemPath);
      if (seenItems.has(item.id)) report('item.duplicate', itemPath);
      if (item.kind === 'paper' && 'number' in item && typeof item.number === 'number') {
        if (paperNumbers.has(item.number)) report('item.number', `${itemPath}.number`);
        paperNumbers.add(item.number);
      }
      if (item.subject !== undefined && !profile.subjects.includes(item.subject))
        report('profile.subject', itemPath);
      const domain = item.domain === undefined ? undefined : profile.domains?.find(entry => entry.id === item.domain);
      if (item.domain !== undefined && !domain) report('profile.domain', `${itemPath}.domain`);
      if (item.skill !== undefined && (item.domain === undefined || (domain && !domain.skills.some(skill => skill.id === item.skill))))
        report('profile.skill', `${itemPath}.skill`);
      // Written parts (#360) belong to paper items only, lettered a, b, c and on in order.
      const letters = partLetters(item);
      if (letters) {
        if (item.kind !== 'paper') report('item.parts', `${itemPath}.parts`);
        letters.forEach((letter, index) => { if (letter !== partLetter(index)) report('item.parts', `${itemPath}.parts[${index}]`); });
      }
      seenItems.add(item.id);
    }
  }

  for (const [index, slot] of plan.slots.entries()) {
    if (slot.type !== 'route') continue;
    const path = `slots[${index}]`;
    const previous = plan.slots[index - 1];
    if (!previous || previous.type !== 'module' || previous.module !== slot.source)
      report('route.adjacency', `${path}.source`);
    const source = modules.get(slot.source);
    if (!source) report('module.unknown', `${path}.source`);
    else {
      const items = source.items as readonly Pick<Item, 'kind' | 'pretest'>[];
      if (items.some(item => item.kind === 'typed' || item.kind === 'paper'))
        report('route.source-kind', `modules.${source.id}.items`);
      const scorable = items.filter(isScorable).length;
      if (profile.route_scorable && scorable !== profile.route_scorable[slot.source])
        report('route.scorable', `${path}.source`);
      if (slot.rule.threshold < 1 || slot.rule.threshold > scorable)
        report('route.threshold', `${path}.rule.threshold`);
    }
    const lower = modules.get(slot.lower);
    const upper = modules.get(slot.upper);
    if (lower && upper && (
      lower.minutes !== upper.minutes || lower.items.length !== upper.items.length ||
      lower.tools.calculator.mode !== upper.tools.calculator.mode ||
      lower.tools.calculator.onEnter !== upper.tools.calculator.onEnter ||
      lower.tools.reference !== upper.tools.reference
    )) report('route.alternatives', path);
  }
  return problems;
}

/**
 * Each block an item shows, with the path the loader names its fields by, in the compiler's order: the stem, the
 * passage beside it (#373), then each written part's stem (#360).
 */
function itemBlocks(item: QuestionItem, itemPath: string): [string, VersionedBlock][] {
  const lists: [string, readonly VersionedBlock[] | undefined][] = [
    [`${itemPath}.stem`, item.stem], [`${itemPath}.passage`, item.passage],
    ...(item.parts ?? []).map((part): [string, VersionedBlock[]] => [`${itemPath}.parts.${part.part}.stem`, part.stem]),
  ];
  return lists.flatMap(([listPath, blocks]) =>
    (blocks ?? []).map((block, index): [string, VersionedBlock] => [`${listPath}[${index}]`, block]));
}

function checkDiagrams(item: QuestionItem, itemPath: string): VersionedProblem[] {
  const problems: VersionedProblem[] = [];
  for (const [blockPath, block] of itemBlocks(item, itemPath)) {
    if (block.type !== 'diagram') continue;
    const path = `${blockPath}.data`;
    const { nodes, edges } = block.data;
    const nodeIds = new Set(nodes.map(node => node.id));
    if (nodeIds.size !== nodes.length)
      problems.push({ code: 'diagram.duplicate-node', path: `${path}.nodes` });
    for (const [edgeIndex, edge] of edges.entries()) {
      for (const endpoint of ['from', 'to'] as const) {
        if (!nodeIds.has(edge[endpoint]))
          problems.push({ code: 'diagram.unknown-node', path: `${path}.edges[${edgeIndex}].${endpoint}` });
      }
    }
  }
  return problems;
}

/** A figure block (ADR 0008): an SVG file of the package, named by its path and digest, with its texts. */
export type VersionedFigure = Extract<VersionedBlock, { type: 'figure' }>;

/** The plain-text fields of a figure block, in the compiler's order. */
const FIGURE_TEXTS = ['alt', 'long_description', 'caption'] as const;
const MATH_DELIMITER = /\\[()[\]]/;
const CONTROL = /\p{Cc}/u;

/**
 * Whether a figure's alt text, long description or caption is plain text (ADR 0008 section 1), as the compiler checks
 * it (`figure_text_problem` in tools/apcy/versioned.py): no math delimiter, no blank text, no control character. A long
 * description is paragraphs split at line breaks, none of them blank; the alt text and the caption are one line each.
 */
export function figureTextOk(field: typeof FIGURE_TEXTS[number], value: string): boolean {
  if (MATH_DELIMITER.test(value)) return false;
  const lines = field === 'long_description' ? value.split('\n') : [value];
  return lines.every(line => line.trim() !== '' && !CONTROL.test(line));
}

/** Each figure block of an item, with its path: in the stem, the passage (#373) and each written part's stem. */
function figuresOf(item: QuestionItem, itemPath: string): [string, VersionedFigure][] {
  return itemBlocks(item, itemPath).flatMap(([path, block]) =>
    block.type === 'figure' ? [[path, block] as [string, VersionedFigure]] : []);
}

function checkFigureTexts(item: QuestionItem, itemPath: string): VersionedProblem[] {
  return figuresOf(item, itemPath).flatMap(([path, block]) => FIGURE_TEXTS.flatMap(field => {
    const value = block[field];
    return value === undefined || figureTextOk(field, value) ? [] : [{ code: 'figure.text', path: `${path}.${field}` }];
  }));
}

/** Every formula-bearing field of an item, in the compiler's order (ADR 0005 section 3). */
function checkItemMath(item: QuestionItem, itemPath: string): VersionedProblem[] {
  const fields: [string, MathProblem | null][] = [];
  for (const [path, block] of itemBlocks(item, itemPath)) {
    if (block.type === 'paragraph') fields.push([`${path}.text`, checkMathText(block.text)]);
    else if (block.type === 'math-inline' || block.type === 'math-display') fields.push([`${path}.tex`, checkTex(block.tex)]);
    else if (block.type === 'table') {
      block.columns.forEach((cell, column) => fields.push([`${path}.columns[${column}]`, checkMathText(cell)]));
      block.rows.forEach((row, rowIndex) => row.forEach((cell, column) =>
        fields.push([`${path}.rows[${rowIndex}][${column}]`, checkMathText(cell)])));
    } else if (block.type === 'diagram') block.data.nodes.forEach((node, nodeIndex) =>
      fields.push([`${path}.data.nodes[${nodeIndex}].label`, checkMathText(node.label)]));
  }
  (item.options ?? []).forEach((option, index) => fields.push([`${itemPath}.options[${index}]`, checkMathText(option)]));
  return fields.flatMap(([path, problem]) => (problem ? [{ code: problem.code, path }] : []));
}

/**
 * Validate an authoring plan with the same semantic rules used for compiled metadata. `profiles` defaults to the
 * committed profiles; a development bench may pass others to check a plan against them.
 */
export function checkVersionedPlan(value: unknown, profiles: Readonly<Record<string, Profile>> = EXAM_PROFILES): VersionedProblem[] {
  if (!validateVersionedPlanShape(value)) {
    return (validateVersionedPlanShape.errors ?? []).map(error => ({
      code: 'schema.invalid',
      path: error.instancePath.replace(/\/(\d+)/g, '[$1]').replace(/\//g, '.') || '$'
    }));
  }
  const profile = knownProfile(value.profile, profiles);
  if (!profile) return [{ code: 'profile.invalid', path: 'profile' }];
  const problems = checkPlanSemantics(value, profile);
  for (const module of value.modules) for (const item of module.items) {
    const path = `modules.${module.id}.items.${item.id}`;
    if (profile.calculus_strand_scope === 'ab' && (!item.strand || !AB_STRANDS.includes(item.strand)))
      problems.push({ code: 'profile.strand', path: `${path}.strand` });
    if (item.kind === 'choice' && item.options?.length !== profile.option_count)
      problems.push({ code: 'profile.option-count', path });
    problems.push(...checkDiagrams(item, path), ...checkFigureTexts(item, path), ...checkItemMath(item, path));
  }
  return problems;
}

function knownProfile(id: string, profiles: Readonly<Record<string, Profile>> = EXAM_PROFILES): Profile | undefined {
  if (Object.prototype.hasOwnProperty.call(profiles, id)) return profiles[id];
}

// Contract objects have ASCII member names, including the schema-checked module and item IDs.
// Serialize members directly so ECMAScript's ordering of integer-like names cannot affect the hash.
function canonical(value: unknown): string {
  if (typeof value === 'string') return JSON.stringify(value.normalize('NFC'));
  if (Array.isArray(value)) return `[${value.map(canonical).join(',')}]`;
  if (value !== null && typeof value === 'object') {
    const normalized = new Map(Object.entries(value).map(([key, item]) => [key.normalize('NFC'), item]));
    return `{${[...normalized.keys()].sort().map(key => `${JSON.stringify(key)}:${canonical(normalized.get(key))}`).join(',')}}`;
  }
  return JSON.stringify(value);
}

async function digest(value: unknown): Promise<string> {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(canonical(value)));
  return Array.from(new Uint8Array(bytes), byte => byte.toString(16).padStart(2, '0')).join('');
}

function sameMembers(record: object, expected: Iterable<string>): boolean {
  const names = new Set(expected);
  const keys = Object.keys(record);
  return keys.length === names.size && keys.every(key => names.has(key));
}

function validKey(item: Item, key: string | string[], optionCount: number): boolean {
  if (item.kind === 'choice')
    return typeof key === 'string' && key.length === 1 && key >= 'A' && key.charCodeAt(0) < 65 + optionCount;
  return validNumericKey(key);
}

export class VersionedDataError extends Error {
  constructor(readonly code: string, readonly path: string) {
    super(`${code}: ${path}`);
    this.name = 'VersionedDataError';
  }
}

export interface VersionedCatalogueEntry {
  /** Catalogue identity in program/edition/form order. */
  id: string;
  /** Directory containing plan.js and the three asset directories. */
  directory: string;
  /** Semantic hash of the complete package, including assets that may never be requested. */
  hash: string;
  /** Pins the metadata and per-file digests for lazy verification. */
  manifestHash: string;
}

/** Open metadata first, then load a single module asset at the engine's request. */
export function createVersionedDataLoader(source: ExamDataSource = scriptSource()) {
  const lanes = new Map<string, Promise<unknown>>();

  function read(entry: VersionedCatalogueEntry, kind: 'plan' | AssetKind, mid?: string): Promise<unknown> {
    const file = mid === undefined ? kind : `${kind}/${mid}`;
    const key = `${entry.id}/${file}`;
    const path = `${entry.directory}/${file}.js`;
    const load = (lanes.get(key) ?? Promise.resolve()).then(async () => {
      try {
        const raw = await source.load(path, key);
        if (raw === null || typeof raw !== 'object' || Array.isArray(raw))
          throw new VersionedDataError('envelope.shape', file);
        const envelope = raw as Record<string, unknown>;
        if (envelope.format !== ENVELOPE_FORMAT || envelope.schema_version !== 2 ||
            envelope.exam_id !== entry.id || envelope.kind !== kind)
          throw new VersionedDataError('envelope.mismatch', file);
        if (envelope.exam_hash !== entry.hash) throw new VersionedDataError('hash.mismatch', file);
        return envelope.payload;
      } finally {
        source.forget(key);
      }
    });
    const tail = load.then(() => undefined, () => undefined);
    lanes.set(key, tail);
    void tail.then(() => { if (lanes.get(key) === tail) lanes.delete(key); });
    return load;
  }

  return {
    async open(request: VersionedCatalogueEntry) {
      const entry = { ...request };
      const manifest = await read(entry, 'plan');
      if (!validateVersionedManifestShape(manifest)) throw new VersionedDataError('schema.invalid', 'plan');
      const { manifest_hash, ...manifestBody } = manifest;
      const { plan, profile, plan_hash, asset_hashes, figures = {} } = manifestBody;
      if (plan_hash !== entry.hash || manifest_hash !== entry.manifestHash || await digest(manifestBody) !== manifest_hash)
        throw new VersionedDataError('hash.mismatch', 'plan');
      if (`${plan.program}/${plan.edition}/${plan.form}` !== entry.id)
        throw new VersionedDataError('identity.mismatch', 'plan');
      const expectedProfile = knownProfile(plan.profile);
      if (!expectedProfile || canonical(profile) !== canonical(expectedProfile))
        throw new VersionedDataError('profile.invalid', 'profile');
      if (profile.route_rules) {
        const rules = Object.fromEntries(plan.slots.flatMap(slot => slot.type === 'route' ? [[slot.source, slot.rule]] : []));
        if (canonical(rules) !== canonical(profile.route_rules)) throw new VersionedDataError('route.profile', 'slots');
      }
      const [problem] = checkPlanSemantics(plan, profile);
      if (problem) throw new VersionedDataError(problem.code, problem.path);
      const modules = new Map(plan.modules.map(module => [module.id, module]));
      const routes = new Map(plan.slots.filter((slot): slot is Route => slot.type === 'route').map(route => [route.source, route]));
      if (!sameMembers(asset_hashes.questions, modules.keys()) || !sameMembers(asset_hashes.answers, modules.keys()) ||
          !sameMembers(asset_hashes['route-keys'], routes.keys()))
        throw new VersionedDataError('asset.inventory', 'plan');

      function moduleFor(mid: string) {
        const module = modules.get(mid);
        if (!module) throw new VersionedDataError('module.unknown', mid);
        return module;
      }

      async function verifyAsset(kind: AssetKind, mid: string, value: unknown) {
        if (await digest(value) !== asset_hashes[kind][mid])
          throw new VersionedDataError('asset.hash', `${kind}/${mid}`);
      }

      return {
        manifest: structuredClone(manifest),
        async questions(mid: string) {
          const module = moduleFor(mid);
          const value = await read(entry, 'questions', mid);
          if (!validateVersionedQuestionsShape(value)) throw new VersionedDataError('schema.invalid', `questions/${mid}`);
          const summaries = value.items.map(({ id, kind, pretest, subject, domain, skill, parts, passage }) => ({
            id, kind, ...(pretest === undefined ? {} : { pretest }), ...(subject === undefined ? {} : { subject }),
            ...(domain === undefined ? {} : { domain }), ...(skill === undefined ? {} : { skill }),
            ...(parts === undefined ? {} : { parts: partLetters({ parts }) }),
            // The manifest marks an item with a passage, so restore can check its passage highlights (ADR 0007).
            ...(passage === undefined ? {} : { passage: true }),
          }));
          if (canonical(summaries) !== canonical(module.items) ||
              value.items.some(item => item.kind === 'choice' && item.options?.length !== profile.option_count))
            throw new VersionedDataError('questions.mismatch', mid);
          for (const item of value.items) {
            const path = `modules.${mid}.items.${item.id}`;
            const [problem] = [...checkDiagrams(item, path), ...checkFigureTexts(item, path), ...checkItemMath(item, path)];
            if (problem) throw new VersionedDataError(problem.code, problem.path);
            // A figure names a file of the package's inventory by its digest (ADR 0008 section 3). The bytes were
            // checked when the package was compiled and catalogued; the app never reads or hashes them.
            for (const [figurePath, figure] of figuresOf(item, path)) {
              if (!Object.prototype.hasOwnProperty.call(figures, figure.src) || figures[figure.src] !== figure.sha256)
                throw new VersionedDataError('figure.inventory', `${figurePath}.src`);
            }
          }
          await verifyAsset('questions', mid, value);
          return value;
        },
        async answers(mid: string) {
          const module = moduleFor(mid);
          const value = await read(entry, 'answers', mid);
          if (!validateVersionedAnswersShape(value)) throw new VersionedDataError('schema.invalid', `answers/${mid}`);
          const items = new Map(module.items.map(item => [item.id, item]));
          if (Object.keys(value.items).some(id => !items.has(id))) throw new VersionedDataError('keys.mismatch', mid);
          for (const item of module.items) {
            const answer = value.items[item.id];
            const path = `keys.${mid}.${item.id}`;
            const criteria = answer?.scoring?.criteria ?? [];
            if (new Set(criteria.map(criterion => criterion.id)).size !== criteria.length)
              throw new VersionedDataError('rubric.duplicate-criterion', path);
            const texts: [string, string | undefined][] = [['rationale', answer?.rationale],
              ...criteria.map(criterion => [`criteria.${criterion.id}`, criterion.text] as [string, string])];
            for (const [field, text] of texts) {
              const problem = text === undefined ? null : checkMathText(text);
              if (problem) throw new VersionedDataError(problem.code, `${path}.${field}`);
            }
            if (answer?.scoring) checkRubricFeedback(item, answer.scoring, path, profile);
            const key = answer?.key;
            if (isScorable(item) ? key === undefined || !validKey(item, key, profile.option_count) : key !== undefined)
              throw new VersionedDataError('keys.mismatch', item.id);
          }
          const route = routes.get(mid);
          if (route) {
            const keys = Object.fromEntries(Object.entries(value.items).filter(([, answer]) => answer.key !== undefined)
              .map(([id, answer]) => [id, answer.key]));
            if (await digest({ rule: route.rule, keys }) !== asset_hashes['route-keys'][mid])
              throw new VersionedDataError('route.keys-mismatch', mid);
          }
          await verifyAsset('answers', mid, value);
          return value;
        },
        async routeKeys(mid: string) {
          const route = routes.get(mid);
          if (!route) throw new VersionedDataError('route.unknown', mid);
          const value = await read(entry, 'route-keys', mid);
          if (!validateVersionedRouteKeysShape(value)) throw new VersionedDataError('schema.invalid', `route-keys/${mid}`);
          const scored = moduleFor(mid).items.filter(isScorable);
          if (canonical(route.rule) !== canonical(value.rule) ||
              !sameMembers(value.keys, scored.map(item => item.id)) ||
              scored.some(item => !validKey(item, value.keys[item.id], profile.option_count)))
            throw new VersionedDataError('route.keys-mismatch', mid);
          await verifyAsset('route-keys', mid, value);
          return value;
        }
      };
    }
  };
}
