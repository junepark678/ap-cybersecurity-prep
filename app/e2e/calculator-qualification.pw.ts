import { readFileSync } from 'node:fs';
import type { Locator, Page, TestInfo } from '@playwright/test';
import { expect, test } from './fixtures';
import { beginPlan, endSection, leavePlan, promptPane, resumeButton, savedPlans, startSection } from './support/plan-flow';
import type { qualificationEngine, ScalarCase } from './support/calculator-qualification-engine';
import { calculatorText } from '../src/text/calculator';

const scalarCorpus = JSON.parse(readFileSync(new URL('../src/calculator/corpus.json', import.meta.url), 'utf8')) as typeof import('../src/calculator/corpus.json');
const pointCorpus = JSON.parse(readFileSync(new URL('../src/calculator/plot/points-corpus.json', import.meta.url), 'utf8')) as typeof import('../src/calculator/plot/points-corpus.json');
const relationCorpus = JSON.parse(readFileSync(new URL('../src/calculator/plot/relations-corpus.json', import.meta.url), 'utf8')) as typeof import('../src/calculator/plot/relations-corpus.json');
type CalculusRow = { id: string; gate: boolean; angle?: 'radians' | 'degrees'; expression?: string;
  rows?: { id: string; text: string }[]; codes?: string[]; tolerance?: { value: string; kind: string } };
const calculusCorpus = JSON.parse(readFileSync(
  new URL('../src/calculator/calculus-contract-corpus.json', import.meta.url), 'utf8',
)) as CalculusRow[];
const title = 'Synthetic Calculator Policies';
type Host = 'standalone' | 'timed';
type Axis = 'x' | 'y';
type Sample = Record<Axis, number>;
type Point = { kinds: string[]; ids: (string | number)[]; touch?: boolean;
  maxXError?: number; maxYError?: number };
type RecordRow = {
  name: string; rows: string[]; points: Point[]; view?: typeof pointCorpus.defaults.view;
  columns?: number; height?: number; inside?: { in: number[]; out: number[] }[];
  notes: { kind: string; ids: (string | number)[]; from?: string; to?: string; y?: string; at?: string }[];
  malformed?: string[]; unsupported?: number[]; overlap?: { found: boolean };
};

const oracle = () => JSON.parse(readFileSync(process.env.APCY_ME17_ORACLE!, 'utf8')) as {
  scalar: Record<string, Record<string, string>>;
  calculus: Record<string, string>;
  points: Record<string, Record<Axis, string>[]>;
  relations: Record<string, Record<Axis, string>[]>;
  samples: Record<string, Sample[]>;
  noteCoordinates: Record<string, Record<string, number>[]>;
};

// Playwright serializes its callback. Only the local bundle below installs this global.
declare global { interface Window { qualificationEngine: typeof qualificationEngine } }

async function panel(page: Page) {
  await page.getByRole('button', { name: 'Calculator', exact: true }).press('Enter');
  return page.getByRole('dialog', { name: 'Calculator' });
}

/** The calculator of a host: on its bench, or in the panel of a timed part that allows a graph. */
async function open(page: Page, appUrl: string, host: Host): Promise<Locator> {
  if (host === 'standalone') {
    await page.goto(new URL('gallery-calculator.html?bare', appUrl).href);
    return page.locator('.Wk');
  }
  await page.goto(appUrl);
  await beginPlan(page, title, 'Standard');
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', 'fx-calc-m1-q01');
  // A part without graphing: a row has its value, and a row in x draws nothing.
  const scientific = await panel(page);
  await expect(scientific.getByRole('textbox', { name: 'Row 1', exact: true })).toBeFocused();
  await page.keyboard.type('2^10');
  await expect(scientific.locator('.WkResult').first()).toHaveAttribute('data-value', '1024');
  await page.keyboard.press('Enter');
  await page.keyboard.type('y=x');
  await expect(scientific.locator('.Wk__graph')).toHaveCount(0);
  await page.keyboard.press('Backspace');
  await page.keyboard.press('Backspace');
  await page.keyboard.press('Backspace');
  await page.keyboard.press('Backspace');
  await expect(scientific.locator('.WkRow')).toHaveCount(1);
  await page.keyboard.press('Escape');
  await endSection(page);
  await startSection(page);
  return panel(page);
}

