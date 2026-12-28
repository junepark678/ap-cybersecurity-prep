// Opt-in offline pilot. Run against the development AppImage and a fresh container profile.
// Routes come from e2e/support/sat-pilot-ledger.ts and remain outside the web bundle.
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { startDriver } from './driver.mjs';

const id = 'sat/1/sat-1';
const integrated = process.env.PROFILE === 'sat';
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const readJson = (path) => JSON.parse(readFileSync(path, 'utf8'));
const candidate = integrated ? readJson('/test-plan/candidate.json').plans?.find((plan) => plan.id === id) : null;
if (integrated) assert(candidate && /^[a-f0-9]{64}$/.test(candidate.exam_hash), `Candidate manifest has no valid ${id} plan`);
const expectedHash = candidate?.exam_hash ?? '7c67d7d0d17bb3b2d99a1c4f9c2ca78c50e065c84133cac32be1fff35b9900e6';
const routes = readJson('/test-plan/routes.json');
const route = routes.find((value) => value.name === process.env.ROUTE);
assert(['0', '1'].includes(process.env.TIMED), 'Set TIMED explicitly to 0 or 1');
assert(route, `Unknown ROUTE=${process.env.ROUTE || 'lower-lower'}`);
assert.equal(route.modules.length, 4);
const out = '/evidence';
mkdirSync(out, { recursive: true });
assert(!existsSync(out + '/native.json'), 'Use a fresh evidence directory');
const log = (label, value = {}) => console.log(new Date().toISOString(), label, JSON.stringify(value));
const runner = await startDriver({
    driverBin: '/kit/webdriver',
    webKitDriver: true,
    logDir: out,
    env: { ...process.env, TAURI_WEBVIEW_AUTOMATION: 'true' },
});
const client = runner.client;
const js = (fn, ...args) => client.execute('return (' + fn.toString() + ')(...arguments)', args);
const wait = async (fn, label, ms = 12000) => {
    const deadline = Date.now() + ms;
    do {
        const value = await fn();
        if (value) return value;
        await sleep(50);
    } while (Date.now() < deadline);
    throw new Error(`Timed out: ${label}`);
};
const absent = (error) => {
    if (
        error.code === 'no such element' ||
        error.code === 'stale element reference' ||
        error.message.includes('Could not parse element info')
    )
        return null;
    throw error;
};
const css = (selector) =>
    wait(async () => {
        const yes = await js((s) => !!document.querySelector(s), selector).catch((error) =>
            error.message.includes('Could not parse script result') ? false : Promise.reject(error)
        );
        return yes && client.css(selector).catch(absent);
    }, selector);
const click = async (selector) => client.clickElement(await css(selector));
const clickBtn = async (label) => {
    const selector = await wait(
        () =>
            js((text) => {
                const b = [...document.querySelectorAll('button')].find(
                    (x) =>
                        (x.textContent.trim() === text || x.getAttribute('aria-label') === text) &&
                        x.getClientRects().length &&
                        !x.disabled
                );
                if (!b) return null;
                b.dataset.smokeTarget = 'yes';
                return 'button[data-smoke-target=yes]';
            }, label),
        `button ${label}`
    );
    try {
        await click(selector);
    } finally {
        await js((s) => document.querySelector(s)?.removeAttribute('data-smoke-target'), selector);
    }
};
const snapshot = () =>
    js((examId) => {
        const key = Object.keys(localStorage).find(
            (k) => k.startsWith('apcy:v2:attempt:') && JSON.parse(localStorage.getItem(k)).snapshot.examId === examId
        );
        return key ? JSON.parse(localStorage.getItem(key)) : null;
    }, id);
