import { pathParts, type ResponseKind, type Scoring, type SubjectItem, type SubjectView } from '../../content/subject';
import { t, text } from '../../text/catalogue';
import { formatDuration, type Outcome, type SummaryModel, type TallyRow } from './model';

/**
 * Score breakdowns (#341): what the summary shows, as data a profile's score provider fills in. The summary draws any
 * breakdown the same way, so no denominator, unit count or section name lives in the view. ADR 0003 section 3: the
 * profile names its scoring, and each scoring is one provider below. None of them claims an official score or scale.
 */

/** A shown figure and the rule that produced it (`data-figure`, for the browser tests and print). */
export interface BreakdownFigure { name: string | null; text: string }

export interface BreakdownCard {
  /** `data-card`, and the title's id after `score-`. */
  id: string;
  title: string;
  /** The large figure; pending while the rule withholds the result. */
  figure: BreakdownFigure & { pending: boolean };
  facts: BreakdownFigure[];
  notes: BreakdownFigure[];
  /** Offers the way to the scoring view. */
  action: string | null;
  emphasis: boolean;
}

export interface BreakdownRow extends TallyRow {
  children: TallyRow[];
  childrenName: string | null;
  /** The row's `data-figure` where `{kind}-{id}` will not do (a row standing for items with no subject). */
  figure?: string;
}

export interface BreakdownTable {
  /** `data-table`, and the total figure's name before `-total`. */
  id: string;
  headingId: string;
  heading: string;
  column: string;
  /** Row figures are named `{kind}-{row id}`, child rows `{childKind}-{child id}`. */
  kind: string;
  childKind: string;
  /** One group per row, each with a disclosure for its children. */
  grouped: boolean;
  rows: BreakdownRow[];
  total: { correct: number; total: number };
  /** Shown in place of 0/0 for a row or total with nothing to count; null where every row has questions (legacy). */
  empty: string | null;
}

export interface BreakdownTime { id: string; label: string; text: string; how: string | null }

export interface ScoreBreakdown {
  scoring: Scoring;
  notes: string[];
  cards: BreakdownCard[];
  times: BreakdownTime[];
  tables: BreakdownTable[];
}

const figure = (name: string | null, shown: string): BreakdownFigure => ({ name, text: shown });
const card = (id: string, title: string, main: BreakdownFigure, rest: Partial<Omit<BreakdownCard, 'id' | 'title' | 'figure'>> & { pending?: boolean } = {}): BreakdownCard => ({
  id, title, figure: { ...main, pending: rest.pending ?? false }, facts: rest.facts ?? [], notes: rest.notes ?? [],
  action: rest.action ?? null, emphasis: rest.emphasis ?? false,
});
const flat = (row: TallyRow): BreakdownRow => ({ ...row, children: [], childrenName: null });

/* ------------------------------------------------------------------ cyber-70-30 */

/**
 * The legacy lens (`cyber/1`, scoring cyber-70-30): the engine's own results through `summaryModel`, drawn exactly as
 * before. Every count comes from the engine; the composite rule and its criteria stay the engine's.
 */
export function cyberBreakdown(model: SummaryModel): ScoreBreakdown {
  const { mcq, scored, criteria, points, composite } = model;
  const cards = [
    card('section-1', text.summarySectionI, figure('mcq-correct', t('summaryCorrect', { correct: mcq.correct, total: mcq.total })), {
      facts: [
        figure('mcq-incorrect', mcq.incorrect === 1 ? text.summaryIncorrectOne : t('summaryIncorrect', { count: mcq.incorrect })),
        figure('mcq-blank', t('summaryBlank', { count: mcq.blank })),
      ],
    }),
    points === null
      ? card('section-2', text.summarySectionII, figure('frq-scored', t('summaryScored', { scored, total: criteria })), {
        pending: true, notes: [figure(null, text.summaryFinishScoring)], action: text.summaryOpenScoring,
      })
      : card('section-2', text.summarySectionII, figure('frq-points', t('summaryPoints', { points, total: criteria })), {
        notes: [figure('frq-scored', t('summaryScored', { scored, total: criteria }))],
      }),
  ];
  if (composite !== null && points !== null) cards.push(card('composite', text.summaryComposite,
    figure('composite', t('summaryCompositeValue', { value: composite })), {
      emphasis: true, notes: [figure('formula', t('summaryFormula', { correct: mcq.correct, mcq: mcq.total, points, criteria }))],
    }));
  const total = { correct: mcq.correct, total: mcq.total };
  return {
    scoring: 'cyber-70-30', notes: [], cards,
    times: model.time.map(time => ({
      id: time.section, label: t('summarySectionShort', { section: time.section }),
      text: time.used === null || time.allowed === null ? text.summaryTimeUntimed
        : t('summaryTimeUsed', { used: formatDuration(time.used), allowed: formatDuration(time.allowed) }),
      how: time.used === null ? null : time.endedBy === 'timeUp' ? text.summaryTimeUp : time.endedBy === 'student' ? text.summaryEndedEarly : null,
    })),
    tables: [
      { id: 'units', headingId: 'summary-units', heading: text.summaryByUnit, column: text.summaryColumnUnit, kind: 'unit', childKind: 'unit',
        grouped: false, rows: model.units.map(flat), total, empty: null },
      { id: 'categories', headingId: 'summary-skills', heading: text.summaryBySkill, column: text.summaryColumnCategory, kind: 'category',
        childKind: 'skill', grouped: true, total, empty: null,
        rows: model.categories.map(row => ({ ...row, children: row.skills, childrenName: t('summarySkillsName', { category: row.label }) })) },
    ],
  };
}

