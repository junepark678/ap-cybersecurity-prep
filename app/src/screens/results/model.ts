import { annotationScope, annotationsFor, type AnnotationStore } from '../../annotations';
import type { ContentBlock, ExamAnswers } from '../../content/types';
import {
  criterionId, displayComposite, isAnswered, partLetters,
  type Attempt, type Decision, type OptionId, type QuestionPackage, type ResponseDoc, type Results, type SectionId, type Tally
} from '../../engine';
import { planBlocks, planText } from '../../render';
import { t, text } from '../../text/catalogue';

/**
 * The Results screen's model (B3.7; docs/decisions/practice-and-results.md, Results and self-scoring, Question
 * review). Every figure comes from the engine's `Results`, which the engine rebuilt from the validated answers on
 * opening; the answers object is read only for what the student reads (keys, explanations, alignment, guidelines).
 * Plain functions over plain data, so each rule is unit-tested without a page.
 */

export const OPTIONS: readonly OptionId[] = ['A', 'B', 'C', 'D'];
/** An element id or block scope from its parts, joined with hyphens (never shown). */
export const domId = (...parts: (string | number | null | undefined)[]) => parts.filter(part => part !== null && part !== undefined && part !== '').join('-');
/** A data attribute, spread into an element, so a fixed value is never mistaken for shown text. */
export const data = (name: string, value: string | number) => ({ [`data-${name}`]: String(value) });
/** Package block lists in the renderer's type: the generated package and block schemas describe the same shapes. */
export const blocksOf = (list: unknown) => list as readonly ContentBlock[];

/* ------------------------------------------------------------------ Summary */

export interface TallyRow extends Tally { id: string; label: string }
export interface CategoryRow extends TallyRow { skills: TallyRow[] }
export interface SectionTime {
  section: SectionId;
  /** Whole seconds the section's clock ran before it locked; null when untimed. */
  used: number | null;
  /** The section's full allowance in seconds; null when untimed. */
  allowed: number | null;
  endedBy: 'timeUp' | 'student' | null;
}

export interface SummaryModel {
  /** C, W and B of the ruling: W = total − C − B, so every question counts once. */
  mcq: { correct: number; incorrect: number; blank: number; total: number };
  units: TallyRow[];
  categories: CategoryRow[];
  time: SectionTime[];
  /** D, the explicit decisions, out of every one-point criterion. */
  scored: number;
  criteria: number;
  /** F once every criterion is decided, else null (the ruling withholds it). */
  points: number | null;
  /** The rounded percentage once all 14 are decided on a full form, else null. */
  composite: string | null;
}

/** Skill category titles (B3.1: 1 Analyze Risk, 2 Mitigate Risk, 3 Detect Attacks), named from the text catalogue. */
export function categoryTitle(category: string): string {
  const known = { 1: text.skillCategory1, 2: text.skillCategory2, 3: text.skillCategory3 } as Record<string, string>;
  return known[category] ?? t('skillCategoryOther', { category });
}

const UNITS = ['1', '2', '3', '4', '5'];
const CATEGORIES = ['1', '2', '3'];
const byCode = (a: string, b: string) => a.localeCompare(b, 'en', { numeric: true });

/** Seconds as m:ss, or h:mm:ss for an hour or more. */
export function formatDuration(total: number): string {
  const seconds = Math.max(0, Math.round(total));
  const h = Math.floor(seconds / 3600), m = Math.floor((seconds % 3600) / 60), s = seconds % 60;
  const pad = (value: number) => String(value).padStart(2, '0');
  return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}

/** Time used per section: the allowance less what the clock still held when the section locked. */
export function sectionTime(attempt: Attempt, questions: QuestionPackage, section: SectionId): SectionTime {
  const state = attempt.sections[section];
  const { options } = attempt;
  const minutes = options.timing === 'untimed' ? null : options.timing === 'extended' ? options.extendedMinutes[section]
    : section === 'I' ? questions.section1.minutes : questions.section2.minutes;
  if (minutes === null || state.timer.mode === 'untimed') return { section, used: null, allowed: null, endedBy: state.endedBy };
  const allowed = minutes * 60;
  const left = state.endedBy === 'timeUp' ? 0 : state.remainingSeconds ?? allowed;
  return { section, used: Math.min(allowed, Math.max(0, allowed - left)), allowed, endedBy: state.endedBy };
}

