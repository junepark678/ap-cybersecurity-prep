import type { ContentBlock, ExamQuestions, Inline } from '../../src/content/types.ts';
import { LETTERS, type Target } from './plan.ts';

type Blocks = ExamQuestions['section1']['directions'];

// Read directly from the package, independently of the renderer and its run planner.
function scope(selector: string, blocks: Blocks, exam: string) {
  const runs: string[] = [];
  const numbers: string[] = [];
  const figures: { src: string; alt: string }[] = [];
  const paths: string[] = [];
  function inline(value: Inline) {
    if (typeof value === 'string') runs.push(value);
    else for (const run of value) runs.push(typeof run === 'string' ? run : 'code' in run ? run.code : run.em);
  }
  function visit(block: ContentBlock, path: string) {
    paths.push(path);
    if ('caption' in block && block.caption !== undefined) inline(block.caption);
    switch (block.type) {
      case 'paragraph': case 'code': inline(block.text); break;
      case 'list': block.items.forEach(inline); break;
      case 'log':
        for (const row of block.rows) { numbers.push(String(row.n)); runs.push(row.text); }
        break;
      case 'table':
        block.columns.forEach(inline);
        block.rows.forEach((row, index) => {
          if (block.row_numbers) numbers.push(String((block.first_row ?? 1) + index));
          row.forEach(inline);
        });
        break;
      case 'figure': figures.push({ src: `exams/${exam}/${block.src}`, alt: block.alt }); break;
      case 'message': case 'excerpt':
        if (block.type === 'message') block.headers.forEach(h => runs.push(h.name, h.value));
        else runs.push(block.title);
        block.body.forEach((child, i) => visit(child, `${path}.${i}`));
        break;
    }
  }
  (blocks as unknown as ContentBlock[]).forEach((block, index) => visit(block, String(index)));
  return { selector, paths, runs, numbers, figures };
}

export function scopes(pack: ExamQuestions, target: Target) {
  const expected = (selector: string, blocks: Blocks) => scope(selector, blocks, pack.exam);
  if (target.kind === 'source') return [expected(`[data-source="${target.id}"] .Blocks`, target.source.blocks)];
  if (target.kind === 'part') return [expected(`[data-apcy-scope="prompt-${target.id}"]`, target.prompt.prompt)];
  const q = target.question;
  const result = [expected('.QuestionPane__stem', q.stem),
    ...LETTERS.map(letter => expected(`[data-option="${letter}"] .Blocks`, q.options[letter]))];
  const slot = q.stimulus;
  if (slot) {
    const content = 'ref' in slot ? pack.section1.stimuli.find(s => s.id === slot.ref)! : slot;
    result.push(expected(q.layout === 'split' ? '.StimulusColumn__blocks' : '.QuestionPane__stimulus', content.blocks));
  }
  return result;
}

