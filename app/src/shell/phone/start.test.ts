// @vitest-environment jsdom
// Start does what the page shows (#706): the skill that the card on Practice names, and with it the widget, the
// shortcuts and the reminder, is the skill of the question that Start opens. Held over walks through the app as a
// learner goes through it, each the same in every run. The same walks hold what keeps an answer with its question:
// each checked answer is in the log once, with the time a stopwatch on the screen would show, and what was entered
// stays until the learner checks it or leaves it. They kill the app on every page, open quick checks again, choose
// over an entry, tap on while a write waits, and fill the phone.
import { describe, expect, it, vi } from 'vitest';
import { gradeAnswer } from '../../trainer/grade';
import type { Program } from '../../trainer/types';
import type { Length, PhonePage } from './contract';
import { asked as shownIn, begun, device, drillOn, eachTest, index, itemOf, phone, settle, SKILL, time, type Phone } from './driver';

eachTest();

const PROGRAMS = [...new Set(index.skills.filter(({ id }) => index.pools[id]?.length).map(({ program }) => program))];
const asked = (program: Program): string[] => index.skills.filter(skill => skill.program === program && index.pools[skill.id]?.length).map(({ id }) => id);
const LENGTHS: readonly Length[] = [0, 5, 10, 20];

/** An answer that was checked, as the log has to hold it. */
interface Given { set: string; n: number; item: string; given: string | null; ok: boolean; ms: number }
/** What was entered for a question and is not checked. */
interface Entry { set: string; item: string; text: string }
type View = ReturnType<Phone['sets']['view']>;

interface Walk {
  app: Phone;
  /** The programs that are switched on. */
  on: Set<Program>;
  /** What was done, for the words of a failure. */
  trail: string[];
  /** A number from 0 up to 1, the same in every run of this walk. */
  chance(): number;
  /** Where the phone stands, as the app was last told. `over`: on a sheet that is read over the question page. */
  page: PhonePage;
  over: boolean;
  /** What a stopwatch on the screen says of each question: how long it was shown, by its set, its number and its item. */
  seen: Map<string, number>;
  /** The answers that were checked, in their order. The log holds each once, under its question, with the stopwatch's time. */
  answers: Given[];
  /** In the step that runs, the learner has checked what was entered, or has left it for another set. */
  gone: boolean;
  /** The skill whose quick checks were last begun. */
  checks: string | null;
}
const walker = (app: Phone, chance: () => number): Walk =>
  ({ app, on: new Set(['cy', 'sat-rw']), trail: [], chance, page: 'onboarding', over: false, seen: new Map(), answers: [], gone: false, checks: null });
const from = <T>({ chance }: Walk, of: readonly T[]): T => of[Math.floor(chance() * of.length)]!;
const skillOf = (walk: Walk): string | null => walk.on.size ? from(walk, asked(from(walk, [...walk.on]))) : null;
const programOf = (skill: string): Program | undefined => index.skills.find(({ id }) => id === skill)?.program;
const said = (walk: Walk): string => `after ${walk.trail.join(', ')}`;

/** The phone goes to that page, and says so. A sheet lies over the question page when it is opened from there. */
function go(walk: Walk, page: PhonePage, skill: string | null = null): number {
  walk.over = page === 'sheet' && (walk.page === 'question' || (walk.page === 'sheet' && walk.over));
  walk.page = page;
  return walk.app.at(page, skill);
}
/** How many signals of each app the phone has acted on. */
const heard = new WeakMap<Phone, number>();
/**
 * Waits until what the engine says no longer changes. The phone then does what it was signalled on the question page:
 * it shows what a set came to and goes on to Practice, or goes back from a page that has nothing to show.
 */
async function rest(walk: Walk) {
  const { app } = walk;
  for (let same = 0, last = ''; same < 2;) {
    await settle(12);
    const now = JSON.stringify([app.parts.practice, app.parts.question, app.signals.length]);
    same = now === last ? same + 1 : 0;
    last = now;
  }
  const types = app.signals.slice(heard.get(app) ?? 0).map(({ type }) => type);
  heard.set(app, app.signals.length);
  const after = types.includes('ended') ? 'summary' : types.includes('placed') ? 'level' : types.includes('leave') ? 'practice' : null;
  if (walk.page !== 'question' || !after) return;
  go(walk, after);
  if (after !== 'practice') {
    await settle(12);
    go(walk, 'practice');
  }
  await rest(walk);
}
/** On Practice, as after Back from anywhere. */
async function practice(walk: Walk) {
  go(walk, 'practice');
  await rest(walk);
}
/** On the question page, as the phone goes there after what it has just sent. */
async function question(walk: Walk) {
  go(walk, 'question');
  await rest(walk);
}

const has = ({ app }: Walk, selector: string): boolean => !!app.root.querySelector(selector);
/** What the question page shows: a set of its own, or what Next up asks. */
const shown = ({ app }: Walk): View => app.parts.question?.own ? app.sets.view() : app.up.view();
const keyOf = (view: Extract<View, { phase: 'question' }>): string => `${view.plan.set}/${view.n}/${view.pick.item}`;
/** Time passes. The stopwatch of the question on screen runs with it: on the question page, and on a sheet that is read over it. */
function tick(walk: Walk, ms: number) {
  const view = shown(walk);
  if ((walk.page === 'question' || walk.over) && view.phase === 'question') walk.seen.set(keyOf(view), (walk.seen.get(keyOf(view)) ?? 0) + ms);
  time.now += ms;
}
/** What was entered and is not checked, wherever the phone stands. */
function entryOf({ app }: Walk): Entry | null {
  for (const sets of [app.sets, app.up]) {
    const view = sets.view();
    if (view.phase === 'question' && view.text !== '') return { set: view.plan.set, item: view.pick.item, text: view.text };
  }
  return null;
}
/** Whether a question holds what was entered and is not kept: that keeps its set, whatever else was chosen. */
const holds = ({ app }: Walk): boolean => [app.sets, app.up].some(sets => {
  const view = sets.view();
  return view.phase === 'question' ? view.text !== '' : view.phase === 'checked' && view.saved !== 'saved';
});

