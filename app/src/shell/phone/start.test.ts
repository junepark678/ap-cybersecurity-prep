// @vitest-environment jsdom
// Start does what the page shows (#706): the skill that the card on Practice names, and with it the widget, the
// shortcuts and the reminder, is the skill of the question that Start opens. Held over walks through the app as a
// learner goes through it, each the same in every run.
import { describe, expect, it, vi } from 'vitest';
import type { Program } from '../../trainer/types';
import type { Length } from './contract';
import { asked as shownIn, begun, device, drillOn, eachTest, index, phone, settle, SKILL, time, type Phone } from './driver';

eachTest();

const PROGRAMS = [...new Set(index.skills.filter(({ id }) => index.pools[id]?.length).map(({ program }) => program))];
const asked = (program: Program): string[] => index.skills.filter(skill => skill.program === program && index.pools[skill.id]?.length).map(({ id }) => id);
const LENGTHS: readonly Length[] = [0, 5, 10, 20];

interface Walk {
  app: Phone;
  /** The programs that are switched on. */
  on: Set<Program>;
  /** What was done, for the words of a failure. */
  trail: string[];
  /** A number from 0 up to 1, the same in every run of this walk. */
  chance(): number;
}
const from = <T>({ chance }: Walk, of: readonly T[]): T => of[Math.floor(chance() * of.length)]!;
const skillOf = (walk: Walk): string | null => walk.on.size ? from(walk, asked(from(walk, [...walk.on]))) : null;

/** Waits until what the engine says no longer changes. */
async function rest({ app }: Walk) {
  for (let same = 0, last = ''; same < 2;) {
    await settle(12);
    const now = JSON.stringify([app.parts.practice, app.parts.question, app.signals.length]);
    same = now === last ? same + 1 : 0;
    last = now;
  }
}
/** On Practice, as after Back from anywhere. */
async function practice(walk: Walk) {
  walk.app.at('practice');
  await rest(walk);
}
/** On the question page, as the phone goes there after what it has just sent. */
async function question(walk: Walk) {
  walk.app.at('question');
  await rest(walk);
}

const has = ({ app }: Walk, selector: string): boolean => !!app.root.querySelector(selector);
/** Whether a question holds what was entered and is not kept: that keeps its set, whatever else was chosen. */
const holds = ({ app }: Walk): boolean => [app.sets, app.up].some(sets => {
  const view = sets.view();
  return view.phase === 'question' ? view.text !== '' : view.phase === 'checked' && view.saved !== 'saved';
});
/** Enters an answer to the question on the page, and checks it unless it is only to be `entered`. False where no question is there to answer. */
async function answer(walk: Walk, entered = false): Promise<boolean> {
  const { app } = walk;
  if (has(walk, '.PhoneDoc__end') || has(walk, '.PhoneDoc__kicker')) return false;
  const options = [...app.root.querySelectorAll<HTMLElement>('[data-option]')], field = app.root.querySelector<HTMLInputElement>('.PhoneEntry__field');
  if (options.length) {
    app.tap(`[data-option="${from(walk, options).dataset.option}"]`);
    await settle();
    // A question that is already answered takes nothing.
    if (!has(walk, '.PhoneChoice__check')) return false;
    if (!entered) app.tap('.PhoneChoice__check');
  } else if (field) {
    field.value = from(walk, ['1', '2', 'x']);
    field.dispatchEvent(new Event('input', { bubbles: true }));
    await settle();
    if (!entered) app.tap('.PhoneEntry button');
  } else return false;
  await rest(walk);
  return true;
}
/** Next, on the page of an answer or of something to read first. */
async function next(walk: Walk) {
  if (!has(walk, '.PhoneDoc__end .PhoneButton')) return;
  walk.app.tap('.PhoneDoc__end .PhoneButton:last-child');
  await rest(walk);
}