async function attach(info: TestInfo, name: string, data: unknown) {
  await info.attach(name, { body: JSON.stringify(data, null, 2), contentType: 'application/json' });
}

function error(id: string, actual: number, expected: number) {
  expect.soft(Number.isFinite(actual), id).toBe(true);
  const absolute = Math.abs(actual - expected);
  return { id, actual, expected, absolute, relative: expected === 0 ? null : absolute / Math.abs(expected) };
}

function maxima(errors: ReturnType<typeof error>[]) {
  return {
    absolute: errors.reduce((max, row) => row.absolute > max.absolute ? row : max, errors[0]),
    relative: errors.filter(row => row.relative !== null)
      .reduce<typeof errors[number] | null>((max, row) => !max || row.relative! > max.relative! ? row : max, null),
  };
}

async function scalar(page: Page, info: TestInfo, host: Host) {
  const independent = oracle().scalar;
  const errors: ReturnType<typeof error>[] = [];
  const results = [];
  for (const row of scalarCorpus) {
    const expected = independent[row.id];
    const actual = await page.evaluate(({ row, center }) => window.qualificationEngine.scalar(row, center), {
      row: row as ScalarCase, center: expected?.center === undefined ? undefined : Number(expected.center),
    });
    results.push({ id: row.id, actual });
    if (row.expected.error) {
      expect.soft(actual.error, row.id).toMatchObject(row.expected.error);
      continue;
    }
    for (const [field, decimal] of Object.entries(expected)) {
      const value = actual.values?.[field as keyof typeof actual.values] ?? NaN;
      const seeded = process.env.APCY_ME17_SEED === host && row.id === 'elementary-precedence';
      const target = Number(decimal) + (seeded ? 1 : 0);
      const measurement = error(`${row.id}.${field}`, value, target);
      errors.push(measurement);
      const tolerance = row.tolerance!;
      const limit = tolerance.kind === 'relative' ? Number(tolerance.value) * Math.abs(target)
        : Number(tolerance.value ?? tolerance.coordinate);
      expect.soft(measurement.absolute, seeded ? 'ME1.7 seeded numeric assertion' : measurement.id)
        .toBeLessThanOrEqual(limit);
      if (tolerance.kind === 'coordinate-and-residual') {
        expect.soft((value - 1) ** 2, 'tangent-root residual').toBeLessThanOrEqual(Number(tolerance.residual));
      }
    }
  }
  await attach(info, 'scalar', { results, errors, worst: maxima(errors) });
}

async function calculus(page: Page, info: TestInfo) {
  const expected = oracle().calculus;
  const errors: ReturnType<typeof error>[] = [];
  const results = [];
  for (const row of calculusCorpus) {
    const actual = await page.evaluate(input => window.qualificationEngine.calculus(input), row);
    results.push({ id: row.id, actual, gate: row.gate });
    if (!row.gate) {
      expect.soft('value' in actual || 'code' in actual, row.id).toBe(true);
    } else if ('code' in actual || !row.tolerance) {
      expect.soft(row.codes, row.id).toContain('code' in actual ? actual.code : undefined);
      expect.soft(actual, row.id).not.toHaveProperty('value');
    } else {
      const target = Number(expected[row.id]);
      const measurement = error(row.id, 'value' in actual ? actual.value : NaN, target);
      errors.push(measurement);
      const limit = Number(row.tolerance.value) * (row.tolerance.kind === 'relative' ? Math.abs(target) : 1);
      expect.soft(measurement.absolute, row.id).toBeLessThanOrEqual(limit);
    }
  }
  await attach(info, 'calculus', { results, errors, worst: maxima(errors) });
}