/**
 * The log holds each answer that was checked once, in the order they were given, under its own question and with the
 * time of the stopwatch. One set is open at a time, each ends once, and its answers are numbered in turn.
 */
function verify(walk: Walk) {
  const { app } = walk, wrong: string[] = [];
  expect(app.log('answer').map(({ set, n, item, given, ok, ms }) => ({ set, n, item, given, ok, ms })), said(walk)).toEqual(walk.answers);
  const open = new Set<string>(), ended = new Set<string>(), count = new Map<string, number>();
  for (const { type, raw } of app.backend.log.lines()) {
    if (type !== 'set_start' && type !== 'set_end' && type !== 'answer') continue;
    const { set, n } = JSON.parse(raw) as { set: string; n?: number };
    if (type === 'set_start') {
      if (open.size) wrong.push(`${set} begins while ${[...open].join()} is open`);
      open.add(set);
    } else if (!open.has(set)) wrong.push(`${type} of ${set}, which is not open`);
    else if (type === 'set_end') {
      open.delete(set);
      if (ended.has(set)) wrong.push(`${set} ends twice`);
      ended.add(set);
    } else {
      count.set(set, (count.get(set) ?? 0) + 1);
      if (n !== count.get(set)) wrong.push(`answer ${n} of ${set} is its ${count.get(set)}.`);
    }
  }
  expect(wrong, said(walk)).toEqual([]);
}

/**
 * Answers the question on the page: enters an answer and checks it, only enters it, or says "I don't know". What was
 * entered before is what is checked. False where no question is there to answer.
 */
async function solve(walk: Walk, how: 'check' | 'enter' | 'pass' = 'check'): Promise<boolean> {
  const { app } = walk, view = shown(walk);
  const options = [...app.root.querySelectorAll<HTMLElement>('[data-option]')], field = app.root.querySelector<HTMLInputElement>('.PhoneEntry__field');
  if (walk.page !== 'question' || view.phase !== 'question' || (!options.length && !field) || app.parts.question?.skill.id !== view.pick.skill) return false;
  let given: string | null = null;
  if (how === 'pass') {
    if (!app.parts.question.canPass) return false;
    app.send({ type: 'pass' });
  } else {
    given = view.text || (options.length ? from(walk, options).dataset.option! : from(walk, ['1', '2']));
    if (!view.text && options.length) app.tap(`[data-option="${given}"]`);
    else if (!view.text) {
      field!.value = given;
      field!.dispatchEvent(new Event('input', { bubbles: true }));
    }
    await rest(walk);
    if (how === 'enter') return true;
    const button = options.length ? '.PhoneChoice__check' : '.PhoneEntry button';
    if (!has(walk, button)) return false;
    tick(walk, 1_301);
    app.tap(button);
  }
  walk.answers.push(givenTo(walk, view, given));
  walk.gone = true;
  await rest(walk);
  return true;
}
/** The answer `given` to the question of `view`, as the log is to hold it: with the time that the stopwatch shows now. */
const givenTo = (walk: Walk, view: Extract<View, { phase: 'question' }>, given: string | null): Given => ({
  set: view.plan.set, n: view.n, item: view.pick.item, given,
  ok: given !== null && gradeAnswer(itemOf(view.pick.item).answer, given).status === 'right', ms: walk.seen.get(keyOf(view)) ?? 0,
});
/** Next, on the page of an answer or of something to read first. */
async function next(walk: Walk) {
  if (walk.page !== 'question' || shown(walk).phase === 'question' || !has(walk, '.PhoneDoc__end .PhoneButton')) return;
  walk.app.tap('.PhoneDoc__end .PhoneButton:last-child');
  await rest(walk);
}
/** The phone is full, or has room again. */
function full({ app: { native: { store } } }: Walk, is: boolean) {
  store.fail('append', is ? 'no-space' : null);
  store.fail('replace', is ? 'no-space' : null);
}

