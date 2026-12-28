// @vitest-environment jsdom
// Let the engine run on after the last tap, without sending the next page. This is the interval in which
// Android can still be drawing the question on its way out, even if the result is already known (#724).
import { expect, it, vi } from 'vitest';
import { begun, eachTest, index, packs, phone, SKILL, settle, time, type Phone } from './driver';
import { droppedItem, droppedPack } from '../../testing/dropped-pack';
import { lineWriter } from '../../testing/trainer-log';
import type { SetController } from '../../trainer/set';

eachTest();

const button = '.PhoneDoc__end .PhoneButton:last-child';
const wait = (until: () => boolean) => vi.waitFor(() => expect(until()).toBe(true), { interval: 5 });

/** The document has one keyed root per question or stage. Name that node once, when it first appears.
 * Don't ask the controller what the old node shows after the controller has moved on. */
function watch(app: Phone, sets: SetController, serial: number) {
  const names = new WeakMap<Element, { key: string; title: string }>();
  const changes: string[] = [];
  const see = () => {
    const node = app.root.querySelector('.PhoneDoc'), view = sets.view();
    if (node && !names.has(node) && view.phase !== 'idle' && view.phase !== 'ended') {
      const ask = view.phase === 'question' || view.phase === 'checked' ? view : null;
      const skill = ask?.pick.skill ?? (view.phase === 'reading' ? view.skill : view.plan.skills[0]);
      names.set(node, { key: [view.plan.set, ask?.n, ask?.pick.item ?? view.phase, skill].join('/'),
        title: index.skills.find(row => row.id === skill)!.title });
    }
    const name = node && names.get(node), title = app.parts.question?.skill.title;
    const line = JSON.stringify([app.parts.document?.serial, title, name?.key]);
    if (line !== changes[changes.length - 1]) changes.push(line);
    return { title, name };
  };
  const observer = new MutationObserver(see);
  observer.observe(app.root, { subtree: true, childList: true, characterData: true, attributes: true });
  app.snapshots.add(see);
  function same() {
    const { title, name } = see();
    expect(app.parts.document?.serial).toBe(serial);
    expect(name).toBeTruthy();
    expect(title).toBe(name?.title);
    expect(changes).toHaveLength(1);
  }
  see();
  return {
    same,
    async step(selector = button) {
      same();
      const before = changes[0];
      app.tap(selector);
      await settle();
      see();
      // A learner's step can give the visit one new question. A terminal signal gives it none.
      if (sets.view().phase === 'ended') expect(changes).toEqual([before]);
      else {
        expect(changes).toHaveLength(2);
        changes.shift();
      }
      same();
    },
    stop() { observer.disconnect(); app.snapshots.delete(see); },
  };
}

const ways = ['checks', 'skill', 'focus', 'placement', 'again', 'focus again', 'next', 5, 10, 20] as const;
const exits = ['done', 'back', 'answered back', 'empty', 'retry'] as const;
const rows = ways.flatMap(way => [true, false].flatMap(on => exits.map(exit => ({ way, on, exit }))));