async function graph(page: Page, info: TestInfo, suite: 'points' | 'relations', dropFloorNote = false) {
  const corpus = suite === 'points' ? pointCorpus : relationCorpus;
  const independent = oracle();
  const errors: ReturnType<typeof error>[] = [];
  const results = [];
  for (const row of corpus.records as RecordRow[]) {
    const spec = { ...corpus.defaults, view: row.view ?? corpus.defaults.view,
      columns: row.columns ?? corpus.defaults.columns, height: row.height ?? corpus.defaults.height };
    const mutate = dropFloorNote && row.rows.length === 1 && row.rows[0] === 'floor(x)';
    const actual = await page.evaluate(async ({ rows, spec, samples, mutate }) => {
      const result = await window.qualificationEngine.graph(rows, spec, 'radians', samples);
      return mutate ? { ...result, notes: result.notes.filter(note => note.kind !== 'zero') } : result;
    }, { rows: row.rows, spec, samples: independent.samples[row.name] ?? [], mutate });
    const expectedNotes = row.notes.map(({ from: _from, to: _to, y: _y, at: _at, ids, ...printed }) => ({
      ...printed, ids: ids.map(id => typeof id === 'number' ? `r${id + 1}` : id),
    }));
    const notesWithoutBands = actual.notes.filter(note => note.kind !== 'rootBand');
    const observedNotes = notesWithoutBands.map(note => ({
      kind: note.kind, ids: 'ids' in note ? note.ids : [],
      ...(suite === 'points' && note.kind === 'notDrawn' && note.failure ? { code: note.failure.code } : {}),
      ...(suite === 'points' && (note.kind === 'zero' || note.kind === 'level') ? { fromText: note.fromText, toText: note.toText } : {}),
      ...(suite === 'points' && note.kind === 'gap' ? { atText: note.atText } : {}),
    }));
    expect.soft(observedNotes, `${row.name}: notes`).toEqual(expectedNotes);
    if (suite === 'points') {
      notesWithoutBands.forEach((note, index) => {
        const want = independent.noteCoordinates[row.name][index];
        if (!want) return;
        for (const [key, value] of Object.entries(want)) {
          const got = (note as unknown as Record<string, unknown>)[key];
          expect.soft(typeof got === 'number' ? Math.abs(got - value) : Infinity, `${row.name}: ${note.kind} ${key}`)
            .toBeLessThanOrEqual(1e-12 * Math.max(1, Math.abs(value)));
        }
      });
      for (const id of row.malformed ?? []) {
        expect.soft(actual.points.some(point => point.ids.includes(id)), `${row.name}: malformed row ${id}`).toBe(false);
        expect.soft(actual.diagnostics[Number(id.slice(1)) - 1], `${row.name}: malformed row diagnostic`)
          .toMatchObject({ drawn: false, failure: { code: 'syntax' } });
      }
    }
    results.push({ name: row.name, ...actual });
    const coordinates = independent[suite][row.name];
    const bands = actual.notes.filter(note => note.kind === 'rootBand');
    const available = actual.points.slice();
    row.points.forEach((point, index) => {
      const ids = point.ids.map(id => typeof id === 'number' ? `r${id + 1}` : id);
      const target = { x: Number(coordinates[index].x), y: Number(coordinates[index].y) };
      const distance = (p: Sample) => Math.hypot(p.x - target.x, p.y - target.y);
      const closest = available.filter(p => p.ids.join() === ids.join() && p.kinds.join() === point.kinds.join())
        .sort((a, b) => distance(a) - distance(b))[0];
      const label = `${row.name}: ${point.kinds.join('+')} ${ids.join(',')} #${index + 1}`;
      if (point.kinds.includes('root')) {
        const index = bands.findIndex(band => band.ids.join() === ids.join() && band.from <= target.x && band.to >= target.x);
        if (index >= 0) {
          const band = bands.splice(index, 1)[0]!;
          expect.soft(band.to - band.from, label).toBeLessThanOrEqual(
            2 * (point.maxXError ?? (point.touch ? 1e-6 : 1e-12) * Math.max(1, Math.abs(target.x))));
          return;
        }
      }
      expect.soft(closest, label).toBeDefined();
      if (!closest) return;
      available.splice(available.indexOf(closest), 1);
      expect.soft(closest.touch, label).toBe(point.touch ?? false);
      for (const axis of ['x', 'y'] as const) {
        const measurement = error(`${label}.${axis}`, closest[axis], target[axis]);
        errors.push(measurement);
        const loose = axis === 'x' && (point.touch || point.kinds.some(kind => kind === 'minimum' || kind === 'maximum') && !point.kinds.includes('root'));
        const scale = Math.max(1, Math.abs(target[axis]));
        const limit = (axis === 'x' ? point.maxXError : point.maxYError) ??
          (loose || suite === 'relations' && point.touch ? 1e-6 : suite === 'points' ? 1e-12 : 1e-9) * scale;
        const halfWidth = closest[`${axis}Error`];
        expect.soft(halfWidth, `${measurement.id} half-width`).toBeLessThanOrEqual(limit);
        expect.soft(measurement.absolute, measurement.id).toBeLessThanOrEqual(halfWidth + 1e-12 * scale);
      }
    });
    expect.soft(available, `${row.name}: unmatched points`).toEqual([]);
    expect.soft(bands, `${row.name}: unmatched bands`).toEqual([]);
    if (suite === 'relations') {
      expect.soft(actual.unsupported, row.name).toEqual(row.unsupported ?? []);
      for (const index of row.unsupported ?? []) {
        const diagnostic = actual.diagnostics[index];
        expect.soft(diagnostic, `${row.name}: unsupported row ${index}`)
          .toMatchObject({ reason: 'unsupported', drawn: false });
        expect.soft(diagnostic?.failure?.message, row.name).toMatch(/not graphed|nothing to graph/);
      }
      row.inside?.forEach((sample, index) => {
        expect.soft(actual.inside[index], row.name).toEqual(sample.in);
        for (const outside of sample.out) expect.soft(actual.inside[index], row.name).not.toContain(outside);
      });
      if (row.overlap) expect.soft(actual.overlap?.found, row.name).toBe(row.overlap.found);
    }
  }
  await attach(info, suite, { results, errors, worst: maxima(errors) });
}