/** What a learner does between two looks at Practice. Each leaves the app wherever it ends. */
const STEPS: Record<string, (walk: Walk) => Promise<string>> = {
  /** Answers on the question page, where the walk stands after Start. */
  async answers(walk) {
    const count = 1 + Math.floor(walk.chance() * 3), last = from(walk, ['next', 'checked', 'entered', 'passed'] as const);
    for (let k = 0; k < count; k += 1) {
      await next(walk);
      tick(walk, 400 + Math.floor(walk.chance() * 20_000));
      if (!await solve(walk, k < count - 1 || last === 'next' || last === 'checked' ? 'check' : last === 'entered' ? 'enter' : 'pass')) break;
    }
    if (last === 'next') await next(walk);
    return `${count} ${last}`;
  },
  async drill(walk) {
    const skill = skillOf(walk), how = from(walk, ['looked', 'answered', 'entered']), { app } = walk;
    if (!skill) return 'nothing';
    await practice(walk);
    go(walk, 'skill', skill);
    const before = app.signals.length;
    app.send({ type: 'drill', skill });
    walk.gone = true;
    await question(walk);
    if (app.signals.slice(before).some(({ type }) => type === 'fault')) return `${skill} not begun`;
    expect(app.parts.question, `a set of a skill's page has the question page, ${said(walk)}`).toMatchObject({ own: true, skill: { id: skill } });
    tick(walk, 300 + Math.floor(walk.chance() * 9_000));
    if (how !== 'looked') await solve(walk, how === 'entered' ? 'enter' : 'check');
    return `${skill} ${how}`;
  },
  async focus(walk) {
    const skill = skillOf(walk), how = from(walk, ['read', 'asked', 'answered']);
    if (!skill || !index.sheets.some(sheet => sheet.skill === skill)) return 'nothing';
    await practice(walk);
    go(walk, 'skill', skill);
    walk.app.send({ type: 'focus', skill, minutes: 15 });
    walk.gone = true;
    await question(walk);
    if (how !== 'read') {
      walk.app.tap('.PhoneDoc__end button');
      await rest(walk);
      tick(walk, 300 + Math.floor(walk.chance() * 9_000));
      if (how === 'answered') await solve(walk);
    }
    return `${skill} ${how}`;
  },
  /** The quick checks of a sheet that is read from the page of its skill: begun, or opened again after they were left. */
  async checks(walk) {
    const again = walk.checks !== null && walk.chance() < 0.6, skill = again ? walk.checks : skillOf(walk), { app } = walk;
    if (!skill || !index.sheets.some(sheet => sheet.skill === skill)) return 'nothing';
    await practice(walk);
    go(walk, 'skills');
    go(walk, 'skill', skill);
    go(walk, 'sheet', skill);
    await rest(walk);
    const before = app.signals.length;
    if (!has(walk, '.PhoneDoc__end .PhoneButton')) return `${skill} has none`;
    app.tap('.PhoneDoc__end .PhoneButton');
    walk.gone = true;
    await rest(walk);
    if (!app.signals.slice(before).some(signal => signal.type === 'open')) return `${skill} not begun`;
    await question(walk);
    walk.checks = skill;
    expect(app.parts.question, `the quick checks have the question page, ${said(walk)}`).toMatchObject({ own: true, skill: { id: skill } });
    tick(walk, 300 + Math.floor(walk.chance() * 9_000));
    const answered = walk.chance() < 0.4 && await solve(walk);
    return `${skill}${again ? ' again' : ''}${answered ? ' answered' : ''}`;
  },
  async level(walk) {
    if (!walk.on.size) return 'nothing';
    const program = from(walk, [null, ...walk.on]), count = Math.floor(walk.chance() * 3);
    await practice(walk);
    walk.app.send({ type: 'placement', program });
    walk.gone = true;
    await question(walk);
    for (let k = 0; k < count; k += 1) {
      tick(walk, 300 + Math.floor(walk.chance() * 9_000));
      if (!await solve(walk)) break;
      await next(walk);
    }
    const entered = walk.chance() < 0.3 && await solve(walk, 'enter');
    return `${program ?? 'all'} ${count}${entered ? ' entered' : ''}`;
  },
  async length(walk) {
    const length = from(walk, LENGTHS);
    await practice(walk);
    walk.app.send({ type: 'length', length });
    return String(length);
  },
  async program(walk) {
    const program = from(walk, PROGRAMS), on = !walk.on.has(program);
    await practice(walk);
    walk.app.send({ type: 'program', program, on });
    if (on) walk.on.add(program); else walk.on.delete(program);
    return `${program} ${on ? 'on' : 'off'}`;
  },
  async 'all off'(walk) {
    await practice(walk);
    for (const program of walk.on) {
      walk.app.send({ type: 'program', program, on: false });
      await rest(walk);
    }
    walk.on.clear();
    return '';
  },
  /** What is practised is chosen: a program by its row or its shortcut, skills on the grid, or everything again. */
  async selection(walk) {
    const skill = skillOf(walk), { app } = walk;
    if (!skill) return 'nothing';
    const program = programOf(skill)!, how = from(walk, ['row', 'grid', 'grid now', 'everything']);
    await practice(walk);
    if (how === 'row') {
      app.send({ type: 'start-in', program });
      await question(walk);
    } else if (how === 'everything') app.send({ type: 'practise', program: null, skills: [] });
    else {
      go(walk, 'skills');
      app.send({ type: 'practise', program: null, skills: [skill], now: how === 'grid now' });
      if (how === 'grid now') await question(walk);
    }
    return `${how} ${how === 'row' ? program : how === 'everything' ? '' : skill}`;
  },
  /**
   * A length or a program is chosen over what was entered, and the entry is then checked: Start goes on with the entry
   * first, and the Start after its answer begins what was chosen.
   */
  async 'choice over an entry'(walk) {
    const { app } = walk, view = shown(walk);
    if (view.phase === 'idle' || view.phase === 'ended' || view.plan.mode === 'placement' || !await solve(walk, 'enter')) return 'nothing';
    const entry = entryOf(walk)!, how = walk.on.size && walk.chance() < 0.5 ? 'row' : 'length';
    await practice(walk);
    const now = app.parts.practice!, length = how === 'length' ? from(walk, LENGTHS.filter(each => each !== now.length)) : null;
    const program = how === 'row' ? from(walk, [...walk.on]) : null, other = now.choice?.program?.id !== program;
    if (length !== null) {
      app.send({ type: 'length', length });
      await rest(walk);
      app.send({ type: 'start' });
    } else app.send({ type: 'start-in', program: program! });
    await question(walk);
    expect(shown(walk), `Start goes on with what was entered, ${said(walk)} and ${how} ${length ?? program}`)
      .toMatchObject({ phase: 'question', plan: { set: entry.set }, pick: { item: entry.item }, text: entry.text });
    tick(walk, 2_000);
    if (!await solve(walk)) return `${how} ${length ?? program}, not checked`;
    await practice(walk);
    tick(walk, 1_000);
    walk.trail.push(`choice over an entry: ${how} ${length ?? program}`);
    const named = app.parts.practice!.next?.id ?? null, opened = await started(walk), after = shown(walk);
    expect(opened, said(walk)).toBe(named);
    if (opened && length && after.phase !== 'idle') expect(after.plan, `the length that was chosen, ${said(walk)}`).toMatchObject({ mode: 'quick', minutes: length });
    if (opened && length === 0) expect(app.parts.question?.own, `Next up, which was chosen, ${said(walk)}`).toBe(false);
    if (opened && program && other) expect(programOf(opened), `the program that was chosen, ${said(walk)}`).toBe(program);
    walk.trail.pop();
    return `${how} ${length ?? program}`;
  },
  /**
   * The app goes out of sight and the system closes it, on Practice, on the question page, on a sheet that is read over
   * a question, or on the page of a skill. It comes back there with the question that was on screen.
   */
  async kill(walk) {
    const where = from(walk, ['practice', 'question', 'sheet', 'skill'] as const), view = shown(walk);
    let place: { skill: string; over: boolean } | null = null;
    if (where === 'sheet' && walk.page === 'question' && view.phase === 'question' && walk.app.parts.question?.sheet) {
      tick(walk, 2_000);
      go(walk, 'sheet', view.pick.skill);
      await rest(walk);
      tick(walk, 1_000 + Math.floor(walk.chance() * 20_000));
      place = { skill: view.pick.skill, over: true };
    } else if (where === 'skill') {
      const skill = skillOf(walk) ?? SKILL;
      await practice(walk);
      go(walk, 'skills');
      go(walk, 'skill', skill);
      await rest(walk);
      place = { skill, over: false };
    } else if (where !== 'question' || walk.page !== 'question') await practice(walk);
    const { app, page } = walk, front = (page === 'question' || walk.over) && !!app.parts.question, before = shown(walk);
    app.hide(true);
    await rest(walk);
    app.close();
    time.now += from(walk, [3_000, 32_000, 20 * 60_000]);
    app.hide(false);
    walk.app = await phone(app.native, page, true, place);
    await rest(walk);
    // A question of Next up that has no answer yet belongs to no set that was begun: it may come back for another one.
    if (front && before.phase === 'question') expect(shown(walk), `the question that was on screen, ${said(walk)} at ${page}`)
      .toMatchObject({ phase: 'question', ...app.log('set_start').some(({ set }) => set === before.plan.set) ? { plan: { set: before.plan.set } } : {}, pick: { item: before.pick.item }, text: before.text });
    if (walk.over) {
      // Read on for a while, which is the question's time, and back to it.
      tick(walk, 1_000 + Math.floor(walk.chance() * 9_000));
      await question(walk);
    }
    return `on ${page}${place?.over ? ' over a question' : ''}`;
  },
  /** The app is closed and opened anew: at the question where Next up is the length, as the phone opens it. */
  async reopen(walk) {
    await practice(walk);
    const { app } = walk, page = app.parts.practice?.length === 0 ? 'question' : 'practice';
    app.hide(true);
    await rest(walk);
    app.close();
    time.now += 45_000;
    app.hide(false);
    walk.app = await phone(app.native, page);
    walk.page = page;
    walk.over = false;
    return `at ${page}`;
  },
  /** A write takes its time, and the next tap comes before it is done. */
  async slow(walk) {
    const { app } = walk, how = from(walk, ['enter and check', 'check and next', 'check and Start', 'length and Start'] as const);
    if (how === 'length and Start') {
      await practice(walk);
      const length = from(walk, LENGTHS.filter(each => each !== app.parts.practice!.length)), begun = app.log('set_start').length;
      const release = app.slow();
      app.send({ type: 'length', length });
      await settle(1);
      app.send({ type: 'start' });
      go(walk, 'question');
      await settle(1);
      release();
      await rest(walk);
      expect(app.parts.practice!.length, `the length that was chosen, ${said(walk)} and ${how} ${length}`).toBe(length);
      for (const { mode, minutes } of app.log('set_start').slice(begun)) if (mode === 'quick' && length) expect(minutes, `Start begins the length that was chosen, ${said(walk)}`).toBe(length);
      return `${how} ${length}`;
    }
    const view = shown(walk), options = [...app.root.querySelectorAll<HTMLElement>('[data-option]')];
    if (walk.page !== 'question' || view.phase !== 'question' || !options.length || app.parts.question?.skill.id !== view.pick.skill) return 'nothing';
    const given = view.text || from(walk, options).dataset.option!;
    if (how === 'enter and check') {
      if (view.text) return 'nothing';
      const release = app.slow();
      app.tap(`[data-option="${given}"]`);
      await settle(1);
      const checks = has(walk, '.PhoneChoice__check');
      if (checks) app.tap('.PhoneChoice__check');
      await settle(1);
      release();
      if (!checks) return `${how}, not checked`;
    } else {
      // Entered first, so that its set has begun: only the answer waits.
      if (!view.text) {
        app.tap(`[data-option="${given}"]`);
        await rest(walk);
      }
      if (!has(walk, '.PhoneChoice__check')) return `${how}, not checked`;
      const release = app.slow();
      app.tap('.PhoneChoice__check');
      await settle(1);
      if (how === 'check and next') {
        if (has(walk, '.PhoneDoc__end .PhoneButton')) app.tap('.PhoneDoc__end .PhoneButton:last-child');
      } else {
        go(walk, 'practice');
        app.send({ type: 'start' });
        go(walk, 'question');
      }
      await settle(1);
      release();
    }
    walk.answers.push(givenTo(walk, view, given));
    walk.gone = true;
    await rest(walk);
    return how;
  },
  /** The phone is full when an answer is checked: it is kept on the page, and saved once with Try again when there is room. */
  async 'full phone'(walk) {
    const { app } = walk;
    if (!await solve(walk, 'enter')) return 'nothing';
    const view = shown(walk) as Extract<View, { phase: 'question' }>, button = has(walk, '.PhoneChoice__check') ? '.PhoneChoice__check' : '.PhoneEntry button';
    if (!has(walk, button)) return 'nothing';
    tick(walk, 1_301);
    const answer = givenTo(walk, view, view.text), away = walk.chance() < 0.5;
    full(walk, true);
    try {
      app.tap(button);
      await rest(walk);
      expect(app.parts.question?.unsaved, `the answer is kept on the page, ${said(walk)}`).toBe(true);
      verify(walk);
      if (away) {
        // Practice names the question with the answer that is not saved, and Start opens it again.
        await practice(walk);
        expect(app.parts.practice!.next?.id, said(walk)).toBe(view.pick.skill);
        expect(await started(walk), said(walk)).toBe(view.pick.skill);
        expect(app.parts.question?.unsaved, `the answer is still on the page, ${said(walk)}`).toBe(true);
        verify(walk);
      }
    } finally {
      full(walk, false);
    }
    app.tap('.PhoneNotice button');
    walk.answers.push(answer);
    walk.gone = true;
    await rest(walk);
    return away ? 'and away' : '';
  },
  /**
   * The app is out of sight for a while, and seen again on Practice. Half a day ends a set that was left, so not over
   * what was entered. After half an hour the phone opens as it does when it starts: at the question with a Start,
   * where Next up is the length (`Shell.returned`).
   */
  async wait(walk) {
    await practice(walk);
    const { app } = walk, minutes = from(walk, holds(walk) ? [1, 7, 45] : [1, 7, 45, 13 * 60]);
    app.hide(true);
    await rest(walk);
    time.now += minutes * 60_000;
    app.hide(false);
    await rest(walk);
    if (minutes >= 30 && app.parts.practice?.length === 0 && !app.parts.question?.unsaved) {
      go(walk, 'question');
      app.send({ type: 'start' });
      await rest(walk);
    }
    return `${minutes} min`;
  },
};
/** How often each step comes, among the others. */
const OFTEN: Record<string, number> = { answers: 4, kill: 3, slow: 2, 'choice over an entry': 2, checks: 2 };
const NAMES = Object.keys(STEPS).flatMap(name => Array<string>(OFTEN[name] ?? 1).fill(name));