it.each(rows)('$way, Next up $on, $exit', async ({ way, on, exit }) => {
  const focus = way === 'focus' || way === 'focus again';
  const app = await begun(), { send, at, parts, signals } = app;
  at('practice');
  // Next up and minutes are mutually exclusive lengths. Open the real set first, then also test
  // a change of that switch behind an acknowledged question.
  const length = typeof way === 'number' ? way : on || way === 'next' ? 0 : 5;
  send({ type: 'length', length });
  await wait(() => parts.practice?.length === length);
  if (way === 'checks') {
    at('skill', SKILL);
    at('sheet', SKILL);
    await wait(() => !!app.root.querySelector(button));
    app.tap(button);
    await wait(() => signals.some(s => s.type === 'open'));
  } else if (way === 'skill' || way === 'again' || focus) {
    at('skill', SKILL);
    if (focus) send({ type: 'focus', skill: SKILL, minutes: 15 });
    else send({ type: 'drill', skill: SKILL });
  } else if (way === 'placement') {
    at('settings');
    send({ type: 'placement', program: 'cy' });
  } else send({ type: 'start' });
  const sets = way === 'next' ? app.up : app.sets;
  let serial = at('question');
  await wait(() => parts.document?.serial === serial);
  if (way === 'again' || way === 'focus again') {
    if (focus) await sets.next();
    await sets.dontKnow('choice');
    await sets.end();
    await wait(() => !!parts.summary);
    at('summary');
    send({ type: 'start' });
    serial = at('question');
    await wait(() => parts.document?.serial === serial);
    expect(sets.view()).toMatchObject({ plan: { mode: focus ? 'focus' : 'skill', skills: [SKILL] } });
  }
  const seen = watch(app, sets, serial);
  const first = signals.length;
  app.backend.next!.device.set(on);
  app.hide(true);
  app.hide(false);
  await settle();
  seen.same();
  if (focus) {
    expect(sets.view().phase).toBe('reading');
    await seen.step();
  }
  if (exit === 'empty') {
    const write = lineWriter();
    await app.backend.log.importLines(packs.flatMap(pack => pack.items.map(({ id, rev }) =>
      write('00000000000000c1', { type: 'flag', t: time.now, item: id, rev, reason: 'hide', on: true }))));
    await settle();
    seen.same();
  }
  if (exit !== 'back') {
    if (exit === 'retry') app.native.store.fail('append', 'no-space');
    await sets.dontKnow('choice');
    await settle();
    seen.same();
    if (exit === 'retry') {
      expect(sets.view()).toMatchObject({ phase: 'checked', saved: 'failed' });
      app.native.store.fail('append', null);
      app.tap('.PhoneNotice .PhoneButton');
      await wait(() => !parts.question?.unsaved);
      seen.same();
    }
  }
  if (exit === 'back' || exit === 'answered back') {
    seen.stop();
    at('practice');
    await settle();
    expect(signals.slice(first).filter(s => s.type === 'ended')).toEqual([]);
    return;
  }
  if (way === 'next' && exit !== 'empty') {
    await seen.step();
    seen.stop();
    return;
  }
  const stages = new Set<string>();
  for (let count = 0; count < 40 && sets.view().phase !== 'ended'; count++) {
    stages.add(sets.view().phase);
    if (sets.view().phase === 'question') {
      if (exit !== 'empty') for (let i = 0; i < 4; i++) { time.now += 300_000; sets.time(); }
      await sets.dontKnow('choice');
      await settle();
      seen.same();
    }
    if (sets.view().phase === 'timeup' && exit === 'retry' && !stages.has('extended')) {
      stages.add('extended');
      await seen.step('.PhoneDoc__end .PhoneButton--text');
    } else await seen.step();
  }
  expect(sets.view().phase).toBe('ended');
  if (focus) expect(stages.has(exit === 'empty' ? 'spare' : 'timeup')).toBe(true);
  const end = way === 'placement' ? 'placed' : way === 'next' ? 'leave' : 'ended';
  expect(signals.slice(first)).toContainEqual({ type: end });
  const last = app.root.textContent, title = structuredClone(parts.question);
  app.hide(true);
  app.hide(false);
  await settle();
  seen.same();
  expect(app.root.textContent).toBe(last);
  expect(parts.question).toEqual(title);
  seen.stop();
  if (end === 'ended') expect(parts.summary).toBeTruthy();
  at(end === 'ended' ? 'summary' : end === 'placed' ? 'level' : 'practice');
  await settle();
  expect(parts.question).toEqual(title);
  expect(app.root.textContent).toBe(last);
});

it('follows its own set to another question, with the title, and never stands dead', async () => {
  const app = await begun();
  app.at('skill', SKILL);
  app.send({ type: 'drill', skill: SKILL });
  const serial = app.at('question');
  await wait(() => app.parts.document?.serial === serial);
  await app.sets.start({ mode: 'skill', minutes: 5, skills: ['cy-1-1'], program: null });
  await settle();
  expect(app.root.inert).toBe(false);
  watch(app, app.sets, serial).same();
  expect(app.parts.question).toMatchObject({ skill: { id: 'cy-1-1' }, own: true });
  app.send({ type: 'start-in', program: 'sat-rw' });
  await wait(() => app.parts.question?.own === false && app.parts.document?.serial === serial);
  expect(app.root.inert).toBe(false);
});

// The set of Next up is over after half a day out of sight, and it asks on in a new one.
it.each([['a first question', 1, false], ['a first question with a choice', 1, true], ['a later question', 2, false],
  ['a later question with a choice', 2, true], ['an answer', 1, null]] as const)('goes on after a night on %s', async (_, n, chosen) => {
  const app = await begun();
  app.at('practice');
  app.send({ type: 'start' });
  const serial = app.at('question');
  await wait(() => app.parts.document?.serial === serial);
  const check = async () => {
    if (!app.root.querySelector('[data-option][aria-checked="true"]')) app.tap('[data-option]');
    await settle();
    app.tap('.PhoneChoice__check');
    await wait(() => { const view = app.up.view(); return view.phase === 'checked' && view.saved === 'saved'; });
    await settle();
  };
  if (n === 2 || chosen === null) await check();
  if (n === 2) { app.tap(button); await settle(); }
  if (chosen) { app.tap('[data-option]'); await settle(); }
  const before = app.up.view(), answers = app.log('answer').length;
  app.hide(true);
  await settle();
  time.now += 13 * 3_600_000;
  app.hide(false);
  await settle(60);
  const view = app.up.view();
  expect(view.phase).toBe('question');
  if (before.phase === 'question' && view.phase === 'question') expect(view.pick.item).toBe(before.pick.item);
  expect(app.root.inert).toBe(false);
  watch(app, app.up, serial).same();
  await check();
  expect(app.log('answer')).toHaveLength(answers + 1);
  app.tap(button);
  await wait(() => app.up.view().phase !== 'checked');
});