export function summaryModel(attempt: Attempt, results: Results, questions: QuestionPackage): SummaryModel {
  const total = results.mcq.total;
  const correct = results.mcq.correct;
  const blank = Object.values(attempt.questions).filter(question => question.selected === null).length;
  const row = (id: string, label: string, tally: Tally | undefined): TallyRow => ({ id, label, correct: tally?.correct ?? 0, total: tally?.total ?? 0 });
  const units = [...new Set([...UNITS, ...Object.keys(results.byUnit)])].sort(byCode)
    .map(id => row(id, t('summaryUnit', { unit: id }), results.byUnit[id]));
  const categories = [...new Set([...CATEGORIES, ...Object.keys(results.bySkillCategory)])].sort(byCode).map(id => ({
    ...row(id, t('categoryName', { category: id, title: categoryTitle(id) }), results.bySkillCategory[id]),
    skills: Object.keys(results.bySkill).filter(code => code.split('.')[0] === id).sort(byCode)
      .map(code => row(code, t('summarySkill', { skill: code }), results.bySkill[code]))
  }));
  const decisions = Object.values(results.criteria);
  const scored = decisions.filter(value => value !== null).length;
  const complete = decisions.length > 0 && scored === decisions.length;
  return {
    mcq: { correct, incorrect: total - correct - blank, blank, total },
    units, categories,
    time: (['I', 'II'] as const).map(section => sectionTime(attempt, questions, section)),
    scored, criteria: decisions.length,
    points: complete ? results.frqPoints : null,
    composite: complete ? displayComposite(results) : null,
  };
}

/* ------------------------------------------------------------------ Review */

export type Outcome = 'correct' | 'incorrect' | 'blank';
export type ResultFilter = 'all' | 'wrong' | 'unanswered' | 'correct';
export interface ReviewFilters { result: ResultFilter; marked: boolean; unit: string | null; skill: string | null }
export const NO_FILTERS: ReviewFilters = { result: 'all', marked: false, unit: null, skill: null };

type Question = QuestionPackage['section1']['questions'][number];

/** A shared stimulus beside every question of its set (DEC-38), named by the question numbers it serves. */
export interface SharedStimulus { id: string; title: string; blocks: readonly ContentBlock[]; numbers: number[] }

export interface ReviewItem {
  /** The exam the question's figures belong to. */
  exam: string;
  number: number;
  question: Question;
  selected: OptionId | null;
  key: OptionId;
  outcome: Outcome;
  marked: boolean;
  eliminated: readonly OptionId[];
  unit: string;
  topic: string;
  lo: string;
  skill: string;
  category: string;
  explanation: readonly ContentBlock[];
  reasons: Record<OptionId, string>;
  /** The set's stimulus for a `ref` question, else null. */
  shared: SharedStimulus | null;
  /** An inline stimulus, else null. */
  inline: readonly ContentBlock[] | null;
}

/** Every Section I question in form order with the student's saved work, its key and its explanation. */
export function reviewItems(attempt: Attempt, questions: QuestionPackage, answers: ExamAnswers): ReviewItem[] {
  const sets = new Map<string, SharedStimulus>();
  for (const stimulus of questions.section1.stimuli) sets.set(stimulus.id, { id: stimulus.id, title: stimulus.title, blocks: blocksOf(stimulus.blocks), numbers: [] });
  for (const question of questions.section1.questions) {
    const ref = (question.stimulus as { ref?: string } | null)?.ref;
    if (ref) sets.get(ref)?.numbers.push(question.number);
  }
  return questions.section1.questions.map((question, index) => {
    const saved = attempt.questions[question.number];
    const key = answers.keys[index].key;
    const align = answers.alignment[index];
    const why = answers.explanations[index];
    const selected = saved?.selected ?? null;
    const stimulus = question.stimulus as { ref?: string; blocks?: unknown } | null;
    return {
      exam: questions.exam, number: question.number, question, selected, key,
      outcome: selected === null ? 'blank' : selected === key ? 'correct' : 'incorrect',
      marked: !!saved?.marked, eliminated: saved?.eliminated ?? [],
      unit: align.unit, topic: align.topic, lo: align.lo, skill: align.skill, category: String(align.skill_category),
      explanation: blocksOf(why.explanation), reasons: why.option_evidence,
      shared: stimulus?.ref ? sets.get(stimulus.ref) ?? null : null,
      inline: stimulus?.blocks ? blocksOf(stimulus.blocks) : null,
    };
  });
}

/** One filter clause: Wrong takes blanks too (W + B), Marked tests the saved flag, Skill a category or an exact code. */
export function matches(item: ReviewItem, filters: ReviewFilters): boolean {
  const result = filters.result === 'all' || (filters.result === 'wrong' ? item.outcome !== 'correct'
    : filters.result === 'unanswered' ? item.outcome === 'blank' : item.outcome === 'correct');
  const skill = filters.skill === null || (filters.skill.includes('.') ? item.skill === filters.skill : item.category === filters.skill);
  return result && (!filters.marked || item.marked) && (filters.unit === null || item.unit === filters.unit) && skill;
}

/** Filters combine by intersection and never change the scores or the work. */
export const filterItems = (items: readonly ReviewItem[], filters: ReviewFilters) => items.filter(item => matches(item, filters));

export const isFiltered = (filters: ReviewFilters) =>
  filters.result !== 'all' || filters.marked || filters.unit !== null || filters.skill !== null;