/** The page that Start leads to, as the phone opens it. The skill of its question, or null where it shows none. */
async function started(walk: Walk): Promise<string | null> {
  const { app } = walk, before = app.signals.length;
  app.send({ type: 'start' });
  const serial = go(walk, 'question');
  await vi.waitFor(() => {
    expect(app.parts.document?.serial === serial || app.signals.slice(before).some(({ type }) => type === 'leave' || type === 'ended' || type === 'placed')).toBe(true);
  }, { timeout: 400, interval: 10 }).catch(() => {});
  await rest(walk);
  return app.signals.slice(before).some(({ type }) => type === 'leave') ? null : app.parts.question?.skill.id ?? null;
}

/**
 * A walk of so many steps. After each: the log holds every checked answer once, under its question and with the
 * stopwatch's time (`verify`); what was entered is still there, unless the learner checked it or left it for another
 * set; and what the card names is what Start opens, which is the question with the entry where there is one.
 */
async function walkOf(seed: number, steps: number): Promise<Walk> {
  let state = seed;
  const walk = walker(await phone(device(), 'onboarding'), () => (state = (state * 1_103_515_245 + 12_345) % 2_147_483_648) / 2_147_483_648);
  walk.app.send({ type: 'begin', programs: [...walk.on], exams: [], placement: false });
  await vi.waitFor(() => { expect(walk.app.signals).toContainEqual({ type: 'begun' }); });
  await question(walk);
  for (let step = 0; step < steps; step += 1) {
    const before = entryOf(walk), name = from(walk, NAMES);
    walk.gone = false;
    tick(walk, 500 + Math.floor(walk.chance() * 30_000));
    walk.trail.push(name);
    walk.trail[walk.trail.length - 1] = `${name} ${await STEPS[name]!(walk)}`.trim();
    await rest(walk);
    verify(walk);
    // With Next up off a set that was left comes back with Start, and what was entered in it shows then.
    const kept = walk.gone ? null : before, now = entryOf(walk);
    if (kept && now) expect(now, `what was entered is still there, ${said(walk)}`).toEqual(kept);
    // From Practice, or from wherever the walk stands, as a tap on the widget starts.
    if (walk.chance() < 0.3) {
      walk.trail.push('stays');
      await rest(walk);
    } else await practice(walk);
    const named = walk.app.parts.practice!.next?.id ?? null, held = holds(walk), entry = entryOf(walk) ?? kept;
    // Without a skill the card has no Start. The widget still sends one.
    const opened = await started(walk);
    expect(opened, said(walk)).toBe(named);
    if (entry) expect(shown(walk), `Start opens the question with what was entered, ${said(walk)}`)
      .toMatchObject({ phase: 'question', plan: { set: entry.set }, pick: { item: entry.item }, text: entry.text });
    if (!walk.on.size && !held && !entry) expect(named, `with every program off, ${said(walk)}`).toBeNull();
    verify(walk);
  }
  walk.app.close();
  return walk;
}