it('holds a failed end for Try again, then frees it even if the phone ignores the result', async () => {
  const app = await begun();
  app.at('skill', SKILL);
  app.send({ type: 'drill', skill: SKILL });
  const serial = app.at('question');
  await wait(() => app.parts.document?.serial === serial);
  await app.sets.dontKnow('choice');
  await settle();
  const seen = watch(app, app.sets, serial);
  app.native.store.fail('append', 'no-space');
  await app.sets.end();
  await settle();
  expect(app.signals).toContainEqual({ type: 'fault', kind: 'save' });
  expect(app.signals).not.toContainEqual({ type: 'ended' });
  seen.same();
  app.native.store.fail('append', null);
  app.send({ type: 'retry' });
  await wait(() => !!app.parts.summary);
  seen.same();
  seen.stop();
  const sheet = app.at('sheet', SKILL);
  await wait(() => app.parts.document?.serial === sheet);
  expect(app.root.querySelector('.PhoneDoc--sheet')).toBeTruthy();
  const back = app.at('question');
  await wait(() => app.parts.document?.serial === back);
  expect(app.parts.question?.own).toBe(false);
});

/** At the last answer of a set, with Done on the page. */
async function atDone(way: 'placement' | 'skill' | 'checks') {
  const app = await begun(way === 'placement');
  if (way !== 'placement') {
    app.at('practice');
    await settle();
    app.at('skill', SKILL);
    if (way === 'checks') {
      app.at('sheet', SKILL);
      await wait(() => !!app.root.querySelector(button));
      app.tap(button);
      await wait(() => app.signals.some(s => s.type === 'open'));
    } else app.send({ type: 'drill', skill: SKILL });
    const serial = app.at('question');
    await wait(() => app.parts.document?.serial === serial);
  }
  await wait(() => !!app.parts.document);
  for (let n = 0; n < 40; n++) {
    await app.sets.dontKnow('choice');
    await settle();
    const view = app.sets.view();
    if (view.phase === 'checked' && view.last) return app;
    app.tap(button);
    await wait(() => app.sets.view().phase === 'question');
    await settle();
  }
  throw new Error('no last question');
}

it.each(['placement', 'skill', 'checks'] as const)('keeps the title of the page that goes while Done is still saving (%s)', async way => {
  const app = await atDone(way), title = app.parts.question!.skill.title, text = app.root.textContent;
  const release = app.slow();
  app.tap(button);
  await wait(() => app.sets.view().phase === 'ended');
  if (way === 'checks') app.at('sheet', SKILL);
  else if (way === 'skill') app.at('skill', SKILL);
  else app.at('practice');
  release();
  await settle(60);
  expect(app.sets.view()).toMatchObject({ phase: 'ended', saved: 'saved' });
  expect(app.parts.question?.skill.title).toBe(title);
  if (way !== 'checks') expect(app.root.textContent).toBe(text);
});

it.each([['placement', 'tap'], ['skill', 'tap'], ['skill', 'return']] as const)('tries a failed end again without its bar (%s, %s)', async (way, how) => {
  const app = await atDone(way), answers = app.log('answer').length, first = app.signals.length;
  app.native.store.fail('append', 'no-space');
  app.tap(button);
  await wait(() => app.signals.slice(first).some(s => s.type === 'fault'));
  // Still full: it says so once more. The bar is gone by itself each time.
  document.body.click();
  await wait(() => app.signals.slice(first).filter(s => s.type === 'fault').length === 2);
  app.native.store.fail('append', null);
  if (how === 'tap') document.body.click();
  else { app.hide(true); app.hide(false); }
  await wait(() => app.signals.slice(first).some(s => s.type === (way === 'placement' ? 'placed' : 'ended')));
  expect(app.log('set_end')).toHaveLength(1);
  expect(app.log('answer')).toHaveLength(answers);
});