for (const host of ['standalone', 'timed'] as const) {
  test(`ME1.7 ${host} scalar corpus`, async ({ page, appUrl }, info) => {
    await open(page, appUrl, host);
    await page.addScriptTag({ url: new URL('calculator-qualification-engine.js', appUrl).href });
    await scalar(page, info, host);
    await calculus(page, info);
  });

  for (const suite of ['points', 'relations'] as const) {
    test(`ME1.7 ${host} ${suite} corpus`, async ({ page, appUrl }, info) => {
      test.setTimeout(90_000);
      await open(page, appUrl, host);
      await page.addScriptTag({ url: new URL('calculator-qualification-engine.js', appUrl).href });
      await graph(page, info, suite, host === 'standalone' && process.env.APCY_ME17_SEED === 'notes');
    });
  }

  test(`ME1.7 ${host} keyboard, resize, zoom, rapid edits and recovery`, async ({ page, appUrl }, info) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    let calc = await open(page, appUrl, host);
    const timer = page.getByRole('timer', { name: 'Time remaining' });
    if (host === 'timed') await promptPane(page).getByRole('radio', { name: 'C C' }).click();
    const before = host === 'timed' ? await timer.innerText() : null;
    const field = () => calc.getByRole('textbox', { name: 'Row 1', exact: true });
    const result = () => calc.locator('.WkRow').first().locator('.WkResult');
    const canvas = () => calc.locator('.Wk__graph canvas');
    /** Writes the first row anew. */
    const write = async (text: string) => {
      await field().focus();
      await page.keyboard.press('ControlOrMeta+a');
      await page.keyboard.type(text);
    };
    await write('1/0');
    await page.keyboard.press('ArrowRight');
    await expect(field()).toHaveAttribute('aria-invalid', 'true');
    await write('6*7');
    await expect(result()).toHaveAttribute('data-value', '42');
    await write('y=x');
    await expect(canvas()).toHaveAttribute('data-render', 'done');
    const wide = JSON.parse((await canvas().getAttribute('data-view'))!).xMax as number;
    await canvas().focus();
    await page.keyboard.press('+');
    await expect.poll(async () => JSON.parse((await canvas().getAttribute('data-view'))!).xMax as number).toBeLessThan(wide);
    await expect(canvas()).toHaveAttribute('data-render', 'done');
    if (host === 'timed') {
      const resize = calc.getByRole('button', { name: calculatorText.resizePanel, exact: true });
      const width = (await calc.boundingBox())!.width;
      await resize.press('ArrowRight');
      await expect.poll(async () => (await calc.boundingBox())!.width).not.toBe(width);
    }
    await page.setViewportSize({ width: 640, height: 700 });
    await field().scrollIntoViewIfNeeded();
    await expect(field()).toBeInViewport();
    await expect(canvas()).toHaveAttribute('data-render', 'done');
    const timings = await field().evaluate(async node => {
      const input = node as HTMLInputElement;
      const graph = input.closest('.Wk')!.querySelector('.Wk__graph canvas')!;
      const until = async (check: () => boolean) => {
        const start = performance.now();
        while (!check()) {
          if (performance.now() - start > 3000) throw new Error('Calculator did not settle within 3 seconds');
          await new Promise(requestAnimationFrame);
        }
        return performance.now() - start;
      };
      // The whole row is replaced by text from elsewhere, as a paste over everything does.
      const change = (value: string) => {
        input.dispatchEvent(new KeyboardEvent('keydown', { key: 'a', ctrlKey: true, bubbles: true, cancelable: true }));
        const data = new DataTransfer();
        data.setData('text/plain', value);
        input.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
      };
      const frame = () => new Promise(requestAnimationFrame);
      for (const source of ['y=sin(5000*x)', 'y=tan(x)', 'y=1/(x-2)^2']) {
        change(source);
        await frame();
      }
      const graphStart = performance.now();
      change('y=x^2-2');
      await frame();
      await until(() => graph.getAttribute('data-render') === 'done' && graph.getAttribute('aria-label')!.includes('x^2-2'));
      const graphMs = performance.now() - graphStart;
      change('y=sin(4999*x)');
      await frame();
      const keyboardStart = performance.now();
      change('19+23');
      await until(() => input.closest('.WkRow')!.querySelector('.WkResult')?.getAttribute('data-value') === '42');
      return { graphMs, keyboardMs: performance.now() - keyboardStart };
    });
    await attach(info, 'interaction-latency', timings);
    await expect(result()).toHaveAttribute('data-value', '42');
    if (host === 'timed') {
      await expect(timer).not.toHaveText(before!);
      const saved = await savedPlans(page);
      expect(saved).toHaveLength(1);
      await leavePlan(page);
      await page.reload();
      await resumeButton(page, title, 1).click();
      await expect(promptPane(page).getByRole('radio', { name: 'C C' })).toHaveAttribute('aria-checked', 'true');
      expect((await savedPlans(page))[0].snapshot.id).toBe(saved[0].snapshot.id);
      calc = await panel(page);
      await expect(timer).toBeVisible();
    } else {
      await page.reload();
    }
    await expect(result()).toHaveAttribute('data-value', '42');
  });
}

