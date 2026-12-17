// Test-only bridge so the annotation module itself never imports Preact or the block renderer.
import { h, render } from 'preact';
import { Blocks, type AnnotationLayer } from '../render';
import type { ContentBlock, ExamPackage } from '../content/types';

// The package generator describes fixture blocks by kind. The renderer has the detailed block schema types.
type FixtureBlocks = ExamPackage['section1']['questions'][number]['stem'];

export function draw(host: Element, blocks: readonly ContentBlock[] | FixtureBlocks, annotations?: AnnotationLayer, scope = 'reading') {
  render(h(Blocks, { scope, blocks: blocks as readonly ContentBlock[], annotations, exam: 'fx-full' }), host);
  return host.firstElementChild!;
}

export function unmount(host: Element) {
  render(null, host);
}