it.each(['alive', 'closed by the system'])('leaves a question whose set was over by the time its sheet is closed (%s)', async how => {
  let app = await begun();
  app.at('practice');
  app.send({ type: 'length', length: 5 });
  await wait(() => app.parts.practice?.length === 5);
  app.at('skill', SKILL);
  app.send({ type: 'drill', skill: SKILL });
  let serial = app.at('question');
  await wait(() => app.parts.document?.serial === serial);
  serial = app.at('sheet', SKILL);
  await wait(() => app.parts.document?.serial === serial);
  app.hide(true);
  await settle();
  if (how !== 'alive') app.close();
  time.now += 13 * 3_600_000;
  if (how === 'alive') app.hide(false);
  else app = await phone(app.native, 'sheet', true, { skill: SKILL, over: true });
  await wait(() => app.log('set_end').length === 1 && !!app.parts.document);
  await settle();
  const first = app.signals.length;
  app.at('question');
  await settle(60);
  expect(app.signals.slice(first)).toContainEqual({ type: 'leave' });
  app.at('practice');
  app.send({ type: 'start' });
  serial = app.at('question');
  await wait(() => app.parts.document?.serial === serial);
  expect(app.root.inert).toBe(false);
});

it('waits under a closed sheet for a question of Next up whose pack is still being read', async () => {
  const before = await begun(), { folder } = before.native;
  before.at('practice');
  folder.files.set('packs/mine.json', JSON.stringify(droppedPack('mine', Array.from({ length: 40 }, (_, n) => droppedItem('mine', n + 1, SKILL)))));
  folder.setState('ready');
  await before.backend.sync!.retry();
  before.send({ type: 'practise', program: null, skills: [SKILL], now: true });
  let serial = before.at('question');
  await wait(() => before.parts.document?.serial === serial);
  before.tap('[data-option="a"]');
  await settle(80);
  const left = before.up.view();
  expect(left).toMatchObject({ phase: 'question', text: 'a', pick: { item: expect.stringMatching(/^x-/) } });
  serial = before.at('sheet', SKILL);
  await wait(() => before.parts.document?.serial === serial);
  before.close();
  const read = folder.read.bind(folder);
  let arrived = () => {};
  const late = new Promise<void>(done => { arrived = done; });
  vi.spyOn(folder, 'read').mockImplementation(async (...asked) => {
    if (asked[0] === 'packs/mine.json') await late;
    return read(...asked);
  });
  const app = await phone(before.native, 'sheet', true, { skill: SKILL, over: true });
  await wait(() => app.parts.document?.serial === 1);
  serial = app.at('question');
  arrived();
  await wait(() => app.parts.document?.serial === serial && !!app.parts.question);
  expect(app.up.view()).toMatchObject({ phase: 'question', text: 'a', pick: (left as Extract<typeof left, { phase: 'question' }>).pick });
  expect(app.signals).not.toContainEqual({ type: 'leave' });
  expect(app.root.inert).toBe(false);
});

it.each(['skill', 'placement', 'missing'])('releases an ignored leave on the next Start (%s)', async way => {
  const app = await begun();
  app.at('practice');
  if (way === 'missing') {
    // The bank names the question but the pack no longer contains it.
    for (const pack of packs) vi.spyOn(pack.items, 'find').mockReturnValue(undefined);
  }
  if (way === 'placement') app.send({ type: 'placement', program: 'cy' });
  else app.send({ type: 'drill', skill: SKILL });
  const serial = app.at('question');
  await wait(() => app.parts.document?.serial === serial);
  const seen = watch(app, app.sets, serial);
  if (way === 'missing') app.tap(button);
  else await app.sets.end();
  await wait(() => app.signals.some(s => s.type === 'leave'));
  await settle();
  seen.same();
  expect(app.root.inert).toBe(true);
  seen.stop();
  app.send({ type: 'start-in', program: 'sat-rw' });
  await wait(() => app.parts.document?.serial === serial && !app.root.inert);
  expect(app.parts.question?.own).toBe(false);
});

it.each(['Start', 'away'])('finishes a placement left at the last answer (%s)', async how => {
  const app = await begun(true);
  await wait(() => !!app.parts.document);
  const seen = watch(app, app.sets, app.parts.document!.serial);
  for (let n = 0; n < 40; n++) {
    await app.sets.dontKnow('choice');
    await settle();
    seen.same();
    const view = app.sets.view();
    if (view.phase === 'checked' && view.last) break;
    await seen.step();
  }
  expect(app.sets.view()).toMatchObject({ phase: 'checked', last: true });
  seen.stop();
  // The learner either goes Back instead of pressing Done, or goes Back while Done is saving.
  const release = app.slow();
  if (how === 'away') {
    app.tap(button);
    await wait(() => app.sets.view().phase === 'ended');
  }
  const title = app.parts.question!.skill.title;
  app.at('practice');
  release();
  await settle();
  expect(app.parts.question?.skill.title).toBe(title);
  app.send({ type: 'start' });
  const serial = app.at('question');
  await wait(() => app.parts.document?.serial === serial);
  expect(app.parts.question?.own).toBe(false);
  expect(app.signals).not.toContainEqual({ type: 'placed' });
});
