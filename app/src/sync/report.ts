// Step 7 of the pass (ADR 0010 section 3.7): `reports/<own device>.json`, what `apcy trainer brief` writes new questions
// from. It holds how strong each answered skill is, which questions were last missed and by which trap, and the goals.
// Never what was typed. It holds no time of its own, so it changes only when what it says does, and is written only then.
import type { Entry, SyncFolder } from '../native/types';
import { gradeAnswer } from '../trainer/grade';
import { asciiJson } from '../trainer/log';
import { foldLearner } from '../trainer/model';
import type { AnswerEvent, EventLog, Line, Prefs, TrainerEvent, TrainerIndex, TrainerPack } from '../trainer/types';

const MOST_MISSED = 50;

type ResetEvent = Extract<TrainerEvent, { type: 'reset' }>;

export interface ReportDocument {
  format: 1;
  content_version: string;
  goals: Prefs;
  skills: { skill: string; n: number; strength: number; band: string; misses: number; last: number }[];
  missed: { item: string; rev: number; skill: string; t: number; trap: string | null }[];
}

/**
 * The latest answer to each question, where it is wrong and still counts, the newest first. `lines` are in their merged
 * order, so the latest answer to a question is the one met first from the end, and nothing before the last of the
 * fifty is newer than it: the reading stops there, and only so many answers are parsed.
 */
function missedAnswers(lines: readonly Line[], index: TrainerIndex, flagged: ReadonlySet<string>): { t: number; answer: AnswerEvent }[] {
  const known = new Set(index.skills.map(({ id }) => id));
  const voided = new Set(index.voids.flatMap(({ id, revs }) => revs === 'all' ? [id] : revs.map(rev => `${id}@${rev}`)));
  /** Per scope and device, the highest `seq` a reset covers. */
  const resets = new Map<string, number>();
  for (const line of lines) {
    if (line.v !== 1 || line.type !== 'reset') continue;
    const record = JSON.parse(line.raw) as ResetEvent;
    for (const [dev, seq] of Object.entries(record.upto)) {
      const bound = `${record.scope} ${dev}`;
      resets.set(bound, Math.max(seq, resets.get(bound) ?? 0));
    }
  }
  const covered = ({ dev, seq }: Line, skill: string) => seq <= Math.max(resets.get(`all ${dev}`) ?? 0, resets.get(`${skill} ${dev}`) ?? 0);
  const met = new Set<string>();
  const missed: { t: number; answer: AnswerEvent }[] = [];
  for (let at = lines.length - 1; at >= 0; at--) {
    const line = lines[at];
    if (line.v !== 1 || line.type !== 'answer') continue;
    // Answers of one time are ordered by their question below, so all of them are read.
    if (missed.length >= MOST_MISSED && line.t < missed[missed.length - 1].t) break;
    const answer = JSON.parse(line.raw) as AnswerEvent;
    const { item, rev, skill, ok } = answer;
    if (met.has(item)) continue;
    met.add(item);
    if (!ok && known.has(skill) && !covered(line, skill) && !voided.has(item) && !voided.has(`${item}@${rev}`) && !flagged.has(item))
      missed.push({ t: line.t, answer });
  }
  return missed.sort((a, b) => b.t - a.t || (a.answer.item < b.answer.item ? -1 : 1)).slice(0, MOST_MISSED);
}

/** `before` is what the report of this device last listed: a trap named there is not looked up again. */
export async function buildReport(
  lines: readonly Line[], index: TrainerIndex, pack: (skill: string) => Promise<TrainerPack>, before: ReportDocument['missed'] = []
): Promise<ReportDocument> {
  const state = foldLearner(lines, index);
  const packs = new Map<string, Promise<TrainerPack | null>>();
  /** The trap the wrong answer fell into. Null when the question is no longer here as it was answered. */
  async function trapOf({ item, rev, skill, given }: AnswerEvent): Promise<string | null> {
    const held = index.packs.find(({ skills }) => skills.includes(skill))?.id;
    if (held === undefined || given === null) return null;
    if (!packs.has(held)) packs.set(held, pack(held).catch(() => null));
    const found = (await packs.get(held))?.items.find(other => other.id === item && other.rev === rev);
    if (!found) return null;
    try {
      const grade = gradeAnswer(found.answer, given);
      return grade.status === 'wrong' ? grade.trap : null;
    } catch {
      return null;
    }
  }
  // A miss is the same miss by its question, revision and time, and so is its trap. Looking it up loads the pack of its skill.
  const key = (item: string, rev: number, t: number): string => `${item} ${rev} ${t}`;
  const named = new Map(before.map(row => [key(row.item, row.rev, row.t), row.trap]));
  const missed: ReportDocument['missed'] = [];
  for (const { t, answer } of missedAnswers(lines, index, state.flagged)) {
    const { item, rev, skill } = answer;
    const known = named.get(key(item, rev, t));
    missed.push({ item, rev, skill, t, trap: known !== undefined ? known : await trapOf(answer) });
  }
  return {
    format: 1,
    content_version: index.content_version,
    goals: state.prefs,
    skills: [...state.skills.values()].filter(({ n }) => n).map(({ skill, n, strength, band, misses, lastT }) =>
      // Rounded down, so that a strength just under the edge of a level is not written as past it.
      ({ skill, n, strength: Math.floor(strength * 1000) / 1000, band, misses, last: lastT! })),
    missed,
  };
}

/** The missed questions of a report's text, or none when it is not one. */
function missedIn(text: string | null): ReportDocument['missed'] {
  try {
    const { missed } = JSON.parse(text ?? '') as ReportDocument;
    return missed.filter(({ trap }) => trap === null || typeof trap === 'string');
  } catch {
    return [];
  }
}

export interface Report {
  /** Takes the folder as it was listed, and writes this device's report if the folder does not hold it already. */
  write(folder: SyncFolder, entries: readonly Entry[], reread: boolean): Promise<void>;
}

export function createReport({ log, index, pack }: {
  log: EventLog; index: () => TrainerIndex; pack: (skill: string) => Promise<TrainerPack>;
}): Report {
  let made: { lines: readonly Line[]; index: TrainerIndex; missed: ReportDocument['missed']; text: string } | null = null;
  /** What the folder's file was last seen to hold. */
  let held: string | null = null;
  return {
    async write(folder, entries, reread) {
      const path = `reports/${log.dev}.json`;
      const listed = entries.find(entry => entry.path === path);
      if (reread || !listed) held = null;
      // A file that cannot be read is written again, like one that holds something else.
      if (listed && held === null) held = await folder.read(path, 0, listed.size + 1).then(file => file.text, () => null);
      const lines = log.lines(), bank = index();
      if (made?.lines !== lines || made.index !== bank) {
        const document = await buildReport(lines, bank, pack, made?.missed ?? missedIn(held));
        made = { lines, index: bank, missed: document.missed, text: `${asciiJson(document)}\n` };
      }
      const { text } = made;
      if (listed?.size === text.length && held === text) return;
      await folder.replace(path, text);
      held = text;
    },
  };
}