/** What a learner does between two looks at Practice. Each leaves the app wherever it ends. */
const STEPS: Record<string, (walk: Walk) => Promise<string>> = {
  /** Answers on the question page, where the walk stands after Start. */
  async answers(walk) {
    const count = 1 + Math.floor(walk.chance() * 3), last = from(walk, ['next', 'checked', 'entered']);
    for (let k = 0; k < count; k += 1) {
      await next(walk);
      if (!await answer(walk, last === 'entered' && k === count - 1)) break;
    }
    if (last === 'next') await next(walk);
    return `${count} ${last}`;
  },
  async drill(walk) {
    const skill = skillOf(walk), how = from(walk, ['looked', 'answered', 'entered']);
    if (!skill) return 'nothing';
    await practice(walk);
    walk.app.at('skill', skill);
    walk.app.send({ type: 'drill', skill });
    await question(walk);
    if (how !== 'looked') await answer(walk, how === 'entered');
    return `${skill} ${how}`;
  },
  async focus(walk) {
    const skill = skillOf(walk), how = from(walk, ['read', 'asked', 'answered']);
    if (!skill || !index.sheets.some(sheet => sheet.skill === skill)) return 'nothing';
    await practice(walk);
    walk.app.at('skill', skill);
    walk.app.send({ type: 'focus', skill, minutes: 15 });
    await question(walk);
    if (how !== 'read') {
      await walk.app.sets.next();
      await rest(walk);
      if (how === 'answered') await answer(walk);
    }
    return `${skill} ${how}`;
  },
  /** The quick checks of a sheet that is read from the page of its skill. */
  async checks(walk) {
    const skill = skillOf(walk), { app } = walk;
    if (!skill || !index.sheets.some(sheet => sheet.skill === skill)) return 'nothing';
    await practice(walk);
    app.at('skill', skill);
    app.at('sheet', skill);
    await rest(walk);
    const before = app.signals.length;
    if (!has(walk, '.PhoneDoc__end .PhoneButton')) return `${skill} has none`;
    app.tap('.PhoneDoc__end .PhoneButton');
    await rest(walk);
    if (!app.signals.slice(before).some(signal => signal.type === 'open')) return `${skill} not begun`;
    await question(walk);
    const answered = walk.chance() < 0.5 && await answer(walk);
    return `${skill}${answered ? ' answered' : ''}`;
  },
  async level(walk) {
    if (!walk.on.size) return 'nothing';
    const program = from(walk, [null, ...walk.on]), count = Math.floor(walk.chance() * 3);
    await practice(walk);
    walk.app.send({ type: 'placement', program });
    await question(walk);
    for (let k = 0; k < count && await answer(walk); k += 1) await next(walk);
    const entered = walk.chance() < 0.3 && await answer(walk, true);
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
    const program = index.skills.find(({ id }) => id === skill)!.program, how = from(walk, ['row', 'grid', 'grid now', 'everything']);
    await practice(walk);
    if (how === 'row') {
      app.send({ type: 'start-in', program });
      await question(walk);
    } else if (how === 'everything') app.send({ type: 'practise', program: null, skills: [] });
    else {
      app.at('skills');
      app.send({ type: 'practise', program: null, skills: [skill], now: how === 'grid now' });
      if (how === 'grid now') await question(walk);
    }
    return `${how} ${how === 'row' ? program : how === 'everything' ? '' : skill}`;
  },
  /** The app is closed and opened: anew, or by the system under the page it was on. */
  async restart(walk) {
    const how = from(walk, ['anew', 'restored']), page = walk.app.parts.practice?.length === 0 && how === 'anew' ? 'question' : 'practice';
    await practice(walk);
    walk.app.root.remove();
    walk.app = await phone(walk.app.native, page, how === 'restored');
    return `${how} at ${page}`;
  },
  async wait(walk) {
    const minutes = from(walk, [1, 7, 45, 13 * 60]);
    time.now += minutes * 60_000;
    return `${minutes} min`;
  },
};