/** `APCY_WALKS=300 APCY_WALK_STEPS=40 npx vitest run src/shell/phone/start.test.ts -t "long walk"` runs that many long walks; `APCY_WALK_FROM` is the first of them. */
const LONG = { count: Number(process.env.APCY_WALKS ?? 0), first: Number(process.env.APCY_WALK_FROM ?? 0), steps: Number(process.env.APCY_WALK_STEPS ?? 40) };

describe('what the card names is what Start opens', () => {
  it.each([11, 23, 37, 41, 58, 64, 79, 86, 92, 105, 113, 127])('on walk %i', async seed => {
    await walkOf(seed, 9);
  }, 60_000);

  it.runIf(LONG.count).each(Array.from({ length: LONG.count }, (_, k) => (LONG.first + k) * 7_919 + 101))('on long walk %i', async seed => {
    await walkOf(seed, LONG.steps);
  }, 600_000);

  it('after a set of a skill\'s page with Next up on: the question of Next up, and not that skill', async () => {
    const app = await phone(device(), 'onboarding'), walk = walker(app, () => 0);
    app.send({ type: 'begin', programs: ['cy', 'sat-rw'], exams: [], placement: false });
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'begun' }); });
    await question(walk);
    await practice(walk);
    const waits = app.parts.practice!.next!.id, skill = asked('cy').find(id => id !== waits)!;
    go(walk, 'skill', skill);
    app.send({ type: 'drill', skill });
    await question(walk);
    expect(app.parts.question).toMatchObject({ skill: { id: skill } });
    expect(await solve(walk)).toBe(true);
    await practice(walk);
    expect(app.parts.practice).toMatchObject({ next: { id: waits }, open: false });
    expect(await started(walk)).toBe(waits);
  });

  it('with every program off: nothing to ask, and no question that was there before', async () => {
    const app = await phone(device(), 'onboarding'), walk = walker(app, () => 0);
    app.send({ type: 'begin', programs: ['cy', 'sat-rw'], exams: [], placement: false });
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'begun' }); });
    await question(walk);
    expect(await solve(walk)).toBe(true);
    await STEPS['all off']!(walk);
    await practice(walk);
    expect(app.parts.practice!.next).toBeNull();
    // The page that Start led to is left, and shows no question until the phone is back on Practice.
    const before = app.signals.length;
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.signals.slice(before)).toContainEqual({ type: 'leave' }); });
    await settle(30);
    expect(app.root.querySelector('.PhoneDoc__stem')).toBeNull();
  });
});

