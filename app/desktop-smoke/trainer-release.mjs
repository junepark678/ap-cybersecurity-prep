// The steps of the release acceptance (#559) that run on the two apps: two weeks of use on two devices, an update over
// the previous release, and no network connection. trainer-sync.mjs holds the devices; its controls are in
// trainer-controls.mjs. Learners here are synthetic.

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { cpSync, existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

import { PACKAGE } from '../e2e-android/device.mjs';
import { netRows, socketInodes } from './procfs.mjs';
import { NAMES } from './trainer-controls.mjs';

const DAY = 86_400_000, DAYS = 14, PER_DEVICE = 700, SEED = 559;
const sha256 = file => createHash('sha256').update(readFileSync(file)).digest('hex');
const localDay = (t, zone) => new Intl.DateTimeFormat('en-CA', { timeZone: zone }).format(t);
const anonymous = name => name.replace(/[0-9a-f]{16,}/g, '<id>');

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
  const { options, out, scratch, sdk, phone, adb, sh, note, until, sleep, zone } = ctx;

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
      const rows = [...document.querySelectorAll('.SkillRow')];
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
      return [...document.querySelectorAll('.TrainerList li')].filter(shown).map(row => row.innerText.replace(/\s+/g, ' ').trim());
    });
  }
  async function activityPage(side) {
    await side.go('Skills');
    return side.page(async () => {
      await press(NAMES.activity);
      await wait(1000);
      const text = document.querySelector('.TrainerPage__body')?.innerText.replace(/[ \t]+/g, ' ').trim();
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
    assert.equal(activity[1], activity[0], 'the Activity pages show the same');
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
        const answers = logs[0].answers;
        assert.equal(answers.length, 2 * PER_DEVICE, 'every answer of the fortnight, and no other');
        const perDay = {}, result = { right: 0, wrong: 0, unknown: 0 };
        for (const { t, ok, given } of answers) {
          perDay[localDay(t, zone)] = (perDay[localDay(t, zone)] ?? 0) + 1;
          result[ok ? 'right' : given === null ? 'unknown' : 'wrong'] += 1;
        }
        assert.equal(Object.keys(perDay).length, DAYS, 'the answers are dated on 14 days');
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
  };
  return steps;
}