/* ------------------------------------------------------------------ plan profiles */

/** What a sitting of a plan form produced for one item: a keyed outcome, or rubric decisions. */
export interface PlanItemResult {
  item: SubjectItem;
  /** Choice and numeric items: correct, incorrect or blank. Typed and paper items: null. */
  outcome: Outcome | null;
  /** Rubric-scored items: decided and total criteria, earned and possible points. Null when the item has no rubric. */
  rubric: { criteria: number; decided: number; points: number; possible: number } | null;
}

export interface PlanScoreInput {
  subject: SubjectView;
  /** The part ids the attempt sat, in order (one alternative per route). */
  path: readonly string[];
  /** A result for every item of every part on the path: a provider refuses a map that lacks one. */
  results: ReadonlyMap<string, PlanItemResult>;
}

const KEYED: readonly ResponseKind[] = ['choice', 'numeric'];
const isKeyed = (item: SubjectItem) => KEYED.includes(item.kind);

function keyedTally(items: readonly PlanItemResult[]) {
  const keyed = items.filter(result => isKeyed(result.item) && !result.item.pretest);
  const count = (outcome: Outcome) => keyed.filter(result => result.outcome === outcome).length;
  return { correct: count('correct'), incorrect: count('incorrect'), blank: count('blank'), total: keyed.length };
}

function keyedCard(id: string, title: string, items: readonly PlanItemResult[]): BreakdownCard {
  const tally = keyedTally(items);
  if (!tally.total) return card(id, title, figure(`${id}-correct`, text.summaryNoKeyed));
  return card(id, title, figure(`${id}-correct`, t('summaryCorrect', tally)), {
    facts: [
      figure(`${id}-incorrect`, tally.incorrect === 1 ? text.summaryIncorrectOne : t('summaryIncorrect', { count: tally.incorrect })),
      figure(`${id}-blank`, t('summaryBlank', { count: tally.blank })),
    ],
  });
}

/**
 * The parts on the attempt's path, each with its results, in path order. A part the subject does not have, or an item
 * on the path with no result, is refused: counting without it would shrink a denominator, or let a rubric look
 * finished, without a word on screen.
 */
function sat(input: PlanScoreInput) {
  return input.path.map(id => {
    const part = input.subject.parts.get(id);
    if (!part) throw new RangeError(`The path names part ${id}, which the subject does not have`);
    return {
      part, results: part.items.map(item => {
        const result = input.results.get(item.id);
        if (!result) throw new RangeError(`No result for item ${item.id} on the path`);
        return result;
      }),
    };
  });
}

/** A plan table's row: 0/0 reads as "No keyed questions" through the table's `empty` text. */
const tallyRow = (id: string, label: string, tally: { correct: number; total: number }, figureName?: string): BreakdownRow =>
  ({ ...flat({ id, label, correct: tally.correct, total: tally.total }), ...(figureName ? { figure: figureName } : {}) });

/**
 * The keyed items by the profile's subject taxonomy, in the profile's order (then any other subject an item names),
 * then a row for keyed items that name no subject, so the rows always add up to the total.
 */
function subjectTable(input: PlanScoreInput, results: readonly PlanItemResult[]): BreakdownTable {
  const keyed = results.filter(result => isKeyed(result.item) && !result.item.pretest);
  const named = keyed.flatMap(result => result.item.subject === null ? [] : [result.item.subject]);
  const ids = [...new Set([...input.subject.subjects, ...named])];
  const rows = ids.map(id => tallyRow(id, id, keyedTally(keyed.filter(result => result.item.subject === id))));
  const unclassified = keyed.filter(result => result.item.subject === null);
  // The empty id cannot be a subject (the plan schema requires one character), so this row never meets a real one.
  if (unclassified.length) rows.push(tallyRow('', text.summaryUnclassified, keyedTally(unclassified), 'subjects-unclassified'));
  const total = keyedTally(keyed);
  return { id: 'subjects', headingId: 'summary-subjects', heading: text.summaryBySubject, column: text.summaryColumnSubject,
    kind: 'subject', childKind: 'subject', grouped: false, rows, total: { correct: total.correct, total: total.total }, empty: text.summaryNoKeyed };
}

function sectionTable(parts: ReturnType<typeof sat>): BreakdownTable {
  const rows = parts.map(({ part, results }) => tallyRow(part.label, t('sectionTitle', { label: part.label }), keyedTally(results)));
  const total = keyedTally(parts.flatMap(({ results }) => results));
  return { id: 'sections', headingId: 'summary-sections', heading: text.summaryBySection, column: text.summaryColumnSection,
    kind: 'section', childKind: 'section', grouped: false, rows, total: { correct: total.correct, total: total.total }, empty: text.summaryNoKeyed };
}

