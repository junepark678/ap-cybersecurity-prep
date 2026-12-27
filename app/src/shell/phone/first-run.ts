// The first run and finding the level (#707): what `OnboardingPage.kt` and `LevelPage.kt` are told. `host.tsx` does
// what they ask.
import { isNew, listed, messages, placementLength, readHistory, type Review, type SyncSetup } from '../../screens/trainer';
import { fill } from '../../text/trainer';
import { unitNames } from '../../text/trainer-choose';
import { syncText } from '../../text/trainer-sync';
import { PLACEMENT_QUESTIONS } from '../../trainer/placement';
import type { Program, SetPlan, TrainerIndex } from '../../trainer/types';
import type { Join, LevelPart, OnboardingPart } from './contract';
import { programRef, programsHere, programsInUse, type Learner } from './parts';

/** Nothing was answered yet, here or elsewhere, and no goals have come from another device, `dev` being this one. */
export const isFresh = ({ lines, state }: Learner, dev: string): boolean =>
  isNew(lines, state) && !lines.some(line => line.type === 'prefs' && line.dev !== dev);

/** How many questions find the level in that program, or in those that are on. */
export function placementOf(learner: Learner, program: Program | null): number {
  const programs = program ? [program] : programsInUse(learner);
  return Math.min(PLACEMENT_QUESTIONS, programs.reduce((sum, id) => sum + placementLength(learner.index, id), 0));
}

/** Names between backticks are for a page that can draw them apart. */
const plain = (words: string): string => words.split('`').join('');

function wrong(review: Exclude<Review, { kind: 'holds' }>): Pick<Join, 'title' | 'words'> {
  if (review.kind === 'unreadable') return { title: syncText.unreadableTitle, words: syncText.unreadableText };
  return { title: syncText.wrongTitle, words: plain(review.kind === 'inside' ? syncText.insideText
    : review.kind === 'above' ? fill(syncText.aboveText, { nested: review.nested }) : fill(syncText.ownText, { shared: review.shared })) };
}

/** The synced folder as the first run asks about it. What is wrong with it is said as on the page of sync. */
export function joinPart(sync: Pick<SyncSetup, 'view' | 'platform' | 'log'>, now: number): Join {
  const view = sync.view(), { review, pass, busy, failed } = view, none = { devices: [], title: null, words: null };
  // The look at launch takes a moment, and nobody waits for it.
  if (busy && busy !== 'opening') return { ...none, state: 'busy' };
  if (review?.kind === 'holds') return { ...none, state: 'holds',
    devices: listed(review.devices, sync.log.dev).map(({ name, answers }) => ({ name: name ?? syncText.unnamed, answers })) };
  if (review) return { ...none, state: 'wrong', ...wrong(review) };
  if (failed === 'choose') return { ...none, state: 'fault', words: syncText.chooseFailed };
  if (!pass) return { ...none, state: busy ? 'off' : 'busy' };
  if (pass.folder === 'off') return { ...none, state: 'off' };
  // An answer that is not saved has its own words, and the clock says nothing about the folder.
  const trouble = messages(view, sync.platform, now).find(({ state, attention }) => attention && state !== 'unsaved' && state !== 'clock');
  if (trouble) return { ...none, state: 'fault', words: trouble.words };
  return { ...none, state: pass.passedAt === null ? 'busy' : 'empty' };
}

export function onboardingPart({ index, now }: Learner, sync: SyncSetup | null, beginning = false): OnboardingPart {
  return {
    programs: programsHere(index).map(id => ({ ...programRef(id), questions: placementLength(index, id) })),
    placement: PLACEMENT_QUESTIONS, beginning, join: sync && joinPart(sync, now),
  };
}

const unitTitle = (group: string, title: string): string => unitNames[group] ? `${title}: ${unitNames[group]}` : title;

/**
 * What the latest set that found the level on this device, `dev`, came to: the page follows that set, and another
 * device may have looked for a level of its own since. Read from the record, so that the page also stands after a
 * restart. Null: no level was ever looked for here, or nothing was answered in it.
 */
export function levelPart({ index, lines }: Learner, dev: string): LevelPart | null {
  const last = placementSet(lines, dev);
  if (!last) return null;
  const given = readHistory(lines, index, last).answers.filter(({ answer, repeated, voided }) => answer?.set === last && !repeated && !voided);
  const programs = programsHere(index).map(program => ({ ...programRef(program), units: unitsOf(index, program, given) })).filter(({ units }) => units.length);
  return programs.length ? { programs } : null;
}

function placementSet(lines: Learner['lines'], dev: string): string | null {
  for (let at = lines.length - 1; at >= 0; at -= 1) {
    if (lines[at].type !== 'set_start' || lines[at].v !== 1 || lines[at].dev !== dev) continue;
    const { set, mode } = JSON.parse(lines[at].raw) as SetPlan;
    if (mode === 'placement') return set;
  }
  return null;
}

function unitsOf(index: TrainerIndex, program: Program, given: readonly { skill: string; ok: boolean }[]) {
  const units = new Map<string, LevelPart['programs'][number]['units'][number]>(), of = new Map<string, string>();
  for (const { id, group, group_title: title } of index.skills.filter(skill => skill.program === program).sort((a, b) => a.order - b.order)) {
    of.set(id, group);
    if (!units.has(group)) units.set(group, { id: group, title: unitTitle(group, title), answers: [] });
  }
  for (const { skill, ok } of given) units.get(of.get(skill) ?? '')?.answers.push(ok);
  return [...units.values()].filter(({ answers }) => answers.length);
}
