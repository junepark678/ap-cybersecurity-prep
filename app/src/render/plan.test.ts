import { describe, expect, it } from 'vitest';
import { BLOCK_KINDS, FLOW_BLOCK_KINDS, type ContentBlock } from '../content/types';
import { readRepoJson } from '../content/test-support';
import { figureUrl, planBlocks, planRuns, planText, PLANNERS, type PlannedLog, type PlannedTable } from './plan';
import { allFixtureBlocks, FIXTURES, fixturePackage, fixtureScopes } from './test-scopes';

const schema = readRepoJson('schemas/blocks.schema.json');

describe('block kinds', () => {
  it('are exactly those of blocks.schema.json, so a new kind fails here until it has a planner', () => {
    expect([...BLOCK_KINDS]).toEqual(schema.$defs.block.properties.type.enum);
    expect([...FLOW_BLOCK_KINDS]).toEqual(schema.$defs.flow_block.properties.type.enum);
    expect(Object.keys(PLANNERS).sort()).toEqual([...schema.$defs.block.properties.type.enum].sort());
  });

  it('all occur in the fixtures', () => {
    const seen = new Set(allFixtureBlocks().map((block) => block.type));
    expect([...seen].sort()).toEqual([...BLOCK_KINDS].sort());
  });

  it('refuses a block of a kind it does not know instead of dropping it', () => {
    expect(() => planBlocks([{ type: 'diagram' } as unknown as ContentBlock])).toThrow(/No renderer for block kind "diagram"/);
    expect(() => planBlocks([{ type: 'toString' } as unknown as ContentBlock])).toThrow(/No renderer/);
  });
});

describe('text offsets', () => {
  it('number inline runs by UTF-16 code unit, emphasis and code included', () => {
    const plan = planBlocks([
      { type: 'paragraph', text: ['Run ', { em: 'két' }, ' then ', { code: 'ls -la' }, ' 😀.'] },
      { type: 'paragraph', text: 'Next' },
    ]);
    expect(planRuns(plan).map((run) => [run.kind, run.start, run.text])).toEqual([
      ['text', 0, 'Run '], ['em', 4, 'két'], ['text', 7, ' then '], ['code', 13, 'ls -la'], ['text', 19, ' 😀.'], ['text', 23, 'Next'],
    ]);
    expect(planText(plan)).toBe('Run két then ls -la 😀.Next');
  });

  it('follow document order through captions, headers, cells, bodies and titles, and skip row numbers and images', () => {
    const plan = planBlocks([
      { type: 'log', caption: 'Cap', rows: [{ n: 7, text: 'a' }, { n: 12, text: 'bc' }] },
      { type: 'table', caption: 'T', columns: ['h1', 'h2'], rows: [['x', 'y']], row_numbers: true, first_row: 9 },
      { type: 'figure', src: 'figures/a.svg', alt: 'not text', caption: 'F' },
      { type: 'message', headers: [{ name: 'From', value: 'me' }], body: [{ type: 'paragraph', text: 'Hi' }] },
      { type: 'excerpt', title: 'Ti', body: [{ type: 'list', style: 'ordered', items: ['one', 'two'] }, { type: 'code', text: 'z' }] },
    ]);
    expect(planText(plan)).toBe('Capabc' + 'Th1h2xy' + 'F' + 'FrommeHi' + 'Tionetwoz');
    const log = plan[0] as PlannedLog;
    expect(log.rows.map((row) => [row.n, row.text.start])).toEqual([[7, 3], [12, 4]]);
    expect(log.digits).toBe(2);
    const table = plan[1] as PlannedTable;
    expect(table.rows.map((row) => row.n)).toEqual([9]);
    expect(plan.map((block) => block.path)).toEqual(['0', '1', '2', '3', '4']);
    expect(plan[4].type === 'excerpt' && plan[4].body.map((block) => block.path)).toEqual(['4.0', '4.1']);
  });

  it('give a table without row_numbers no numbers', () => {
    const [table] = planBlocks([{ type: 'table', columns: ['a'], rows: [['b'], ['c']] }]) as PlannedTable[];
    expect(table.numbered).toBe(false);
    expect(table.rows.map((row) => row.n)).toEqual([null, null]);
  });

  for (const id of FIXTURES) {
    it(`are contiguous and cover every string of every block in ${id}, and do not change when planned again`, () => {
      const scopes = fixtureScopes(fixturePackage(id));
      expect(scopes.length).toBeGreaterThan(10);
      for (const scope of scopes) {
        const runs = planRuns(planBlocks(scope.blocks));
        let at = 0;
        for (const run of runs) {
          expect(run.start, scope.path).toBe(at);
          expect(run.text.length, scope.path).toBeGreaterThan(0);
          at += run.text.length;
        }
        expect(planText(planBlocks(structuredClone(scope.blocks)))).toBe(runs.map((run) => run.text).join(''));
      }
    });
  }

  it('keep the 200-character log line whole as one run', () => {
    const scopes = fixtureScopes(fixturePackage('fx-full'));
    const log = scopes.flatMap((scope) => scope.blocks).find((block) => block.type === 'log' && block.rows.some((row) => row.text.length === 200));
    expect(log).toBeDefined();
    const [planned] = planBlocks([log!]) as PlannedLog[];
    expect(planned.rows.find((row) => row.n === 2)?.text.text).toHaveLength(200);
  });

  it('keep markup-looking text as the exact string, with no change to any character', () => {
    const hostile = '<script>window.__x=1</script><img src=x onerror=alert(1)> &amp; ${x} {{y}}';
    expect(planText(planBlocks([{ type: 'code', text: hostile }, { type: 'paragraph', text: [hostile, { em: hostile }] }]))).toBe(hostile.repeat(3));
  });
});

describe('figure URLs', () => {
  it('point into the exam folder the build copies figures to', () => {
    expect(figureUrl('fx-full', 'figures/fx-flow.svg')).toBe('exams/fx-full/figures/fx-flow.svg');
  });
  it.each([
    ['fx-full', '../figures/x.svg'], ['fx-full', 'figures/../../x.svg'], ['fx-full', 'figures/sub/x.svg'], ['fx-full', 'figures/x.svg?y'],
    ['fx-full', 'figures/x.SVG'], ['fx-full', 'figures/x.png'], ['fx-full', 'javascript:alert(1)'], ['fx-full', 'https://example.invalid/x.svg'],
    ['fx-full', '//example.invalid/figures/x.svg'], ['fx-full', 'data:image/svg+xml,<svg/>'], ['fx-full', 'figures/.x.svg'],
    ['../x', 'figures/x.svg'], ['FX', 'figures/x.svg'], ['', 'figures/x.svg'], ['a/b', 'figures/x.svg'],
    ['fx--full', 'figures/x.svg'], ['fx-full-', 'figures/x.svg'], ['x'.repeat(41), 'figures/x.svg'],
  ])('refuse exam %j with src %j', (exam, src) => {
    expect(figureUrl(exam, src)).toBeNull();
  });
});