// Serialized into the page by Playwright. DEC-41 tables, logs and code may scroll inside their own boxes.
// Check the full vertical scroll range (DEC-32/54), including content outside this screenshot.
export async function inspect({ expected, question }: { expected: ReturnType<typeof scopes>; question: boolean }) {
  const errors: string[] = [];
  const wide = '.Table__scroll, .Log__rows, pre.Code';
  const all = (node: ParentNode, css: string) => Array.from(node.querySelectorAll<HTMLElement>(css));
  const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);
  await document.fonts.ready;
  await Promise.all(Array.from(document.images, img => img.decode().catch(() => errors.push('cannot decode ' + img.src))));
  const frame = document.querySelector<HTMLElement>('.ExamFrame__content')!;
  const paneOf = (node: HTMLElement) => node.closest<HTMLElement>('.SplitPanes__scroll') ?? frame;
  const rect = (node: HTMLElement) => node.getBoundingClientRect();
  const scrollable = (overflow: string) => overflow === 'auto' || overflow === 'scroll';
  const wideScroller = (node: HTMLElement, style: CSSStyleDeclaration) => node.matches(wide) && scrollable(style.overflowX);
  // Computed sRGB uses rgba(), other colour spaces use a slash before the alpha.
  const transparent = (color: string) => color === 'transparent' || /^rgba\(.+,\s*0\)$|\/\s*0%?\)$/.test(color);
  const invisibleText = (style: CSSStyleDeclaration) =>
    !parseFloat(style.fontSize) || transparent(style.color) || transparent(style.webkitTextFillColor);

  function checkAncestors(node: HTMLElement, bounds: DOMRect, label: string) {
    for (let parent = node.parentElement; parent; parent = parent.parentElement) {
      const pane = parent === frame || parent.matches('.SplitPanes__scroll');
      const style = getComputedStyle(parent);
      if (!pane && (style.display === 'contents' || style.display === 'inline' ||
          (style.overflowX === 'visible' && style.overflowY === 'visible'))) continue;

      const p = rect(parent);
      const scrollX = wideScroller(parent, style);
      const scrollY = pane && scrollable(style.overflowY);
      const left = p.left + parent.clientLeft - (scrollX ? parent.scrollLeft : 0);
      const top = p.top + parent.clientTop - (scrollY ? parent.scrollTop : 0);
      const right = left + (scrollX ? parent.scrollWidth : parent.clientWidth);
      const bottom = top + (scrollY ? parent.scrollHeight : parent.clientHeight);
      const name = parent.className || parent.tagName;
      if ((pane || style.overflowX !== 'visible') && (bounds.left < left - 1 || bounds.right > right + 1))
        errors.push(label + (pane ? ' outside pane horizontally' : ' horizontally clipped by ' + name));
      if ((pane || style.overflowY !== 'visible') && (bounds.top < top - 1 || bounds.bottom > bottom + 1))
        errors.push(label + (pane ? ' outside pane vertically' : ' vertically clipped by ' + name));
      if (parent === frame) break;
      // Beyond an allowed scroller, only its own box has to fit the next clipping ancestor.
      if (scrollX || scrollY) bounds = p;
    }
  }

  function box(node: HTMLElement, label: string) {
    const style = getComputedStyle(node);
    if (style.display === 'contents') return;
    const b = rect(node);
    if (!b.width || !b.height || style.visibility !== 'visible' || !node.checkVisibility({ checkOpacity: true }))
      errors.push(label + ' hidden');
    checkAncestors(node, b, label);
    if (node.clientWidth && node.scrollWidth > node.clientWidth + 1 && !wideScroller(node, style))
      errors.push(label + ' horizontal overflow');
    if (node.clientHeight && node.scrollHeight > node.clientHeight + 1 && /hidden|clip/.test(style.overflowY))
      errors.push(label + ' vertically clipped');
  }
  for (const pane of [frame, ...all(frame, '.SplitPanes__scroll')]) {
    if (pane.scrollWidth > pane.clientWidth) errors.push(pane.className + ' scrolls sideways');
    const p = rect(pane);
    if (p.left < 0 || p.right > innerWidth || p.top < 0 || p.bottom > innerHeight) errors.push('pane outside viewport');
  }
  for (const spec of expected) {
    const { selector } = spec;
    const roots = all(frame, selector);
    if (roots.length !== 1) { errors.push(selector + ' missing or duplicated'); continue; }
    const root = roots[0];
    const blocks = all(root, '[data-apcy-block]');
    if (!same(blocks.map(b => b.dataset.apcyBlock), spec.paths)) errors.push(selector + ' block order/count');
    for (const block of blocks) {
      if (!block.textContent?.trim() && !block.querySelector('img')) errors.push(selector + ' empty block ' + block.dataset.apcyBlock);
    }
    if (root.textContent !== spec.runs.join('') || !same(all(root, '[data-apcy-o]').map(el => el.textContent), spec.runs))
      errors.push(selector + ' text/order');
    const images = Array.from(root.querySelectorAll('img'));
    if (!same(images.map(img => ({ src: img.getAttribute('src'), alt: img.alt })), spec.figures) ||
        images.some(img => !img.complete || !img.naturalWidth || !img.naturalHeight)) errors.push(selector + ' figure missing or wrong');
    const numbers = all(root, '.Log__n, tbody .Table__n');
    if (!same(numbers.map(n => n.dataset.n), spec.numbers)) errors.push(selector + ' row numbers');
    for (const n of numbers) {
      const before = getComputedStyle(n, '::before');
      if (![JSON.stringify(n.dataset.n), 'attr(data-n)'].includes(before.content) ||
          before.display === 'none' || before.visibility !== 'visible' || Number(before.opacity) === 0 || invisibleText(before))
        errors.push(selector + ' row number not painted ' + n.dataset.n);
    }
    for (const node of [root, ...all(root, '*')]) {
      if (node.matches('[data-apcy-o]') && !node.textContent?.trim()) continue; // a collapsible space between inline runs
      box(node, node === root ? selector : selector + ' ' + node.className);
    }
  }
  if (question) {
    const choices = all(frame, '[role="radio"]');
    if (!same(choices.map(c => c.dataset.option), ['A', 'B', 'C', 'D'])) errors.push('expected four radios A–D in order');
    const group = frame.querySelector<HTMLElement>('.Choices')!;
    const ring = parseFloat(getComputedStyle(frame).getPropertyValue('--focus-width'));
    // Match the frame's focus reveal: reserve the outward ring and round the scroll
    // away from the covered edge so a fractional pixel cannot stay behind the band.
    function revealChoice(node: HTMLElement) {
      const pane = paneOf(node);
      const box = rect(node);
      const top = rect(pane).top + pane.clientTop;
      const start = box.top - ring - top;
      const end = box.bottom + ring - (top + pane.clientHeight);
      if (start < 0 || box.height + 2 * ring >= pane.clientHeight) pane.scrollTop += Math.floor(start);
      else if (end > 0) pane.scrollTop += Math.ceil(end);
    }
    // DEC-32 allows a long stack to scroll. Every individual answer must still fit and be hittable.
    const tall = rect(group).height + 2 * ring > paneOf(group).clientHeight;
    if (!tall) revealChoice(group);
    async function checkChoice(choice: HTMLElement, index: number) {
      if (tall) revealChoice(choice);
      const label = 'choice ' + choice.dataset.option;
      box(choice, label);
      const badge = choice.querySelector<HTMLElement>('.Choice__badge');
      const text = choice.querySelector<HTMLElement>('.Choice__text');
      if (!badge || !text || badge.textContent !== choice.dataset.option) { errors.push(label + ' badge/text'); return; }
      box(badge, label + ' badge');
      box(text, label + ' text');
      const b = rect(choice), letter = rect(badge), body = rect(text);
      if (letter.top < b.top || letter.bottom > b.bottom || letter.left < b.left || letter.right > b.right)
        errors.push(label + ' badge outside radio');
      if (invisibleText(getComputedStyle(badge))) errors.push(label + ' badge not painted');
      if ((index && b.top < rect(choices[index - 1]).bottom) || letter.right > body.left || body.right > b.right ||
          body.bottom > b.bottom || body.top < b.top) errors.push(label + ' overlap or incorrect visual order');

      // Intersection includes clipping between the radio and viewport. Hit tests also catch covering elements.
      const full = await new Promise<boolean>(resolve => {
        const observer = new IntersectionObserver(([entry]) => {
          observer.disconnect();
          resolve(entry.intersectionRatio === 1);
        });
        observer.observe(choice);
      });
      const x = b.left + b.width / 2, y = b.top + b.height / 2;
      const hits = (x: number, y: number) => choice.contains(document.elementFromPoint(x, y));
      if (!full || !hits(x, y) || !hits(b.left + 1, y) || !hits(b.right - 1, y) || !hits(x, b.top + 1) || !hits(x, b.bottom - 1))
        errors.push(label + ' clipped or obscured');
    }
    // Finish observing each tall-stack answer before scrolling it away.
    if (tall) {
      for (const [index, choice] of choices.entries()) await checkChoice(choice, index);
    } else await Promise.all(choices.map(checkChoice));
  }
  return errors;
}