/** The page that Start leads to, as the phone opens it. The skill of its question, or null where it shows none. */
async function started(walk: Walk): Promise<string | null> {
  const { app } = walk, before = app.signals.length;
  app.send({ type: 'start' });
  const serial = app.at('question');
  await vi.waitFor(() => {
    expect(app.parts.document?.serial === serial || app.signals.slice(before).some(({ type }) => type === 'leave' || type === 'ended' || type === 'placed')).toBe(true);
  }, { timeout: 400, interval: 10 }).catch(() => {});
  await rest(walk);
  return app.signals.slice(before).some(({ type }) => type === 'leave') ? null : app.parts.question?.skill.id ?? null;
}

async function walkOf(seed: number, steps: number): Promise<Walk> {
  let state = seed;
  const app = await phone(device(), 'onboarding');
  const walk: Walk = {
    app, on: new Set(['cy', 'sat-rw']), trail: [],
    chance: () => (state = (state * 1_103_515_245 + 12_345) % 2_147_483_648) / 2_147_483_648,
  };
  app.send({ type: 'begin', programs: [...walk.on], exams: [], placement: false });
  await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'begun' }); });
  await question(walk);
  for (let step = 0; step < steps; step += 1) {
    const name = from(walk, Object.keys(STEPS));
    walk.trail.push(`${name} ${await STEPS[name]!(walk)}`.trim());
    // From Practice, or from wherever the walk stands, as a tap on the widget starts.
    if (walk.chance() < 0.3) {
      walk.trail.push('stays');
      await rest(walk);
    } else await practice(walk);
    const named = walk.app.parts.practice!.next?.id ?? null, held = holds(walk);
    // Without a skill the card has no Start. The widget still sends one.
    const opened = await started(walk);
    expect(opened, `after ${walk.trail.join(', ')}`).toBe(named);
    if (!walk.on.size && !held) expect(named, `with every program off, after ${walk.trail.join(', ')}`).toBeNull();
  }
  return walk;
}

describe('what the card names is what Start opens', () => {
  it.each([11, 23, 37, 41, 58, 64, 79, 86, 92, 105, 113, 127])('on walk %i', async seed => {
    await walkOf(seed, 9);
  }, 60_000);

  it('after a set of a skill\'s page with Next up on: the question of Next up, and not that skill', async () => {
    const app = await phone(device(), 'onboarding'), walk: Walk = { app, on: new Set(['cy', 'sat-rw']), trail: [], chance: () => 0 };
    app.send({ type: 'begin', programs: ['cy', 'sat-rw'], exams: [], placement: false });
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'begun' }); });
    await question(walk);
    await practice(walk);
    const waits = app.parts.practice!.next!.id, skill = asked('cy').find(id => id !== waits)!;
    app.at('skill', skill);
    app.send({ type: 'drill', skill });
    await question(walk);
    expect(app.parts.question).toMatchObject({ skill: { id: skill } });
    await answer(walk);
    await practice(walk);
    expect(app.parts.practice).toMatchObject({ next: { id: waits }, open: false });
    expect(await started(walk)).toBe(waits);
  });

  it('with every program off: nothing to ask, and no question that was there before', async () => {
    const app = await phone(device(), 'onboarding'), walk: Walk = { app, on: new Set(['cy', 'sat-rw']), trail: [], chance: () => 0 };
    app.send({ type: 'begin', programs: ['cy', 'sat-rw'], exams: [], placement: false });
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'begun' }); });
    await question(walk);
    await answer(walk);
    await STEPS['all off']!(walk);
    await practice(walk);
    expect(app.parts.practice!.next).toBeNull();
    expect(await started(walk)).toBeNull();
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
    // A first miss on a skill that has a sheet brings its key idea.
    for (let k = 0; k < 12 && app.up.view().phase !== 'reading'; k += 1) {
      await app.up.check({ kind: 'choice', given: 'a', ok: false });
      await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'checked', saved: 'saved' }); });
      await app.up.next();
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