test('ME1.7 installed timed plan transitions', async ({ page, appUrl }, info) => {
  await page.clock.install();
  const calc = await open(page, appUrl, 'timed');
  await expect(calc.locator('.WkResult').first()).toHaveAttribute('data-value', '1024');
  // Expire the switchable part with the calculator open, then exercise off/keep/clear from the real files.
  await page.clock.fastForward(600_000);
  await expect(calc).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Section 3', exact: true })).toBeFocused();
  await expect.poll(async () => (await savedPlans(page))[0].snapshot.state.phase)
    .toEqual({ kind: 'intro', module: 'm3' });
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', 'fx-calc-m3-q01');
  await expect(page.getByRole('button', { name: 'Calculator', exact: true })).toHaveCount(0);
  await endSection(page);
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', 'fx-calc-m4-q01');
  const kept = await panel(page);
  await expect(kept.locator('.WkResult').first()).toHaveAttribute('data-value', '1024');
  await page.keyboard.press('Escape');
  await endSection(page);
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', 'fx-calc-m5-q01');
  const cleared = await panel(page);
  await expect(cleared.locator('.WkRow')).toHaveCount(1);
  await expect(cleared.locator('.WkResult')).toHaveCount(0);
  // A part with a graph draws a row in x.
  await page.keyboard.type('y=x');
  await expect(cleared.locator('.Wk__graph canvas')).toHaveAttribute('data-render', 'done');
  await attach(info, 'transitions', await savedPlans(page));
});

