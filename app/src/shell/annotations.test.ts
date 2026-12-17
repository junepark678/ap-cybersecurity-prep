// @vitest-environment jsdom
import { expect, it } from 'vitest';
import { annotationsFor, captureSelection, defaultStyle, restoreAnchor, saveAnnotation } from '../annotations';
import { examScopes } from '../gallery/block-scopes';
import { planBlocks, planText, rangeFor, runsOf } from '../render';
import { draw, unmount } from '../testing/annotation-view';
import { full, mini } from '../testing/session-support';

it.each([mini, full])('round-trips every reading passage in $pack.exam and excludes read-only content', ({ pack, answers }) => {
  const host = document.createElement('div');
  document.body.append(host);
  const selection = document.getSelection()!;
  let checked = 0;
  try {
    for (const { id, annotationKey, blocks } of examScopes(pack.exam, pack, answers)) {
      const text = planText(planBlocks(blocks));
      const start = Math.floor(text.length / 4);
      const end = Math.ceil(text.length * 3 / 4);
      const root = draw(host, blocks, annotationKey ? annotationsFor({}, annotationKey) : undefined, id);
      selection.removeAllRanges();
      const range = rangeFor(root, start, end);
      if (range) selection.addRange(range);
      const target = captureSelection(selection);
      if (!annotationKey || !text.slice(start, end).trim()) {
        expect(target, id).toBeNull();
        continue;
      }
      expect(target?.anchor, id).toMatchObject({ scope: annotationKey, start, end });
      const saved = saveAnnotation({}, { ...target!, style: defaultStyle, note: '' })!;
      const store = JSON.parse(JSON.stringify({ [annotationKey]: saved.payload }));
      unmount(host);
      const layer = annotationsFor(store, annotationKey);
      const fresh = draw(host, blocks, layer, id);
      const quote = text.slice(start, end);
      expect(restoreAnchor(fresh, layer.records[0].anchor)?.toString(), id).toBe(quote);
      expect([...fresh.querySelectorAll('mark')].map(mark => mark.textContent).join(''), id).toBe(quote);
      expect(runsOf(fresh).map(run => run.text.data).join(''), id).toBe(text);
      checked++;
    }
    expect(checked).toBeGreaterThan(pack.exam === 'fx-full' ? 300 : 40);
  } finally {
    selection.removeAllRanges();
    unmount(host);
    host.remove();
  }
});