const answer = async (item) => {
    if (item.entry === null) return;
    if (item.numeric) {
        const input = await css(
            '.QuestionPane input[type=text], .QuestionPane input:not([type=radio]):not([type=checkbox])'
        );
        await client.sendKeys(input, item.entry);
    } else {
        assert(['A', 'B', 'C', 'D'].includes(item.entry), `Expected choice letter for ${item.id}`);
        const choice = `.QuestionPane [role=radio][data-option="${item.entry}"]`;
        await js((s) => document.querySelector(s).scrollIntoView({ block: 'center' }), choice);
        await click(choice);
    }
};
const finishModule = async () => {
    await click('.Pill--question');
    await clickBtn('Go to Review Page');
    await clickBtn('Next');
    await click('[role=dialog] label:has(input[type=checkbox])');
    await clickBtn('End Section');
};

async function checkMathTools() {
    await clickBtn('Calculator');
    await css('.CalcPanel .Wk');
    await click('.CalcPanel [data-part="add"]');
    await click('[role="menuitem"][data-choice="table"]');
    const pairs = [
        [1, 14],
        [2, 18],
        [3, 20],
        [4, 26],
        [5, 28],
        [6, 31],
        [7, 32],
        [8, 35],
    ];
    for (const [index, [x, y]] of pairs.entries()) {
        if (index) await clickBtn('Add data row');
        for (const [name, value] of [
            ['x', x],
            ['y', y],
        ]) {
            const field = `.CalcPanel .WkTable[aria-label="Table 1"] input[aria-label="${name} ${index + 1}"]`;
            await client.sendKeys(await css(field), String(value));
        }
        if (index < pairs.length - 1) await click(`.CalcPanel .WkTable[aria-label="Table 1"] input[aria-label="x ${index + 2}"]`);
    }
    await click('.CalcPanel .WkTable__fit [data-part="fit"]');
    await click('[role="menuitemradio"][data-choice="linear"]');
    await css('.CalcPanel canvas.GraphSurface__canvas');
    const result = await js(() => ({
        label: document.querySelector('.CalcPanel canvas.GraphSurface__canvas')?.getAttribute('aria-label'),
        table: document.querySelector('.CalcPanel .WkTable__equation')?.textContent.trim(),
    }));
    assert.match(result.label, /Graph of/);
    assert.match(result.table, /3x\s*\+\s*12/);
    log('verified regression', result);
    await clickBtn('Close calculator');
}