test('ME1.7 expanded multiple roots probe', async ({ page, appUrl }, info) => {
  test.setTimeout(600_000);
  await open(page, appUrl, 'standalone');
  await page.addScriptTag({ url: new URL('calculator-qualification-engine.js', appUrl).href });
  const baseline = JSON.parse(readFileSync(new URL('../src/calculator/plot/ordinary-points-baseline.json', import.meta.url), 'utf8')) as typeof import('../src/calculator/plot/ordinary-points-baseline.json');
  const view = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
  const changed: string[] = [];
  for (const { text, results } of baseline.rows) {
    const rowView = text === '(x^3-3*x^2+3*x-1)/2' ? { ...view, xMin: 0.99, xMax: 1.01 } : view;
    const actual = await page.evaluate(({ text, specs }) => window.qualificationEngine.rootRecords(text, specs),
      { text, specs: baseline.widths.map(columns => ({ view: rowView, columns, height: 400 })) });
    actual.forEach(({ roots, notes }, index) => {
      const columns = baseline.widths[index]!;
      const record = results[index]!;
      // Both browser engines already differ from Node for these two views at 123290d4.
      const logRoot = text !== 'ln(x+2)-1' ? undefined : ({
        505: { x: 0.7182818284590476, xError: 7.105427357601002e-15 },
        1300: { x: 0.7182818284590444, xError: 3.552713678800501e-15 },
      } as Record<number, { x: number; xError: number }>)[columns];
      const expected = logRoot ? { ...record, roots: [{ ...record.roots[0]!, ...logRoot }] } : record;
      const bands = notes.filter(note => note.kind === 'rootBand');
      const label = `${text}, ${baseline.widths[index]} columns`;
      if (text === '(x^3-3*x^2+3*x-1)/2' && info.project.name === 'webkit-file') {
        // Library rounding changes the refined endpoints. A legacy point is also valid if its interval covers the root.
        expect.soft(roots.length + bands.length, label).toBe(1);
        expect.soft(roots.every(root => Math.abs(root.x - 1) <= root.xError && root.xError < 0.0005), label).toBe(true);
        expect.soft(notes.filter(note => note.kind !== 'rootBand'), label)
          .toEqual(expected.notes.filter(note => note.kind !== 'rootBand'));
        expect.soft(bands.every(band => band.from <= 1 && band.to >= 1 && band.to - band.from < 0.001), label).toBe(true);
        return;
      }
      if (!bands.length || text === '(x^3-3*x^2+3*x-1)/2') {
        expect.soft({ roots, notes }, label).toEqual(expected);
        return;
      }
      changed.push(label);
      const replaced = expected.roots.filter(root => bands.some(band => band.from <= root.x + root.xError && band.to >= root.x - root.xError &&
        (band.from < root.x - root.xError || band.to > root.x + root.xError)));
      if (text === '1000*abs(x^2-2)') {
        expect.soft(bands.every(band => [-Math.SQRT2, Math.SQRT2].some(x => band.from <= x && band.to >= x)), label).toBe(true);
      } else expect.soft(replaced.length, label).toBeGreaterThan(0);
      expect.soft(roots, label).toEqual(expected.roots.filter(root => !replaced.includes(root)));
      expect.soft(notes.filter(note => note.kind !== 'rootBand'), label).toEqual(expected.notes);
    });
  }
  for (const [text, xMin, xMax, root, widths] of [
    ['nthroot(x,3)+100', -1000001, -999999, -1000000, [800]],
    ['(x^3-3*x^2+3*x-1)^(1/3)', 0.99, 1.01, 1, [160, 261]],
    ['(x^3-3*x^2+3*x-1)^(4/3)', 0.99, 1.01, 1, [160]],
  ] as const) {
    const records = await page.evaluate(({ text, specs }) => window.qualificationEngine.rootRecords(text, specs), {
      text, specs: widths.map(columns => ({ view: { ...view, xMin, xMax }, columns, height: 400 })),
    });
    for (const [index, { roots, notes }] of records.entries()) {
      const bands = notes.filter(note => note.kind === 'rootBand');
      const label = `${text}, ${widths[index]} columns`;
      expect.soft(roots.length + bands.length, label).toBe(1);
      expect.soft(roots.every(point => Math.abs(point.x - root) <= point.xError), label).toBe(true);
      expect.soft(bands.every(band => !band.unresolved && band.from <= root && root <= band.to), label).toBe(true);
    }
  }
  for (const [text, expected] of [
    ['max(x,0.1)-0.10', { kind: 'zero', fromText: '-10', toText: '0.1' }],
    ['max(x,0.1)-0.10000000000000001', { kind: 'rootBand', unresolved: true }],
  ] as const) {
    const [record] = await page.evaluate(({ text, spec }) => window.qualificationEngine.rootRecords(text, [spec]),
      { text, spec: { view, columns: 800, height: 400 } });
    expect.soft(record.roots, text).toEqual([]);
    expect.soft(record.notes, text).toEqual([expect.objectContaining(expected)]);
  }
  const [powerEdge] = await page.evaluate(spec => window.qualificationEngine.rootRecords('(x^3-3*x^2+3*x-1)^0.5', [spec]),
    { view: { ...view, xMin: 0.99, xMax: 1.01 }, columns: 160, height: 400 });
  expect.soft(powerEdge.roots).toEqual([]);
  expect.soft(powerEdge.notes.filter(note => note.kind === 'rootBand' && !note.unresolved)).toEqual([]);
  for (const [text, expected] of [
    ['(x-0.1)^0.5', [0.1]],
    ['(3-x^2)^(1/2)', [-Math.sqrt(3), Math.sqrt(3)]],
  ] as const) {
    const widths = [160, 261, 533, 800, 1300];
    const records = await page.evaluate(({ text, specs }) => window.qualificationEngine.rootRecords(text, specs), {
      text, specs: widths.map(columns => ({ view, columns, height: 400 })),
    });
    for (const [index, { roots, notes }] of records.entries()) {
      const label = `${text}, ${widths[index]} columns`;
      expect.soft(roots.map(point => point.kinds), label).toEqual(expected.map(() => ['root', 'endpoint']));
      expect.soft(roots.every((point, i) => Math.abs(point.x - expected[i]!) <= point.xError), label).toBe(true);
      expect.soft(notes, label).toEqual([]);
    }
  }
  const [hole] = await page.evaluate(spec => window.qualificationEngine.rootRecords('(x^2-6*x+9)/(x-3)', [spec]),
    { view, columns: 980, height: 400 });
  expect(hole.roots).toEqual([]);
  expect(hole.notes).toContainEqual({ kind: 'gap', ids: ['f'], at: 3, atText: '3' });
  const expanded = ['x^2-2*x+1', 'x^3-3*x^2+3*x-1', 'x^4-4*x^3+6*x^2-4*x+1', 'x^5-5*x^4+10*x^3-10*x^2+5*x-1'];
  const failures: string[] = [];
  let checked = 0;
  for (const text of expanded) {
    for (const [xMin, xMax] of [[0.99, 1.01], [0.5, 1.5], [0, 2]] as const) {
      for (let width = 160; width <= 1300; width += 100) {
        const specs = Array.from({ length: Math.min(100, 1301 - width) }, (_, index) => ({
          view: { ...view, xMin, xMax }, columns: width + index, height: 400,
        }));
        const rows = await page.evaluate(({ text, specs }) => window.qualificationEngine.rootRecords(text, specs), { text, specs });
        for (const [index, { roots, notes }] of rows.entries()) {
          const bands = notes.filter(note => note.kind === 'rootBand' || note.kind === 'zero');
          if (roots.some(root => Math.abs(root.x - 1) > root.xError) ||
              bands.some(band => band.from > 1 || band.to < 1) || (!roots.length && !bands.length)) {
            if (failures.length < 20) failures.push(`${text} [${xMin},${xMax}] at ${width + index}: ${JSON.stringify({ roots, notes })}`);
          }
          checked += 1;
        }
      }
    }
  }
  expect(failures).toEqual([]);
  await attach(info, 'expanded-multiple-roots', { checked, changed });
});