/** The unit and skill choices the filters offer: every unit, and each category followed by its assessed codes. */
export function filterChoices(items: readonly ReviewItem[]) {
  const units = [...new Set([...UNITS, ...items.map(item => item.unit)])].sort(byCode);
  const categories = [...new Set([...CATEGORIES, ...items.map(item => item.category)])].sort(byCode).map(category => ({
    category, title: categoryTitle(category),
    skills: [...new Set(items.filter(item => item.category === category).map(item => item.skill))].sort(byCode),
  }));
  return { units, categories };
}

/** The student's notes on one question's passages, with the words each one marks, in annotation order. */
export interface NoteView { order: number; colour: string; quote: string; note: string }
export function questionNotes(store: AnnotationStore, item: ReviewItem): NoteView[] {
  const scopes: [string, readonly ContentBlock[]][] = [
    ...(item.shared ? [[annotationScope.stimulus(item.shared.id), item.shared.blocks] as [string, readonly ContentBlock[]]] : []),
    ...(item.inline ? [[annotationScope.inlineStimulus(item.number), item.inline] as [string, readonly ContentBlock[]]] : []),
    [annotationScope.stem(item.number), blocksOf(item.question.stem)],
    ...OPTIONS.map(letter => [annotationScope.choice(item.number, letter), blocksOf(item.question.options[letter])] as [string, readonly ContentBlock[]]),
  ];
  return notesIn(store, scopes);
}

export function notesIn(store: AnnotationStore, scopes: readonly [string, readonly ContentBlock[]][]): NoteView[] {
  return scopes.flatMap(([scope, blocks]) => {
    const records = annotationsFor(store, scope).records;
    if (!records.length) return [];
    const words = planText(planBlocks(blocks));
    return records.map(record => ({
      order: record.order, colour: record.style.colour,
      quote: words.slice(record.anchor.start, record.anchor.end).replace(/\s+/g, ' ').trim(),
      note: (record as { note?: string }).note ?? '',
    }));
  }).sort((a, b) => a.order - b.order);
}

/* ------------------------------------------------------------------ Self-scoring */

type ScoringPart = ExamAnswers['scoring']['parts'][number];
type Inline = ScoringPart['earn_examples'][number];

export interface CriterionView {
  /** `criterionId(part, rule.id)`: the decision's address, distinct across parts and subparts. */
  id: string;
  /** One-based within its part or subpart. */
  number: number;
  text: Inline;
  decision: Decision;
}

export interface SubpartView {
  sub: string | null;
  points: number;
  prompt: readonly ContentBlock[];
  promptKey: string;
  skill: string;
  lo: readonly string[];
  evidence: readonly { source: string; row: number }[];
  model: readonly ContentBlock[];
  criteria: CriterionView[];
  /** Earn rules worth no point: guidance shown without a control. */
  guidance: Inline[];
  noEarn: Inline[];
  earnExamples: Inline[];
  noEarnExamples: Inline[];
  notes: string | null;
}

export interface PartScoring {
  letter: string;
  subparts: SubpartView[];
  response: ResponseDoc | null;
  scored: number;
  criteria: number;
}

/**
 * Section II grouped by lettered part, each subpart with its prompt and guidelines beside the one shared response.
 * Only one-point earn rules carry a decision, read from the engine's `results.criteria` (null is unscored).
 */
export function scoringModel(attempt: Attempt, results: Results, questions: QuestionPackage, answers: ExamAnswers): PartScoring[] {
  const prompts = questions.section2.parts;
  return partLetters(questions).map(letter => {
    const subparts = answers.scoring.parts.flatMap((part, index): SubpartView[] => {
      if (part.part !== letter) return [];
      const earning = part.earn_rules.filter(rule => rule.points === 1);
      return [{
        sub: part.sub, points: part.points, prompt: blocksOf(prompts[index].prompt), promptKey: annotationScope.prompt(letter, part.sub),
        skill: part.skill, lo: part.lo, evidence: part.evidence_rows, model: blocksOf(part.model_response),
        criteria: earning.map((rule, at) => {
          const id = criterionId(part, rule.id);
          return { id, number: at + 1, text: rule.text, decision: results.criteria[id] ?? null };
        }),
        guidance: part.earn_rules.filter(rule => rule.points === 0).map(rule => rule.text),
        noEarn: part.no_earn_rules.map(rule => rule.text), earnExamples: part.earn_examples, noEarnExamples: part.no_earn_examples,
        notes: part.notes,
      }];
    });
    const decisions = subparts.flatMap(sub => sub.criteria.map(criterion => criterion.decision));
    const response = attempt.responses[letter];
    return {
      letter, subparts, response: response && isAnswered(response) ? response : null,
      scored: decisions.filter(value => value !== null).length, criteria: decisions.length,
    };
  });
}

/** Inline text as a one-paragraph block list, so rules and examples draw through the same renderer as prompts. */
export const inlineBlocks = (inline: Inline): readonly ContentBlock[] => [{ type: 'paragraph', text: inline } as ContentBlock];