describe('a set of its own on the question page', () => {
  it('is told to the phone, which does not lead away from it after a long time out of sight', async () => {
    const app = await begun();
    expect(app.parts.question, 'the question of Next up').toMatchObject({ own: false });
    app.at('practice');
    await settle();
    await drillOn(app, SKILL);
    expect(app.parts.question, 'a set of a skill\'s page').toMatchObject({ skill: { id: SKILL }, own: true });
    // Out of sight for an hour, and seen again: the set is still the one on the page.
    time.now += 60 * 60_000;
    await settle();
    expect(app.parts.question).toMatchObject({ skill: { id: SKILL }, own: true });
    const sheet = index.sheets.find(({ skill }) => index.pools[skill]?.length)!.skill;
    app.at('practice');
    await settle();
    app.at('skill', sheet);
    app.send({ type: 'focus', skill: sheet, minutes: 15 });
    app.at('question');
    await vi.waitFor(() => { expect(app.parts.question).toMatchObject({ skill: { id: sheet }, own: true }); });
    // Start from Practice gives the page to Next up again.
    app.at('practice');
    await settle();
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.parts.question).toMatchObject({ own: false }); });
  });

  it('has the page again when the quick checks of a sheet are opened once more after Start had left them for Next up', async () => {
    const app = await begun();
    const waiting = shownIn(app.up.view());
    /** From Practice to the sheet of the skill, and to its quick checks on the question page. */
    const checks = async () => {
      app.at('skills');
      app.at('skill', SKILL);
      app.at('sheet', SKILL);
      await vi.waitFor(() => { expect(app.root.querySelector('.PhoneDoc__end .PhoneButton')).toBeTruthy(); });
      const before = app.signals.length;
      app.tap('.PhoneDoc__end .PhoneButton');
      await vi.waitFor(() => { expect(app.signals.slice(before)).toContainEqual({ type: 'open', page: 'question' }); });
      app.at('question');
      await settle();
    };
    app.at('practice');
    await settle();
    await checks();
    const first = shownIn(app.sets.view());
    expect(app.parts.question).toMatchObject({ skill: { id: SKILL }, own: true });
    // Left without an answer: Start opens the question of Next up, and the checks stay open under it.
    app.at('sheet', SKILL);
    app.at('skill', SKILL);
    app.at('skills');
    app.at('practice');
    await settle();
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.parts.question).toMatchObject({ own: false, skill: { id: waiting.pick.skill } }); });
    // Opened again from the sheet, they are what the page shows, and "I don't know" is an answer to them.
    app.at('practice');
    await settle();
    await checks();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick });
    expect(app.parts.question).toMatchObject({ skill: { id: SKILL }, own: true });
    app.send({ type: 'pass' });
    await settle();
    expect(app.log('answer')).toMatchObject([{ set: first.plan.set, item: first.pick.item, ok: false }]);
    expect(app.log('set_end').filter(({ reason }) => reason === 'left')).toEqual([]);
  });
});