try {
    await client.newSession({ 'webkitgtk:browserOptions': { binary: process.argv[2], args: [] } });
    await client.setTimeouts({ script: 10000, pageLoad: 30000, implicit: 0 });
    await css('.Home');
    const identity = await js(() => ({
        href: location.href,
        title: document.title,
        catalogue: window.APCY_DATA?.planCatalogue?.map((x) => [x.id, x.title]),
    }));
    assert.equal(identity.href, 'tauri://localhost/');
    assert(
        identity.catalogue.some(([form, name]) => form === id && name === 'Reading, Writing and Math Practice, form 1'),
        JSON.stringify(identity.catalogue)
    );
    if (integrated) {
        assert.equal(identity.catalogue.length, 10, 'production must expose all ten versioned plans');
        const listed = await js((formId) => window.APCY_DATA?.planCatalogue?.find((plan) => plan.id === formId), id);
        assert(listed, `Native catalogue missing ${id}`);
        assert.equal(listed.hash, expectedHash, 'candidate and native catalogue hashes differ');
    }
    if (integrated) {
        const programSelector = await wait(() => js(() => {
            const fieldset = [...document.querySelectorAll('fieldset')].find((set) =>
                /program/i.test(set.querySelector('legend')?.textContent ?? '') &&
                [...set.querySelectorAll('label')].some((label) => /Reading, Writing and Math/i.test(label.textContent)));
            const label = [...(fieldset?.querySelectorAll('label') ?? [])].find((item) => /Reading, Writing and Math/i.test(item.textContent));
            const radio = label?.querySelector('input[type=radio]');
            if (!radio) return null;
            radio.dataset.smokeTarget = 'yes';
            return 'input[data-smoke-target=yes]';
        }), 'Reading, Writing and Math program');
        await click(programSelector);
        await js((s) => document.querySelector(s)?.removeAttribute('data-smoke-target'), programSelector);
        const formSelector = await wait(() => js((formId) => {
            const card = [...document.querySelectorAll('.ExamCard--plan')].find((item) =>
                item.dataset.exam === formId && item.querySelector('.ExamCard__title')?.textContent.trim() === 'Practice Exam 1');
            const button = card?.querySelector('.ExamCard__head button');
            if (!button) return null;
            button.dataset.smokeTarget = 'yes';
            return 'button[data-smoke-target=yes]';
        }, id), 'Practice Exam 1 SAT-1 card');
        await click(formSelector);
        await js((s) => document.querySelector(s)?.removeAttribute('data-smoke-target'), formSelector);
    } else {
        await click('label:has(input[type=radio][value="sat"])');
        await click(`.ExamCard[data-exam="${id}"] .ExamCard__head button`);
    }
    await css('.Setup--plan');

    assert.equal(await js(() => document.querySelector('input[name=plan-timing]:checked')?.value), 'standard');
    await clickBtn('Begin');

    const presented = [],
        reviewIds = [],
        checkpoint = {};
    for (const [mi, module] of route.modules.entries()) {
        if (mi === 2) await clickBtn('Skip Break');
        log('start', module.id);
        await clickBtn('Start');
        for (const [qi, item] of module.items.entries()) {
            await css(`.QuestionPane[data-item="${item.id}"]`);
            presented.push(item.id);
            if (item.id === 'sat-1-m1-q12') {
                await clickBtn('Reference');
                await css('[data-entry="triangle-angles"]');
                assert.match(
                    await js(() => document.querySelector('[data-entry="triangle-angles"]').textContent),
                    /180°/
                );
                await clickBtn('Close reference sheet');
            }
            if (item.id === 'sat-1-m1-q20') await checkMathTools();
            await answer(item);
            if (mi === 0 && qi === 1) {
                const saved = await wait(async () => {
                    const s = await snapshot();
                    return s?.snapshot.state.items[item.id]?.response === item.entry ? s : null;
                }, 'saved answer');
                assert.equal(saved.snapshot.options.clockOnExit, 'runs');
                checkpoint.deadline = saved.snapshot.state.deadline;
                assert(Number.isSafeInteger(checkpoint.deadline) && checkpoint.deadline > Date.now());
                checkpoint.phase = saved.snapshot.state.phase;
                checkpoint.items = saved.snapshot.state.items;
                assert.equal(
                    saved.snapshot.examHash,
                    expectedHash
                );
                assert.equal(saved.snapshot.examId, id);
                if (integrated && process.env.APCY_SUSPEND === '1') {
                    checkpoint.pauseRequested = Date.now();
                    writeFileSync(out + '/pause-ready', String(checkpoint.pauseRequested), { flag: 'wx' });
                    await wait(() => existsSync(out + '/resumed'), 'container unpause');
                    checkpoint.unpaused = Date.now();
                    assert(checkpoint.unpaused - checkpoint.pauseRequested >= 3000);
                    const afterPause = (await snapshot()).snapshot;
                    assert.equal(afterPause.state.deadline, checkpoint.deadline);
                    assert.deepEqual(afterPause.state.items, checkpoint.items);
                }
                await client.refresh();
                await css('.Home');
                await sleep(3000);
                if (integrated) {
                    const programSelector = await wait(() => js(() => {
                        const fieldset = [...document.querySelectorAll('fieldset')].find((set) =>
                            /program/i.test(set.querySelector('legend')?.textContent ?? '') &&
                            [...set.querySelectorAll('label')].some((label) => /Reading, Writing and Math/i.test(label.textContent)));
                        const label = [...(fieldset?.querySelectorAll('label') ?? [])].find((item) => /Reading, Writing and Math/i.test(item.textContent));
                        const radio = label?.querySelector('input[type=radio]');
                        if (!radio) return null;
                        radio.dataset.smokeTarget = 'yes';
                        return 'input[data-smoke-target=yes]';
                    }), 'Reading, Writing and Math program after refresh');
                    await click(programSelector);
                    await js((s) => document.querySelector(s)?.removeAttribute('data-smoke-target'), programSelector);
                    await click(`.ExamCard[data-exam="${id}"] [data-plan-attempt] button`);
                } else {
                    await click('label:has(input[type=radio][value="sat"])');
                    await click('.ExamCard--plan [data-plan-attempt] button');
                }
                await css(
                    `.QuestionPane[data-item="${item.id}"] [role=radio][aria-checked=true][data-option="${item.entry}"]`
                );
                const resumed = (await snapshot()).snapshot;
                assert.equal(resumed.id, saved.snapshot.id);
                assert.equal(resumed.examId, id);
                assert.equal(resumed.examHash, expectedHash);
                assert.deepEqual(resumed.state.items, checkpoint.items);
                assert.equal(resumed.state.deadline, checkpoint.deadline);
                checkpoint.resumedAt = Date.now();
                assert(checkpoint.resumedAt - saved.snapshot.state.now >= 3000);
                log('resume checked', { deadline: checkpoint.deadline, resumedAt: checkpoint.resumedAt });
            }
            if (qi < module.items.length - 1) await clickBtn('Next');
        }
        if (mi === 0 && process.env.TIMED === '1') {
            log('allowing first section to expire', module.minutes);
            const remaining = checkpoint.deadline - Date.now();
            assert(remaining > 2000);
            await sleep(remaining - 2000);
            const live = (await snapshot()).snapshot.state;
            assert.equal(live.deadline, checkpoint.deadline);
            assert.equal(live.times.r1, undefined);
            await sleep(Math.max(0, checkpoint.deadline - Date.now()));
            const timed = await wait(async () => (await snapshot()).snapshot.state.times.r1, 'clock expiry', 2000);
            checkpoint.expiryObservedAt = Date.now();
            assert(checkpoint.expiryObservedAt - checkpoint.deadline < 2000);
            assert.deepEqual(timed, { used: module.minutes * 60_000, endedBy: 'timeUp' });
            log('timed transition', timed);
        } else await finishModule();
    }
    await css('.PlanResults');
    const saved = await wait(async () => {
        const s = await snapshot();
        return s?.snapshot.state.phase.kind === 'finished' ? s : null;
    }, 'finished sitting');
    const state = saved.snapshot.state;
    assert.equal(saved.snapshot.examId, id);
    assert.equal(saved.snapshot.examHash, expectedHash);
    assert.equal(state.routes.r1.branch, route.name.split('-')[0]);
    assert.equal(state.routes.m1.branch, route.name.split('-')[1]);
    assert.deepEqual(
        state.visited,
        route.modules.map((m) => m.id)
    );
    assert.deepEqual(
        state.locked,
        route.modules.map((m) => m.id)
    );
    assert.deepEqual(
        route.modules.map((m) => m.items.length),
        [27, 27, 22, 22]
    );
    assert.equal(
        route.modules.reduce((n, m) => n + m.correct, 0),
        route.correct
    );
    for (const module of route.modules) {
        const counts = { Correct: 0, Incorrect: 0, Unanswered: 0, Unscored: 0 };
        for (const item of module.items)
            counts[item.outcome === 'Unanswered' ? 'Unanswered' : item.pretest ? 'Unscored' : item.outcome]++;
        assert.deepEqual(counts, {
            Correct: module.correct,
            Incorrect: module.wrong,
            Unanswered: module.blank,
            Unscored: module.items.filter((x) => x.pretest).length,
        });
        for (const item of module.items) assert.equal(state.items[item.id].response, item.entry, item.id);
    }
    const figures = await js(() =>
        [...document.querySelectorAll('[data-figure]')].map((e) => [e.dataset.figure, e.textContent.trim()])
    );
    assert.equal(figures.filter(([name]) => /^section-[1-4]-correct$/.test(name)).length, 4);
    for (const [n, module] of route.modules.entries()) {
        const [, displayed] = figures.find(([name]) => name === `section-${n + 1}-correct`) ?? [];
        const scored = module.items.filter(
            (item) =>
                !item.pretest &&
                (item.outcome === 'Correct' || item.outcome === 'Incorrect' || item.outcome === 'Unanswered')
        ).length;
        assert.equal(displayed, `${module.correct}/${scored} correct`, `visible section ${n + 1} total`);
        assert(
            figures.some(
                ([name, text]) =>
                    name === `section-${n + 1}-incorrect` && text === `${module.wrong} incorrect selections`
            ),
            `section ${n + 1} incorrect diagnostic`
        );
        assert(
            figures.some(([name, text]) => name === `section-${n + 1}-blank` && text === `${module.blank} unanswered`),
            `section ${n + 1} blank diagnostic`
        );
        const unscored = module.items.filter((item) => item.pretest).length;
        if (unscored)
            assert(
                figures.some(
                    ([name, text]) =>
                        name === `section-${n + 1}-unscored` && text === `${unscored} unscored pretest questions`
                )
            );
    }
    const totalScored = route.modules.reduce(
        (sum, module) => sum + module.items.filter((item) => !item.pretest).length,
        0
    );
    assert(figures.some(([name, text]) => name === 'sections-total' && text === `${route.correct}/${totalScored}`));
    const domainFigures = Object.fromEntries(figures.filter(([name]) => name.startsWith('domain-')));
    for (const [domain, tally] of Object.entries(route.domains)) {
        const visible = domainFigures[`domain-${domain}`];
        assert(visible, `missing visible domain ${domain}`);
        assert(visible === `${tally.correct}/${tally.scored}`, `domain ${domain}: ${visible}`);
    }
    const domainTotal = Object.values(route.domains).reduce((sum, tally) => sum + tally.scored, 0);
    const domainCorrect = Object.values(route.domains).reduce((sum, tally) => sum + tally.correct, 0);
    assert(figures.some(([name, text]) => name === 'domains-total' && text === `${domainCorrect}/${domainTotal}`));
    const routesShown = await js(() =>
        [...document.querySelectorAll('[data-figure$="-route"]')].map((e) => e.dataset.figure)
    );
    assert(routesShown.includes('section-1-route') && routesShown.includes('section-3-route'));
    await click('#plan-results-tab-review');
    for (let n = 1; n <= 4; n++) {
        await click(`#plan-review-tab-${route.modules[n - 1].id}`);
        await css('.PlanReview [data-review]');
        const labels = await js(() =>
            [...document.querySelectorAll('.PlanReview [data-figure="review-outcome"]')].map((x) =>
                x.textContent.trim()
            )
        );
        assert.deepEqual(
            labels,
            route.modules[n - 1].items.map(
                (q) => ({ Unscored: 'Unscored pretest question', Unanswered: 'Omitted' })[q.outcome] ?? q.outcome
            )
        );
        const ids = await js(() =>
            [...document.querySelectorAll('[data-review]')].map((e) => e.getAttribute('data-review'))
        );
        assert(ids.length === (n <= 2 ? 27 : 22), `review section ${n} count ${ids.length}`);
        reviewIds.push(...ids);
    }
    assert.deepEqual(reviewIds, presented);
    assert.equal(new Set(presented).size, 98);
    assert.equal(new Set(reviewIds).size, reviewIds.length);
    writeFileSync(
        `${out}/native.json`,
        JSON.stringify(
            { route: route.name, candidateId: id, examHash: expectedHash, attempt: saved, promptIds: presented, reviewIds, checkpoint, figures },
            null,
            2
        )
    );
    log('PASS', {
        route: route.name,
        counts: route.modules.map((m) => m.items.length),
        correct: route.correct,
        prompts: presented.length,
        review: reviewIds.length,
    });
} catch (error) {
    console.error(error);
    if (client.sessionId) {
        try {
            writeFileSync(
                `${out}/failure-dom.json`,
                JSON.stringify(
                    await js(() => ({
                        body: document.body.innerText.slice(0, 8000),
                        buttons: [...document.querySelectorAll('button')].map((b) => b.textContent.trim()),
                    })),
                    null,
                    2
                )
            );
        } catch {}
    }
    process.exitCode = 1;
} finally {
    if (client.sessionId) await client.deleteSession().catch((error) => console.warn('Session ended', error));
    await runner.stop();
}