const pretestNote = (results: readonly PlanItemResult[]) => results.some(result => result.item.pretest) ? [text.summaryPretest] : [];

/** raw-tallies: the keyed count for each part on the path, then by section and by subject. No weights, no composite. */
export function rawTallies(input: PlanScoreInput): ScoreBreakdown {
  const parts = sat(input);
  const results = parts.flatMap(({ results }) => results);
  return {
    scoring: 'raw-tallies', notes: pretestNote(results), times: [],
    cards: parts.map(({ part, results }) => keyedCard(`section-${part.label}`, t('sectionTitle', { label: part.label }), results)),
    tables: [sectionTable(parts), subjectTable(input, results)],
  };
}

/**
 * weighted-rubric: keyed items as a count, and rubric work as points weighted by each criterion's own points. The
 * total stays withheld until every written response has a rubric and every criterion is judged, as the legacy rule
 * does: an unjudged criterion is unscored, not zero. While a response has no rubric, the points of the criteria that
 * do exist show as a subtotal, named as one, never as the total.
 */
export function weightedRubric(input: PlanScoreInput): ScoreBreakdown {
  const parts = sat(input);
  const results = parts.flatMap(({ results }) => results);
  const cards: BreakdownCard[] = [];
  if (results.some(result => isKeyed(result.item))) cards.push(keyedCard('keyed', text.summaryKeyed, results));
  const written = results.filter(result => !isKeyed(result.item) && !result.item.pretest);
  const rubrics = written.flatMap(result => result.rubric ? [result.rubric] : []);
  const missing = written.length - rubrics.length;
  const criteria = rubrics.reduce((sum, rubric) => sum + rubric.criteria, 0);
  const decided = rubrics.reduce((sum, rubric) => sum + rubric.decided, 0);
  const possible = rubrics.reduce((sum, rubric) => sum + rubric.possible, 0);
  const missingNote = missing ? [figure('rubric-missing', missing === 1 ? text.summaryRubricMissingOne : t('summaryRubricMissing', { count: missing }))] : [];
  const points = rubrics.reduce((sum, rubric) => sum + rubric.points, 0);
  const scored = figure('rubric-scored', t('summaryScored', { scored: decided, total: criteria }));
  if (!written.length) cards.push(card('rubric', text.summaryRubric, figure(null, text.summaryNoRubric), { pending: true }));
  else if (!criteria || decided < criteria) cards.push(card('rubric', text.summaryRubric, scored, {
    pending: true, notes: [...(criteria ? [figure(null, text.summaryFinishRubric)] : []), ...missingNote],
  }));
  else if (missing) cards.push(card('rubric', text.summaryRubric,
    figure('rubric-subtotal', t('summaryRubricSubtotal', { points, total: possible })), {
      pending: true, notes: [scored, ...missingNote, figure(null, text.summaryRubricWithheld)],
    }));
  else cards.push(card('rubric', text.summaryRubric, figure('rubric-points', t('summaryPoints', { points, total: possible })), {
    notes: [scored],
  }));
  const tables = results.some(result => isKeyed(result.item)) ? [sectionTable(parts), subjectTable(input, results)] : [];
  return { scoring: 'weighted-rubric', notes: pretestNote(results), times: [], cards, tables };
}

/** The provider for each profile scoring that reads a plan sitting. cyber-70-30 reads the legacy engine's results. */
export const PLAN_PROVIDERS: Readonly<Record<Exclude<Scoring, 'cyber-70-30'>, (input: PlanScoreInput) => ScoreBreakdown>> = {
  'raw-tallies': rawTallies,
  'weighted-rubric': weightedRubric,
};

/**
 * A plan form whose profile names a scoring no plan provider has yet. cyber-70-30 needs the legacy engine's two
 * sections; a plan marks out neither, so its composite cannot be worked out. The summary says so and shows no counts,
 * rather than another method's counts under this one's name.
 */
export function unsupportedBreakdown(scoring: Scoring): ScoreBreakdown {
  return {
    scoring, notes: [], times: [], tables: [],
    cards: [card('unsupported', text.summaryScoringTitle, figure('scoring-unsupported', text.summaryUnsupported), {
      pending: true, notes: [figure('scoring-unsupported-note', text.summaryUnsupportedComposite)],
    })],
  };
}

/** The breakdown of a plan sitting under its profile's scoring, or the statement that it has no provider yet. */
export function planBreakdown(input: PlanScoreInput): ScoreBreakdown {
  const scoring = input.subject.scoring;
  if (scoring === 'cyber-70-30') return unsupportedBreakdown(scoring);
  return PLAN_PROVIDERS[scoring](input);
}

/** The parts on a plan's default path: the first alternative of each route. */
export const defaultPath = (subject: SubjectView) => pathParts(subject).map(part => part.id);