describe('a set of so many minutes', () => {
  /** Practice with that length, at a learner who has begun. */
  async function lengthOf(length: Exclude<Length, 0>) {
    const app = await begun();
    app.at('practice');
    await settle();
    app.send({ type: 'length', length });
    await vi.waitFor(() => { expect(app.parts.practice!.length).toBe(length); });
    return app;
  }

  it('shows in the bar how much of them is left, as a focus session does, and Next up shows no clock', async () => {
    const app = await begun();
    expect(app.parts.question!.clock ?? null, 'Next up has no end').toBeNull();
    app.at('practice');
    await settle();
    app.send({ type: 'length', length: 10 });
    await vi.waitFor(() => { expect(app.parts.practice!.length).toBe(10); });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.parts.question).toMatchObject({ own: true, clock: { left: 10 * 60_000, runs: true, shown: true } }); });
    time.now += 4 * 60_000;
    await app.sets.check({ kind: 'choice', given: 'a', ok: true });
    await vi.waitFor(() => { expect(app.parts.question!.clock).toMatchObject({ left: 6 * 60_000, runs: true }); });
    // It stands while the page is not seen, and is put away with a tap as the clock of a focus session is.
    app.at('practice');
    await vi.waitFor(() => { expect(app.parts.question!.clock).toMatchObject({ left: 6 * 60_000, runs: false }); });
    app.send({ type: 'clock', shown: false });
    await vi.waitFor(() => { expect(app.parts.question!.clock).toMatchObject({ shown: false }); });
  });

  it('is what Start begins once its length is chosen over a focus session, which goes on from the page of its skill until then', async () => {
    const app = await lengthOf(5), sheet = index.sheets.find(({ skill }) => index.pools[skill]?.length)!.skill;
    app.at('skill', sheet);
    app.send({ type: 'focus', skill: sheet, minutes: 15 });
    app.at('question');
    await vi.waitFor(() => { expect(app.parts.question).toMatchObject({ skill: { id: sheet }, clock: { runs: true } }); });
    const session = app.sets.view();
    if (session.phase === 'idle') throw new Error('no session');
    app.at('practice');
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ open: true, next: { id: sheet } }); });
    time.now += 60_000;
    app.send({ type: 'length', length: 10 });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ length: 10, open: false }); });
    // Until Start the session is still there to go on with.
    app.at('skill', sheet);
    await vi.waitFor(() => { expect(app.parts.skill).toMatchObject({ id: sheet, open: true }); });
    expect(app.log('set_end')).toEqual([]);
    app.at('practice');
    await settle();
    const named = app.parts.practice!.next!.id;
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick', minutes: 10 }, n: 1, pick: { skill: named } }); });
    expect(app.log('set_end')).toMatchObject([{ set: session.plan.set, reason: 'left' }]);
  });

  it('begins anew with another length than the open set was begun with, and goes on with the same', async () => {
    const app = await lengthOf(5);
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { minutes: 5 } }); });
    await app.sets.check({ kind: 'choice', given: 'a', ok: true });
    const first = app.sets.view();
    if (first.phase === 'idle') throw new Error('no set');
    app.at('practice');
    await vi.waitFor(() => { expect(app.parts.practice!.open).toBe(true); });
    app.send({ type: 'length', length: 20 });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ length: 20, open: false }); });
    app.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ length: 5, open: true }); });
    app.send({ type: 'length', length: 20 });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ length: 20, open: false }); });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { minutes: 20 }, n: 1 }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left' }]);
  });
});

describe('a set of so many minutes that was left for half a day', () => {
  it('is over when the app is seen again on Practice, which names what Start begins', async () => {
    const app = await begun();
    app.at('practice');
    await settle();
    app.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(app.parts.practice!.length).toBe(5); });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view().phase).toBe('question'); });
    app.send({ type: 'pass' });
    await settle();
    app.at('practice');
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ open: true }); });
    const [first] = app.log('set_start');
    // Out of sight overnight, with the app still there in the morning.
    app.hide(true);
    await settle();
    time.now += 13 * 3_600_000;
    app.hide(false);
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ open: false }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.set, reason: 'left' }]);
    const named = app.parts.practice!.next!.id;
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', n: 1 }); });
    await settle();
    expect(app.parts.question?.skill.id).toBe(named);
    expect(app.log('set_start')).toHaveLength(2);
  });
});

describe('a set of a skill\'s page that was left under the question of Next up for half a day', () => {
  it('ends with the answer that Next up gets, and the page stays with that answer', async () => {
    const app = await begun();
    app.at('practice');
    await settle();
    await drillOn(app, SKILL);
    app.tap('[data-option]');
    await settle();
    app.tap('.PhoneChoice__check');
    await vi.waitFor(() => { expect(app.log('answer')).toHaveLength(1); });
    const [left] = app.log('set_start');
    // Start goes on with Next up, and the set waits under its question.
    app.at('practice');
    await settle();
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.parts.question).toMatchObject({ own: false }); });
    app.at('practice');
    await settle();
    app.hide(true);
    await settle();
    time.now += 13 * 3_600_000;
    app.hide(false);
    await settle();
    app.at('question');
    app.send({ type: 'start' });
    await settle(40);
    const before = app.signals.length, { item } = shownIn(app.up.view()).pick;
    app.tap('[data-option]');
    await settle();
    app.tap('.PhoneChoice__check');
    await vi.waitFor(() => { expect(app.log('answer')).toHaveLength(2); });
    await settle(40);
    expect(app.log('set_end')).toMatchObject([{ set: left.set, reason: 'left' }]);
    expect(app.log('answer')[1]).toMatchObject({ item, n: 1 });
    // No page of what the old set came to takes the place of the answer.
    expect(app.signals.slice(before).map(({ type }) => type)).not.toContain('ended');
    expect(app.up.view()).toMatchObject({ phase: 'checked', pick: { item } });
  });
});

describe('the screen', () => {
  it('stays on at a question and at a sheet while the app is in view, and nowhere else', async () => {
    const app = await begun(), { device } = app.native;
    await vi.waitFor(() => { expect(device.awake).toBe(true); });
    for (const page of ['practice', 'skills', 'progress', 'settings'] as const) {
      app.at(page);
      await vi.waitFor(() => { expect(device.awake, page).toBe(false); });
    }
    app.at('skill', SKILL);
    await settle();
    expect(device.awake).toBe(false);
    app.at('sheet', SKILL);
    await vi.waitFor(() => { expect(device.awake).toBe(true); });
    app.hide(true);
    await vi.waitFor(() => { expect(device.awake).toBe(false); });
    app.hide(false);
    await vi.waitFor(() => { expect(device.awake).toBe(true); });
    app.at('skill', SKILL);
    await vi.waitFor(() => { expect(device.awake).toBe(false); });
    app.at('question');
    await vi.waitFor(() => { expect(device.awake).toBe(true); });
  });
});

