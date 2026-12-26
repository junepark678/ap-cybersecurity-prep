// The steps of the release acceptance (#559) that run on the two apps: two weeks of use on two devices, an update over
// the previous release, and no network connection. trainer-sync.mjs holds the devices; its controls are in
// trainer-controls.mjs. Learners here are synthetic.

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';

import { PACKAGE } from '../e2e-android/device.mjs';
import { netRows, socketInodes } from './procfs.mjs';
import { NAMES } from './trainer-controls.mjs';

const DAY = 86_400_000, DAYS = 14, SEED = 559;
// 700 a device, the 1,400 of the box. A smaller number is for trying the step itself.
const PER_DEVICE = Number(process.env.APCY_TWO_WEEKS_ANSWERS ?? 700);
const sha256 = file => createHash('sha256').update(readFileSync(file)).digest('hex');
const localDay = (t, zone) => new Intl.DateTimeFormat('en-CA', { timeZone: zone }).format(t);

/** Mulberry32: the same fortnight on every run. */
function random(seed) {
  let a = seed >>> 0;
  return () => {
    a = a + 0x6d2b79f5 >>> 0;
    let t = Math.imul(a ^ a >>> 15, a | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

/** `total` answers over the days a device is used: between 40 and 60 parts each, so that no two days are alike. */
function quotas(total, used, rng) {
  const parts = used.map(on => on ? 40 + Math.floor(rng() * 21) : 0);
  const sum = parts.reduce((a, b) => a + b, 0);
  const made = parts.map(part => Math.floor(total * part / sum));
  for (let left = total - made.reduce((a, b) => a + b, 0), k = 0; left; k = (k + 1) % used.length) if (used[k]) { made[k] += 1; left -= 1; }
  return made;
}

/** The fortnight: days are 0 to 13, the last one is today. */
const PLAN = {
  onlyPhone: [4], onlyDesktop: [11],
  // Syncthing off on one side for several days, once on each side.
  phoneApart: [2, 3, 4], desktopApart: [8, 9, 10],
  programOff: [5, 6, 7],
  chosen: [1, 6, 9, 12],
  nextUp: { phone: [0, 1, 6, 7, 11, 12, 13], desktop: [6, 12] },
  desktopRestarts: [3, 5, 8, 11, 13],
  middle: 6,
};

export function releaseSteps(ctx) {
  const { options, sdk, image, phone, adb, sh, note, until, sleep, zone } = ctx;

  // ---- What the apps have open ---------------------------------------------------------------------------------------

  /** Internet sockets that the app's processes hold, and the interfaces their network namespace has. */
  function desktopSockets(desktop, seen) {
    for (const pid of desktop.pids()) {
      const owned = socketInodes(pid);
      for (const row of netRows(`/proc/${pid}`)) {
        if (owned.has(row.inode)) seen.sockets.add(`${row.protocol} ${row.local.ip} to ${row.remote.ip} ${row.state}`);
      }
      try {
        for (const line of readFileSync(`/proc/${pid}/net/dev`, 'utf8').split('\n').slice(2)) if (line.includes(':')) seen.interfaces.add(line.split(':')[0].trim());
      } catch { /* gone */ }
    }
    seen.samples += 1;
  }
  const appUid = () => Number(sh(`su 0 stat -c %u /data/data/${PACKAGE}`).trim());
  /** Lines of the phone's socket tables that are the app's. */
  function phoneSockets(uid, seen) {
    const text = sh('su 0 cat /proc/net/tcp /proc/net/tcp6 /proc/net/udp /proc/net/udp6');
    const rows = text.split('\n').map(line => line.trim().split(/\s+/)).filter(columns => /^\d+:$/.test(columns[0]));
    seen.lines = Math.max(seen.lines, rows.length);
    for (const columns of rows) if (Number(columns[7]) === uid) seen.sockets.add(columns.slice(1, 4).join(' '));
    seen.samples += 1;
  }
  /** Samples both apps every few seconds until the returned function is called, which gives what was seen. */
  function watch(desktop, uid, every = 5000) {
    const onDesktop = { samples: 0, sockets: new Set(), interfaces: new Set() }, onPhone = { samples: 0, sockets: new Set(), lines: 0 };
    let failed = 0;
    const sample = () => {
      try { if (desktop?.()?.container) desktopSockets(desktop(), onDesktop); } catch { failed += 1; }
      try { if (uid) phoneSockets(uid, onPhone); } catch { failed += 1; }
    };
    const timer = setInterval(sample, every);
    return () => {
      clearInterval(timer);
      sample();
      return {
        ...(desktop ? { desktop: { samples: onDesktop.samples, interfaces: [...onDesktop.interfaces], internetSocketsOfTheApp: [...onDesktop.sockets] } } : {}),
        ...(uid ? { phone: { samples: onPhone.samples, socketLinesOfTheAppUid: [...onPhone.sockets], mostLinesInTheTables: onPhone.lines } } : {}),
        samplesThatFailed: failed,
      };
    };
  }

  // ---- What both apps are told ---------------------------------------------------------------------------------------

  /** Moves the Next up switch where the build has one. Null where it has none. */
  async function setNextUp(side, on) {
    await side.go('Start');
    return side.page(async on => {
      await wait(300);
      const found = nextUpSwitch();
      if (!found) return null;
      if (found.checked !== on) { found.click(); await wait(800); }
      return nextUpSwitch()?.checked ?? on;
    }, on);
  }
  async function setProgram(side, name, on) {
    await side.go('Settings');
    return side.page(async (name, on) => {
      const found = find(new RegExp(`^${name}$`), 'input[role="switch"]');
      if (!found) return false;
      if (found.checked !== on) { found.click(); await wait(800); }
      return true;
    }, name, on);
  }
  /** `count` answers, right, wrong and "I don't know", in stretches: between two the set is left, and taken up or not. */
  async function practise(side, count, rng, tally) {
    for (let left = count; left;) {
      const some = Math.min(left, 6 + Math.floor(rng() * 14));
      const kinds = Array.from({ length: some }, () => { const r = rng(); return r < 0.62 ? 'right' : r < 0.84 ? 'wrong' : 'unknown'; });
      const fresh = rng() < 0.3;
      await side.go('Start');
      await side.page(async (kinds, fresh) => { for (const [k, kind] of kinds.entries()) await respond(kind, fresh && k === 0); }, kinds, fresh);
      for (const kind of kinds) tally[kind] += 1;
      left -= some;
    }
  }
  /** A set of chosen skills: from the grid where the build has one, of one skill from its page where it has not. */
  async function practiseChosen(side, count, rng) {
    await side.go('Skills');
    const picks = [rng(), rng(), rng()];
    const how = await side.page(async picks => {
      await wait(500);
      const grid = find(NAMES.choose);
      if (grid) {
        grid.click();
        await press(NAMES.allSkills);
        await wait(300);
        const tiles = [...document.querySelectorAll('input[type="checkbox"]')].filter(box => /, (Shaky|Building|Solid|New)/.test(label(box)));
        const chosen = [...new Set(picks.map(pick => Math.floor(pick * tiles.length)))].map(k => tiles[k]);
        for (const box of chosen) { box.click(); await wait(100); }
        await press(NAMES.practiseChosen);
        await wait(800);
        return { by: 'the grid', skills: chosen.map(box => label(box).split(',')[0]) };
      }
      // The list also holds skills that this build has no questions for yet, so the pick is among those it has.
      const index = await registered('index.js', 'trainer/index');
      const asked = new Set(index.packs.flatMap(pack => pack.skills));
      const titles = new Set(index.skills.filter(skill => asked.has(skill.id)).map(skill => skill.title));
      const rows = await until(() => {
        const all = [...document.querySelectorAll('.SkillRow')].filter(row => titles.has(row.querySelector('.SkillRow__title').textContent));
        return all.length && all;
      }, 'a skill with questions');
      const row = rows[Math.floor(picks[0] * rows.length)];
      const skill = row.querySelector('.SkillRow__title').textContent;
      row.click();
      await press(NAMES.practiseOne);
      await wait(800);
      return { by: 'the page of one skill', skills: [skill] };
    }, picks);
    for (let done = 0; done < count; done += 1) await side.page(async kind => respond(kind), rng() < 0.7 ? 'right' : 'wrong');
    if (how.by === 'the grid') {
      // Back to all skills, as the learner would.
      await side.go('Skills');
      await side.page(async () => {
        const grid = find(NAMES.choose);
        if (!grid) return;
        grid.click();
        await press(NAMES.allSkills);
        await wait(300);
        find(/^Back$/)?.click();
      });
    }
    return how;
  }

  // ---- The same on both ----------------------------------------------------------------------------------------------

  async function skillsPage(side) {
    await side.go('Skills');
    return side.page(async () => {
      await wait(1000);
      // By their text, not their layout, which differs between the two screens.
      return [...document.querySelectorAll('.TrainerList li')].filter(shown).map(row => row.textContent.replace(/\s+/g, ' ').trim());
    });
  }
  /** The page of days and numbers, Activity or Progress by build: its whole text, whatever the width of the screen shows of it. */
  async function activityPage(side) {
    await side.go('Skills');
    return side.page(async () => {
      await press(NAMES.activity);
      // The table of skills shows fewer rows on a phone than on a wide page until all are asked for.
      await wait(1000);
      find(NAMES.showAll)?.click();
      await wait(300);
      const read = () => {
        const body = document.querySelector('.TrainerPage__body').cloneNode(true);
        // Saving the log as a file is offered on the desktop only.
        for (const title of body.querySelectorAll('h2')) if (NAMES.exportTitle.test(title.textContent)) (title.closest('section') ?? title.parentElement).remove();
        return body.textContent.replace(/\s+/g, ' ').trim();
      };
      // Parts of it wait for questions to load.
      let text = '';
      for (let again = 0, same = 0; again < 120 && same < 2; again += 1) {
        await wait(700);
        const now = read();
        same = now && now === text && !now.includes('Looking at your wrong answers') ? same + 1 : 0;
        text = now;
      }
      find(/^Back$/)?.click();
      await wait(300);
      return text;
    });
  }
  async function syncCount(side, held) {
    await side.go('sync');
    return until(async () => {
      const text = await side.page(() => [...document.querySelectorAll('.TrainerSync__facts li')]
        .find(row => row.firstElementChild.textContent === 'On this device')?.lastElementChild.textContent ?? null);
      return text && Number(text.replace(/\D/g, '')) === held && text;
    }, `${side.name}'s Sync page to count ${held} answers`, 90_000, 500);
  }

  /** Waits for both to agree, then holds them against each other: lines, engine, screens. */
  async function agree(label, desktop) {
    const sides = [desktop, phone];
    note(`${label}: seconds until logs and folders agreed`, await ctx.converge(sides, 300_000));
    // Its own answers, by id, are in every log, none twice, in stored lines and in every file of the folder.
    const ids = sides.flatMap(side => ctx.ownAnswers(side));
    assert.equal(new Set(ids).size, ids.length, 'no two answers share an id');
    ctx.noneLostOrDoubled(ids, sides);
    const logs = await ctx.compare(sides);
    const held = logs[0].lines.filter(({ type }) => type === 'answer').length;
    assert.equal(held, ids.length, 'the log holds the two devices\' own answers and no other');
    note(`${label}: answers made, desktop and phone`, sides.map(side => ctx.ownAnswers(side).length));
    const rows = [], activity = [], counted = [];
    for (const side of sides) rows.push(await skillsPage(side));
    assert.ok(rows[0].length, 'the Skills page lists skills');
    assert.deepEqual(rows[1], rows[0], 'the Skills pages show the same');
    for (const side of sides) activity.push(await activityPage(side));
    assert.ok(activity[0], 'the Activity page has a text');
    assert.equal(activity[1], activity[0], 'the pages of days and numbers show the same');
    for (const side of sides) counted.push(await syncCount(side, held));
    note(`${label}: Skills rows equal on both`, rows[0].length);
    note(`${label}: Activity page, the same on both`, activity[0].slice(0, 1500));
    note(`${label}: "On this device" on the two Sync pages`, counted);
    for (const [k, side] of sides.entries()) {
      await side.go('Skills');
      await side.shot(`two-weeks-${label}-${k ? 'phone' : 'desktop'}-skills`);
    }
    return { logs, ids };
  }

  // ---- The steps -----------------------------------------------------------------------------------------------------

  const steps = {
    /** 1,400 answers over 14 simulated days on two devices. */
    async 'two-weeks'() {
      const rng = random(SEED);
      const per = {
        desktop: quotas(PER_DEVICE, Array.from({ length: DAYS }, (_, k) => !PLAN.onlyPhone.includes(k)), rng),
        phone: quotas(PER_DEVICE, Array.from({ length: DAYS }, (_, k) => !PLAN.onlyDesktop.includes(k)), rng),
      };
      const offset = day => -(DAYS - 1 - day) * DAY;
      const autoTime = sh('settings get global auto_time').trim();
      let watching = null;
      const spent = { desktop: 0, phone: 0 }, tally = { desktop: { right: 0, wrong: 0, unknown: 0 }, phone: { right: 0, wrong: 0, unknown: 0 } };
      const days = [], chosen = [], switches = { phone: null, desktop: null };
      let phoneApart = false, desktopApart = false, off = null;
      try {
        // Both clocks are on the first day before either app writes anything.
        sh('settings put global auto_time 0');
        sh(`cmd alarm set-time ${Date.now() + offset(0)}`);
        await ctx.fresh({ desktop: { isolated: true, shift: offset(0) } });
        const desktop = ctx.desktop;
        await setNextUp(phone, false);
        await setNextUp(desktop, false);
        watching = watch(() => ctx.desktop, appUid());
        for (let day = 0; day < DAYS; day += 1) {
          const about = { day, answers: { desktop: per.desktop[day], phone: per.phone[day] } };
          days.push(about);
          if (day) {
            sh(`cmd alarm set-time ${Date.now() + offset(day)}`);
            desktop.shift = offset(day);
            if (PLAN.desktopRestarts.includes(day)) { await desktop.stop(); await desktop.start(); about.desktopRestarted = true; }
            else await desktop.moveDay();
            sh(`am force-stop ${PACKAGE}`);
            await phone.launch();
          }
          if (PLAN.phoneApart.includes(day) !== phoneApart) {
            phoneApart = !phoneApart;
            if (phoneApart) ctx.fork.stop();
            else { ctx.fork.open(); await ctx.fork.connect(); await phone.launch(); }
          }
          if (PLAN.desktopApart.includes(day) !== desktopApart) {
            desktopApart = !desktopApart;
            if (desktopApart) await ctx.nodeA.kill();
            else await ctx.nodeA.start();
          }
          if (phoneApart) about.apart = 'Syncthing off on the phone';
          if (desktopApart) about.apart = 'Syncthing off on the desktop';
          if (PLAN.programOff.includes(day) && !off) {
            off = 'Calculus BC';
            if (!await setProgram(desktop, off, false)) off = null;
          } else if (!PLAN.programOff.includes(day) && off) {
            assert.ok(await setProgram(desktop, off, true));
            off = null;
          }
          if (off) about.programOff = off;
          const work = async (name, side) => {
            const count = per[name][day];
            if (!count) return;
            const next = PLAN.nextUp[name].includes(day);
            const moved = await setNextUp(side, next);
            if (next && moved) { about[`${name}NextUp`] = true; switches[name] = true; }
            const start = Date.now();
            let left = count;
            if (PLAN.chosen.includes(day)) {
              const some = Math.min(left, 8);
              chosen.push({ day, device: name, ...await practiseChosen(side, some, rng) });
              left -= some;
            }
            await practise(side, left, rng, tally[name]);
            spent[name] += (Date.now() - start) / 1000;
          };
          const before = Date.now();
          await Promise.all([work('desktop', desktop), work('phone', phone)]);
          about.seconds = Math.round((Date.now() - before) / 1000);
          console.log(`  day ${day}: ${JSON.stringify(about)}`);
          if (day === PLAN.middle) {
            await setNextUp(phone, false);
            await setNextUp(desktop, false);
            await agree('middle', desktop);
          }
        }
        await setNextUp(phone, false);
        await setNextUp(desktop, false);
        const { logs } = await agree('end', desktop);
        const shipped = await desktop.index();
        note('content version, the same in both apps', shipped.content_version);
        note('the bank of the builds that the fortnight drives', bankOf(shipped));
        const answers = logs[0].answers;
        assert.equal(answers.length, 2 * PER_DEVICE, 'every answer of the fortnight, and no other');
        const perDay = {}, result = { right: 0, wrong: 0, unknown: 0 };
        for (const { t, raw } of answers) {
          // What was submitted and how it was judged is in the stored line, not on the merged record.
          const { ok, given } = JSON.parse(raw);
          perDay[localDay(t, zone)] = (perDay[localDay(t, zone)] ?? 0) + 1;
          result[ok ? 'right' : given === null ? 'unknown' : 'wrong'] += 1;
        }
        assert.equal(Object.keys(perDay).length, DAYS, 'the answers are dated on 14 days');
        assert.ok(Object.values(result).every(count => count > 0), 'right answers, wrong ones and "I don\'t know" all occur');
        note('answers by day, as dated in the log', perDay);
        note('answers in the log: right, wrong, "I don\'t know"', result);
        const sets = logs[0].records.filter(({ type }) => type === 'set_start').map(({ raw }) => JSON.parse(raw));
        const ends = logs[0].records.filter(({ type }) => type === 'set_end').length;
        note('sets begun and ended, by mode', { begun: sets.reduce((all, { mode }) => ({ ...all, [mode]: (all[mode] ?? 0) + 1 }), {}), ended: ends, ofChosenSkills: sets.filter(set => set.skills?.length).length });
        note('sets of chosen skills', chosen);
        note('Next up switched on', switches);
        note('days', days);
        note('answers per minute of answering', Object.fromEntries(Object.entries(spent).map(([name, seconds]) => [name, Math.round(60 * PER_DEVICE / seconds)])));
      } finally {
        if (watching) note('network during the fortnight', watching());
        sh(`cmd alarm set-time ${Date.now()}`);
        sh(`settings put global auto_time ${autoTime}`);
        if (ctx.desktop) ctx.desktop.shift = null;
      }
      const seen = ctx.current()['network during the fortnight'];
      assert.deepEqual(seen.phone.socketLinesOfTheAppUid, [], 'the app holds no socket on the phone');
      assert.deepEqual(seen.desktop.interfaces, ['lo'], 'the desktop container has only loopback');
    },

    /** Progress and saved mock exam attempts made with the previous release are unchanged after the update. */
    async update() {
      for (const name of ['previous-apk', 'previous-appdir', 'previous-kit', 'release-apk', 'release-appdir']) assert.ok(options[name], `--${name} is needed`);
      await updatePhone();
      await updateDesktop();
    },

    /** Neither app opens a network connection. */
    async 'no-network'() {
      for (const name of ['release-apk', 'release-appdir']) assert.ok(options[name], `--${name} is needed`);
      const tools = join(sdk, 'build-tools');
      const aapt2 = join(tools, readdirSync(tools).sort().at(-1), 'aapt2');
      const permissions = execFileSync(aapt2, ['dump', 'permissions', resolve(options['release-apk'])], { encoding: 'utf8' }).trim().split('\n');
      note('permissions of the release APK (aapt2)', permissions);
      assert.ok(permissions.length && !permissions.some(line => line.includes("'android.permission.INTERNET'")), 'the release APK has no INTERNET permission');
      await startUnderStrace();
      await setUnderStrace();
    },
  };

  // ---- The update ----------------------------------------------------------------------------------------------------

  const versionOf = () => {
    const text = sh(`dumpsys package ${PACKAGE}`);
    return `${/versionName=(\S+)/.exec(text)?.[1]} (${/versionCode=(\d+)/.exec(text)?.[1]})`;
  };
  const words = async () => (await ctx.device.screen()).filter(node => node.app === PACKAGE && node.words).map(node => node.words);
  const onScreen = async pattern => (await ctx.device.screen()).find(node => node.app === PACKAGE && pattern.test(node.words));
  /** The release build cannot be debugged: its own controls by their names in the accessibility tree, by touch. */
  async function tapping(pattern, { within = 30_000 } = {}) {
    const node = await ctx.device.find(pattern, { within });
    ctx.device.touch(node);
    await sleep(700);
    return node;
  }
  /** "I don't know" and on, until `count` answers were given or, without one, the set says Finish and is left behind. */
  async function answerByTaps(count = Infinity) {
    let given = 0;
    for (let turns = 0; turns < 400; turns += 1) {
      const nodes = (await ctx.device.screen()).filter(node => node.app === PACKAGE);
      const named = pattern => nodes.find(node => pattern.test(node.words));
      const unknown = named(NAMES.dontKnow), on = named(NAMES.goOn);
      if (unknown) {
        ctx.device.touch(unknown);
        given += 1;
      } else if (on) {
        ctx.device.touch(on);
        // The next question is on screen and waits: that is where a count ends.
        if (given >= count) { await sleep(900); return given; }
        if (/^Finish$/.test(on.words)) {
          await tapping(NAMES.done);
          return given;
        }
      }
      await sleep(700);
    }
    throw new Error(`the set did not end after ${given} answers: ${(await words()).join(' | ')}`);
  }
  /** The private log as it lies on the phone, read as root. */
  const phoneState = () => ({ log: phone.log(), draft: phone.draft() });
  /** Every line of `before` is in `after`, byte for byte, and what came new is listed. */
  function kept(label, before, after) {
    assert.equal(after.log.dev, before.log.dev, `${label}: the same device id`);
    const held = new Set(after.log.lines.map(({ raw }) => raw));
    assert.deepEqual(before.log.lines.filter(({ raw }) => !held.has(raw)), [], `${label}: every line is still there, byte for byte`);
    assert.equal(after.log.lines.length, after.log.records.length, `${label}: no record twice`);
    const old = new Set(before.log.lines.map(({ raw }) => raw));
    return after.log.lines.filter(({ raw }) => !old.has(raw)).map(({ type }) => type);
  }

  async function updatePhone() {
    phone.install(options['previous-apk']);
    const uid = appUid(), watching = watch(null, uid, 4000);
    try {
      note('phone: previous release', `${versionOf()} ${sha256(options['previous-apk']).slice(0, 16)}`);
      ctx.device.launch();
      // A first start offers a set of the usual length under its choices.
      await tapping(NAMES.startTimed, { within: 60_000 });
      await tapping(NAMES.leave);
      // Short sets, so that a whole one is soon done.
      await tapping(/^2 min$/);
      await tapping(/^Start 2 minutes/);
      const first = await answerByTaps();
      note('phone: answers of the whole set', first);
      await tapping(/^Start 2 minutes/);
      const second = await answerByTaps(Math.max(2, Math.ceil(first / 2)));
      note('phone: answers of the half set, left open', second);
      const before = { ...phoneState(), words: await words() };
      assert.equal(before.log.answers.length, first + second);
      note('phone: log before the update', ctx.counts(before.log));
      await ctx.device.shot('update-phone-before');
      ctx.device.key('HOME');
      await sleep(1500);
      adb(['install', '-r', resolve(options['release-apk'])]);
      note('phone: new release over it (adb install -r)', `${versionOf()} ${sha256(options['release-apk']).slice(0, 16)}`);
      ctx.device.launch();
      await until(async () => (await words()).length > 3, 'the updated app to draw', 60_000, 500);
      await sleep(2000);
      await ctx.device.shot('update-phone-after');
      const opened = await words();
      const after = phoneState();
      note('phone: lines new right after the first start', kept('phone', before, after));
      // Where the new build opens with a question by itself, the same question is looked for; then the way by Start.
      // An update may reword a question, so it is known again by its set, its item and its number. What reads differently is listed.
      const reworded = list => before.words.filter(line => line.length > 30 && !list.includes(line));
      const numbered = list => list.find(line => /^Question \d/.test(line));
      // With Next up on, Start itself holds a question, under its skill's name and without a number. With it off, Start
      // holds none. The accessibility tree names the switch and marks it checked on two nodes, so the question decides.
      const nodes = (await ctx.device.screen()).filter(node => node.app === PACKAGE);
      const label = nodes.find(node => NAMES.nextUp.test(node.words));
      const on = label && nodes.some(node => NAMES.dontKnow.test(node.words));
      note('phone: opens', on ? 'with Next up on, at a question' : label ? 'on Start, with a Next up switch that is off' : 'on Start');
      if (on) {
        note('phone: lines of the waiting question not on the first screen', reworded(opened));
        ctx.device.touch(nodes.find(node => node.checked) ?? label);
        await sleep(1500);
      }
      if (!await onScreen(NAMES.dontKnow)) await tapping(NAMES.resume);
      await ctx.device.find(NAMES.dontKnow);
      const back = await words();
      assert.equal(numbered(back), numbered(before.words), 'the set stands at the same question');
      note('phone: the question that was waiting', { number: numbered(back), linesThatReadDifferentlyNow: reworded(back) });
      await ctx.device.shot('update-phone-continued');
      await answerByTaps(2);
      const last = phoneState();
      note('phone: lines new after two more answers', kept('phone', before, last));
      const added = last.log.answers.filter(({ id }) => !before.log.answers.some(one => one.id === id)).map(({ raw }) => JSON.parse(raw));
      assert.equal(added.length, 2);
      assert.deepEqual(added.map(({ set }) => set), [before.draft.set, before.draft.set], 'the open set goes on');
      assert.equal(added[0].item, before.draft.item, 'and with the question that was waiting');
      note('phone: open set went on', { set: `${before.draft.set.slice(0, 8)}…`, numbers: added.map(({ n }) => n) });
    } finally {
      note('phone: network during the update', watching());
    }
    assert.deepEqual(ctx.current()['phone: network during the update'].phone.socketLinesOfTheAppUid, [], 'the app holds no socket on the phone');
  }

  /** What an index holds. A development build takes the fixture's bank, so the two kinds of build differ here. */
  const bankOf = index => ({ content_version: index.content_version, skills: index.skills.length, packs: index.packs.length,
    questions: Object.values(index.pools).flat().reduce((sum, entry) => sum + (entry.n ?? 1), 0) });

  /** The saved attempts, as the app keeps them. */
  const stored = desktop => desktop.page(() => Object.fromEntries(Object.keys(localStorage).filter(key => key.includes(':attempt')).sort().map(key => [key, localStorage.getItem(key)])));
  /** Sits an exam from Home by its own controls: all of it, or `stopAfter` answered questions and one more page. */
  function sit(desktop, exam, stopAfter) {
    return desktop.page(async (exam, stopAfter) => {
      const has = selector => [...document.querySelectorAll(selector)].find(shown);
      (await until(() => has(`[data-exam="${exam}"] button`), 'the exam on Home')).click();
      await until(() => has('.Setup'), 'Setup');
      // A form of the first kind asks for a name; one with a plan of stages does not.
      const name = has('input[name="studentName"]');
      if (name) typeIn(name, 'Synthetic learner');
      await wait(100);
      document.querySelector('.Setup input[type="radio"][value="untimed"]')?.click();
      await wait(100);
      await press(/^Begin/);
      let answered = 0;
      for (const end = Date.now() + 150000; Date.now() < end; await wait(60)) {
        if (has('.Completion')) return { answered };
        const dialog = has('[role="dialog"]');
        if (dialog) {
          const box = dialog.querySelector('input[type="checkbox"]');
          if (box && !box.checked) box.click();
          await wait(100);
          find(/^End Section$/)?.click();
          continue;
        }
        const pane = has('.QuestionPane[data-question]');
        if (pane && pane.querySelector('[data-option]') && !pane.querySelector('[data-option][aria-checked="true"]')) {
          const options = [...pane.querySelectorAll('[data-option]')];
          options[answered % options.length].click();
          answered += 1;
          await wait(60);
          find(/^Next$/)?.click();
          if (answered === stopAfter) { await wait(500); return { answered, at: has('.QuestionPane[data-question]')?.dataset.question }; }
          continue;
        }
        (find(/^Skip Break$/) || find(/^Start$/) || find(/^Next$/))?.click();
      }
      throw new Error('the page: the exam did not end, at ' + [...document.querySelectorAll('button')].filter(shown).map(label).join(' ; '));
    }, exam, stopAfter);
  }
  const home = async desktop => { await desktop.client.refresh(); await desktop.ready(); };
  /** What an attempt shows when it is opened from Home: the score of a finished one, the place and choice of another. */
  async function opened(desktop, id) {
    await home(desktop);
    return desktop.page(async id => {
      const has = selector => [...document.querySelectorAll(selector)].find(shown);
      (await until(() => has(`[data-attempt="${CSS.escape(id)}"] button, [data-plan-attempt="${CSS.escape(id)}"] button`), 'the attempt on Home')).click();
      await until(() => has('.Results') || has('.QuestionPane[data-question]'), 'the attempt to open');
      await wait(500);
      if (has('.Results')) return { score: document.querySelector('[data-figure="mcq-correct"]')?.textContent.trim() };
      const at = has('.QuestionPane[data-question]').dataset.question;
      find(/^Back$/)?.click();
      await wait(400);
      const before = has('.QuestionPane[data-question]');
      const shownBefore = { question: before.dataset.question, chosen: before.querySelector('[data-option][aria-checked="true"]')?.dataset.option };
      find(/^Next$/)?.click();
      await wait(400);
      return { at, shownBefore };
    }, id);
  }
  const trainerFiles = desktop => ({ log: desktop.log(), draft: desktop.draft() });

  async function updateDesktop() {
    const desktop = new ctx.Desktop(ctx.nodeA, null, { appdir: options['previous-appdir'], kit: options['previous-kit'], release: true, isolated: true });
    ctx.desktop = desktop;
    let watching = null;
    try {
      await desktop.start();
      watching = watch(() => desktop, null, 2000);
      // Forms of one kind first: their setup and their rows on Home are the same.
      const cards = await desktop.page(async () => { await until(() => document.querySelector('[data-exam]'), 'the exams'); return [...document.querySelectorAll('[data-exam][data-kind]')].map(node => ({ id: node.dataset.exam, kind: node.dataset.kind })); });
      note('desktop: exams on Home', cards);
      const exams = [...cards].sort((a, b) => (a.kind === 'plan') - (b.kind === 'plan')).map(({ id }) => id);
      // The first is sat to its end, the second left in the middle.
      note('desktop: finished attempt', { exam: exams[0], ...await sit(desktop, exams[0]) });
      await home(desktop);
      note('desktop: attempt in progress', { exam: exams[1] ?? exams[0], ...await sit(desktop, exams[1] ?? exams[0], 7) });
      await home(desktop);
      await desktop.go('Start');
      await desktop.page(async () => {
        for (let k = 0; k < 9; k += 1) await respond(k % 3 === 0 ? 'right' : k % 3 === 1 ? 'wrong' : 'unknown');
        await atQuestion();
      });
      const before = { attempts: await stored(desktop), ...trainerFiles(desktop) };
      const attempts = Object.keys(before.attempts).map(key => ({ id: key.split(':attempt:')[1] }));
      assert.equal(attempts.length, 2, 'two saved attempts');
      note('desktop: log before the update', ctx.counts(before.log));
      // Home is the page it is left on, so that the next start begins there and opens each attempt itself.
      await home(desktop);
      for (const attempt of attempts) attempt.shows = await opened(desktop, attempt.id);
      note('desktop: what the two attempts show', attempts.map(({ shows }) => shows));
      await home(desktop);
      const beforeStop = await stored(desktop);
      await sleep(3000);
      await desktop.stop();
      assert.deepEqual(trainerFiles(desktop).log.lines.map(({ raw }) => raw), before.log.lines.map(({ raw }) => raw));

      Object.assign(desktop, { appdir: resolve(options['release-appdir']), kit: resolve(options.kit) });
      await desktop.start();
      const inTrainer = await desktop.client.execute('return !!document.querySelector(".TrainerPage")');
      note('desktop: the new release opens', inTrainer ? 'in the Trainer' : 'on Home');
      if (inTrainer) await desktop.page(async () => { await press(NAMES.home); });
      await home(desktop);
      assert.deepEqual(await stored(desktop), beforeStop, 'the saved attempts are unchanged, byte for byte');
      note('desktop: lines new right after the first start', kept('desktop', before, trainerFiles(desktop)));
      for (const attempt of attempts) assert.deepEqual(await opened(desktop, attempt.id), attempt.shows, 'an attempt opens as before');
      note('desktop: both attempts open unchanged', true);
      note('desktop: the bank of the new release', bankOf(await desktop.index()));
      await desktop.shot('update-desktop-attempt');
      await home(desktop);
      await desktop.go('Start');
      await desktop.page(async () => { await wait(500); if (!asking()) await press(NAMES.resume); await until(asking, 'the open set'); await respond('wrong'); await respond('unknown'); });
      const last = trainerFiles(desktop);
      note('desktop: lines new after two more answers', kept('desktop', before, last));
      const added = last.log.answers.filter(({ id }) => !before.log.answers.some(one => one.id === id)).map(({ raw }) => JSON.parse(raw));
      assert.deepEqual(added.map(({ set }) => set), [before.draft.set, before.draft.set], 'the open set goes on');
      await desktop.shot('update-desktop-trainer');
    } finally {
      if (watching) note('desktop: network during the update', watching());
      await desktop.stop();
    }
    assert.deepEqual(ctx.current()['desktop: network during the update'].desktop.interfaces, ['lo']);
  }

  // ---- No network on the desktop -------------------------------------------------------------------------------------

  /** What a trace of socket calls holds of the internet: the calls themselves, without ports and pids. */
  function internetCalls(trace) {
    const lines = trace.split('\n').filter(Boolean);
    const internet = lines.filter(line => /AF_INET6?\b/.test(line));
    const remote = internet.filter(line => /\b(connect|sendto|sendmsg)\(/.test(line) && !/"127\.\d+\.\d+\.\d+"|"::1"|::ffff:127\./.test(line));
    const shape = line => line.replace(/^\d+\s+/, '').replace(/htons\(\d+\)/, 'htons(…)').replace(/^(\w+)\(\d+,/, '$1(…,').replace(/= .*/, '').trim();
    return { traced: lines.length, internet: [...new Set(internet.map(shape))], remote: [...new Set(remote.map(shape))] };
  }
  const release = () => new ctx.Desktop(ctx.nodeA, null, { appdir: options['release-appdir'], release: true, isolated: true });

  /** The app from its first instruction, with no automation, under strace. */
  async function startUnderStrace() {
    const desktop = release();
    const trace = join(desktop.profile.root, 'logs/start.strace');
    const env = Object.entries({ ...desktop.env, TZ: zone })
      .filter(([name]) => /^(HOME|XDG_|GDK_|NO_AT|LIBGL|TZ$)/.test(name)).flatMap(([name, value]) => ['-e', `${name}=${value}`]);
    const script = `Xvfb :99 -screen 0 1440x900x24 -nolisten tcp -nolisten local >/dev/null 2>&1 &
      for i in $(seq 200); do [ -S /tmp/.X11-unix/X99 ] && break; sleep 0.1; done
      export DISPLAY=:99
      timeout -s INT 20 strace -f -qq -e trace=socket,connect,sendto,sendmsg -o ${desktop.profile.root}/logs/start.strace dbus-run-session -- /app/AppRun >/dev/null 2>&1
      cat /proc/net/dev`;
    const { stdout } = await ctx.run('podman', ['run', '--rm', '--pull=never', '--network=none', '--userns=keep-id', '--hostname', 'computer', '--cap-add=SYS_PTRACE',
      '--security-opt', 'label=disable', '-v', `${desktop.profile.root}:${desktop.profile.root}`, '-v', `${desktop.appdir}:/app:ro`, ...env, image, 'bash', '-c', script], { timeout: 90_000 });
    assert.ok(existsSync(join(desktop.dataFolder)), 'the app started and made its data folder');
    const seen = internetCalls(readFileSync(trace, 'utf8'));
    note('desktop: interfaces in the container', stdout.split('\n').slice(2).filter(line => line.includes(':')).map(line => line.split(':')[0].trim()));
    note('desktop: 20 s from the start, without automation, under strace', seen);
    assert.ok(seen.traced > 20, 'strace saw the app');
    assert.deepEqual(seen.remote, [], 'no connect or send to anything but this container');
  }

  /** A set of answers in the release build, with strace attached to the app's processes. */
  async function setUnderStrace() {
    const desktop = release();
    ctx.desktop = desktop;
    try {
      await desktop.start();
      await desktop.go('Start');
      await desktop.page(async () => { await atQuestion(); await answerKey(itemOnScreen()); });
      const trace = `${desktop.seen}/logs/set.strace`;
      // The processes that carry this run's token, by the numbers they have inside the container.
      const pids = desktop.pids().map(pid => /^NSpid:\s+(.*)$/m.exec(readFileSync(`/proc/${pid}/status`, 'utf8'))[1].trim().split(/\s+/).at(-1));
      assert.ok(pids.length, 'the app is running');
      const tracing = ctx.spawn('podman', ['exec', desktop.container, 'strace', '-f', '-qq', '-e', 'trace=socket,connect,sendto,sendmsg', '-o', trace, ...pids.flatMap(pid => ['-p', pid])], { stdio: 'inherit' });
      await sleep(3000);
      await desktop.page(async () => { for (let k = 0; k < 12; k += 1) await respond(k % 2 ? 'right' : 'wrong'); });
      const sockets = { samples: 0, sockets: new Set(), interfaces: new Set() };
      desktopSockets(desktop, sockets);
      await ctx.run('podman', ['exec', desktop.container, 'bash', '-c', 'for p in /proc/[0-9]*; do [ "$(cat $p/comm 2>/dev/null)" = strace ] && kill -INT ${p#/proc/}; done; true']);
      await until(() => tracing.exitCode !== null || tracing.signalCode, 'strace to end', 30_000);
      const seen = internetCalls(readFileSync(join(desktop.profile.root, 'logs/set.strace'), 'utf8'));
      note('desktop: processes traced', pids.length);
      note('desktop: a set of 12 answers under strace', seen);
      note('desktop: internet sockets the app\'s processes hold meanwhile', [...sockets.sockets]);
      assert.ok(seen.traced > 0, 'strace saw the app');
      assert.deepEqual(seen.remote, []);
    } finally {
      await desktop.stop();
    }
  }

  return steps;
}
