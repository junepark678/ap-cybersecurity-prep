import { describe, expect, it, vi } from 'vitest';
import { annotationScope } from '../../annotations';
import { full, harness, mini } from '../../testing/session-support';
import { ALL_SOURCES, knownTab, moveTab, partAtScroll, sourceTabs, workspaceContent, workspaceState } from './model';
import { createWorkspaceView } from './view-state';

describe('the Section II workspace model (#92)', () => {
  it('lists fx-full\'s six sources in package order, numbered and titled (DEC-55, UI-FRQ-02)', () => {
    const content = workspaceContent(full.pack);
    expect(content.sources.map(source => source.id)).toEqual(['S1', 'S2', 'S3', 'S4', 'S5', 'S6']);
    expect(content.sources[0]).toMatchObject({ number: 1, name: 'Source 1: Placeholder log', annotationKey: annotationScope.source('S1'), scope: 'source-S1' });
    expect(sourceTabs(content).map(tab => tab.label)).toEqual(['All Sources', ...full.pack.section2.sources.map((source, i) => `Source ${i + 1}: ${source.title}`)]);
    expect(sourceTabs(content)[0].id).toBe(ALL_SOURCES);
  });

  it('groups the prompts into five lettered parts in the engine\'s order, subparts kept apart (DEC-56)', () => {
    const content = workspaceContent(full.pack);
    expect(content.parts.map(part => part.letter)).toEqual(['A', 'B', 'C', 'D', 'E']);
    expect(content.parts.map(part => part.index)).toEqual([0, 1, 2, 3, 4]);
    const h = harness();
    h.start('II');
    expect(Object.keys(h.attempt().responses)).toEqual(content.parts.map(part => part.letter));
    expect(content.parts[1].prompts.map(prompt => [prompt.sub, prompt.scope, prompt.annotationKey]))
      .toEqual([['i', 'prompt-B-i', 'II:prompt:B:i'], ['ii', 'prompt-B-ii', 'II:prompt:B:ii']]);
    expect(content.parts[0].prompts).toHaveLength(1);
    expect(content.parts[0].prompts[0]).toMatchObject({ sub: null, scope: 'prompt-A', annotationKey: 'II:prompt:A' });
    expect(workspaceContent(mini.pack).parts.map(part => part.letter)).toEqual(['A', 'B']);
  });

  it('uses scope ids unique on the page for every source and prompt (DEC-51)', () => {
    const content = workspaceContent(full.pack);
    const scopes = [...content.sources.map(source => source.scope), ...content.parts.flatMap(part => part.prompts.map(prompt => prompt.scope))];
    expect(new Set(scopes).size).toBe(scopes.length);
  });

  it('reads the current part, the divider and the annotations on S8 only', () => {
    const h = harness();
    h.start();
    expect(workspaceState(h.engine.getState())).toBeNull();
    const two = harness();
    two.start('II');
    expect(workspaceState(two.engine.getState())).toEqual({ index: 0, dividerRatio: 0.5, annotations: {} });
    two.send({ type: 'setPref', key: 'dividerRatio', value: 0.3 });
    two.send({ type: 'goToQuestion', index: 3 });
    expect(workspaceState(two.engine.getState())).toMatchObject({ index: 3, dividerRatio: 0.3 });
    two.send({ type: 'openReview' });
    expect(workspaceState(two.engine.getState())).toBeNull();
  });

  it('starts Section II at equal halves even after Section I moved the divider (DEC-54)', () => {
    const h = harness();
    h.start();
    h.send({ type: 'setPref', key: 'dividerRatio', value: 0.7 });
    h.end();
    h.send({ type: 'skipBreak' });
    expect(workspaceState(h.engine.getState())?.dividerRatio).toBe(0.5);
  });

  it('takes the last heading at or above the pane top, A by default and the last part at the end (DEC-59)', () => {
    const tops = [100, 400, 700, 1000, 1300];
    expect(partAtScroll(tops, 50, false)).toBe(0);
    expect(partAtScroll(tops, 100, false)).toBe(0);
    expect(partAtScroll(tops, 399, false)).toBe(1); // one pixel of slack
    expect(partAtScroll(tops, 650, false)).toBe(1);
    expect(partAtScroll(tops, 1299.5, false)).toBe(4);
    expect(partAtScroll(tops.map(top => top - 2000), 0, false)).toBe(4);
    expect(partAtScroll(tops, 50, true)).toBe(4);
    expect(partAtScroll([], 0, false)).toBe(0);
  });

  it('moves along the tabs with Left, Right, Home and End, wrapping at the ends (DEC-55)', () => {
    expect(moveTab('ArrowRight', 0, 7)).toBe(1);
    expect(moveTab('ArrowRight', 6, 7)).toBe(0);
    expect(moveTab('ArrowLeft', 0, 7)).toBe(6);
    expect(moveTab('Home', 4, 7)).toBe(0);
    expect(moveTab('End', 1, 7)).toBe(6);
    expect(moveTab('ArrowDown', 1, 7)).toBeNull();
  });

  it('keeps a known stored tab and falls back to All Sources', () => {
    const content = workspaceContent(full.pack);
    expect(knownTab('S3', content)).toBe('S3');
    expect(knownTab(ALL_SOURCES, content)).toBe(ALL_SOURCES);
    expect(knownTab('S9', content)).toBe(ALL_SOURCES);
  });
});

describe('the workspace view state (#92)', () => {
  it('starts on All Sources at the top with no request', () => {
    const view = createWorkspaceView();
    expect(view.tab).toBe(ALL_SOURCES);
    expect(view.right).toBe(0);
    expect(view.offsets.size).toBe(0);
    expect(view.takeFocus()).toBeNull();
  });

  it('serves a focus request once, to a listener or to the next taker (DEC-59)', () => {
    const view = createWorkspaceView();
    const seen: (string | null)[] = [];
    const off = view.subscribe(() => seen.push(view.takeFocus()));
    view.requestFocus('C');
    expect(seen).toEqual(['C']);
    expect(view.takeFocus()).toBeNull();
    off();
    const listener = vi.fn();
    view.subscribe(listener)();
    view.requestFocus('E');
    expect(listener).not.toHaveBeenCalled();
    expect(view.takeFocus()).toBe('E');
    expect(view.takeFocus()).toBeNull();
  });
});