describe('a length and the Start after it, while a write takes its time', () => {
  it.each([false, true])('begins a set of the length that was chosen, with its clock (an answer before: %s)', async answered => {
    const app = await begun();
    if (answered) {
      app.send({ type: 'pass' });
      await settle();
    }
    app.at('practice');
    await settle();
    // The end of what Next up asked, or the length itself, is still being written when Start is pressed.
    const release = app.slow();
    app.send({ type: 'length', length: 20 });
    await settle();
    time.now += 350;
    app.send({ type: 'start' });
    app.at('question');
    await settle();
    expect(app.log('set_start')).toHaveLength(answered ? 1 : 0);
    release();
    await vi.waitFor(() => { expect(app.parts.question?.clock?.left).toBe(20 * 60_000); });
    expect(app.parts.practice?.length).toBe(20);
    expect(app.log('set_start').pop()).toMatchObject({ mode: 'quick', minutes: 20 });
    expect(app.signals.filter(({ type }) => type === 'fault')).toEqual([]);
  });

  it('keeps the length that was chosen last when two are chosen one after the other', async () => {
    const app = await begun();
    app.send({ type: 'pass' });
    await settle();
    app.at('practice');
    await settle();
    const release = app.slow();
    app.send({ type: 'length', length: 20 });
    await settle();
    time.now += 350;
    app.send({ type: 'length', length: 5 });
    await settle();
    release();
    await vi.waitFor(() => { expect(app.parts.practice?.length).toBe(5); });
    await settle();
    expect(app.parts.practice?.length).toBe(5);
    expect(app.log('prefs').pop()).toMatchObject({ minutes: 5 });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.parts.question?.clock?.left).toBe(5 * 60_000); });
    expect(app.log('set_start').pop()).toMatchObject({ mode: 'quick', minutes: 5 });
  });

  it('has switched a program off before the Start that follows the tap opens a question', async () => {
    const app = await begun(), programOf = (skill?: string) => index.skills.find(({ id }) => id === skill)?.program;
    expect(programOf(app.parts.question?.skill.id)).toBe('sat-rw');
    app.at('practice');
    await settle();
    const release = app.slow();
    app.send({ type: 'program', program: 'sat-rw', on: false });
    await settle();
    app.send({ type: 'start' });
    app.at('question');
    await settle();
    release();
    await vi.waitFor(() => { expect(programOf(app.parts.question?.skill.id)).toBe('cy'); });
    expect(programOf(shownIn(app.up.view()).pick.skill)).toBe('cy');
  });
});

describe('a length in minutes over what Next up asked, on a phone that is full', () => {
  it('says that the end could not be kept, stays with Next up, and begins the set of minutes after Try again', async () => {
    const app = await begun();
    time.now += 2_000;
    app.send({ type: 'pass' });
    await settle();
    app.at('practice');
    await settle();
    const [first] = app.log('set_start');
    app.native.store.fail('append', 'no-space');
    app.native.store.fail('replace', 'no-space');
    app.send({ type: 'length', length: 5 });
    await settle();
    // The switch is not done: the length is still Next up, and the fault has its Try again.
    expect(app.signals.filter(({ type }) => type === 'fault')).toEqual([{ type: 'fault', kind: 'save' }]);
    expect(app.parts.practice).toMatchObject({ length: 0 });
    expect(app.log('set_end')).toEqual([]);
    // Tried again on the full phone: the same.
    app.send({ type: 'retry' });
    await settle();
    expect(app.signals.filter(({ type }) => type === 'fault')).toHaveLength(2);
    expect(app.parts.practice).toMatchObject({ length: 0 });
    // With room again, Try again keeps the end, and the length is the one that was chosen.
    app.native.store.fail('append', null);
    app.native.store.fail('replace', null);
    app.send({ type: 'retry' });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ length: 5, open: false }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.set, reason: 'left' }]);
    expect(app.signals.filter(({ type }) => type === 'fault')).toHaveLength(2);
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.parts.question?.clock?.left).toBe(5 * 60_000); });
    expect(app.sets.view()).toMatchObject({ phase: 'question', n: 1, plan: { mode: 'quick', minutes: 5 } });
    expect(app.log('set_start')).toHaveLength(2);
    expect(app.log('set_start')[1].set).not.toBe(first.set);
    // Its own end has its page, which counts that set alone: two answers, the second after its time is up.
    app.send({ type: 'pass' });
    await settle();
    app.tap('.PhoneDoc__end button');
    await settle();
    time.now += 5 * 60_000;
    app.send({ type: 'pass' });
    await settle();
    app.tap('.PhoneDoc__end button');
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'ended' }); });
    expect(app.log('set_end').pop()).toMatchObject({ set: app.log('set_start')[1].set, reason: 'time' });
    expect(app.log('answer').map(({ set }) => set)).toEqual([first.set, ...Array<unknown>(2).fill(app.log('set_start')[1].set)]);
    expect(app.parts.summary).toBeTruthy();
  });
});

describe('what is given to read first', () => {
  it('has one button, Next, which goes on to a question on what was read', async () => {
    const app = await begun();
    // The second miss in a row on a skill that has a sheet brings an example of it.
    for (let k = 0; k < 40 && app.up.view().phase !== 'reading'; k += 1) {
      await app.up.check({ kind: 'choice', given: 'a', ok: false });
      await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'checked', saved: 'saved' }); });
      app.tap('.PhoneDoc__end button');
      await settle();
    }
    const read = app.up.view();
    if (read.phase !== 'reading') throw new Error('nothing was given to read');
    await vi.waitFor(() => { expect(app.root.querySelector('.PhoneDoc__kicker')?.textContent).toBe('Read first'); });
    const buttons = [...app.root.querySelectorAll('.PhoneDoc__end button')];
    expect(buttons.map(button => button.textContent)).toEqual(['Next']);
    app.tap('.PhoneDoc__end button');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', pick: { skill: read.skill } }); });
  });
});
