// The scopes of an exam package as the content-block gallery lists them (#77, development only).
import { annotationScope } from '../annotations';
import type { ContentBlock, ExamAnswers, ExamQuestions } from '../content/types';
import type { BlocksVariant } from '../render';
import { bt } from '../text/block-gallery';

export interface GalleryScope { id: string; label: string; blocks: ContentBlock[]; variant: BlocksVariant; annotationKey?: string }

const blocks = (list: unknown) => list as ContentBlock[];

/** Every block list of a package, in reading order, then the answers' explanations and model responses. */
export function examScopes(exam: string, questions: ExamQuestions, answers?: ExamAnswers): GalleryScope[] {
  const scopes: GalleryScope[] = [];
  const add = (id: string, label: string, list: unknown, annotationKey?: string, variant: BlocksVariant = 'stem') => scopes.push({ id: `${exam}--${id}`, label, blocks: blocks(list), variant, annotationKey });
  add('s1-directions', bt('scopeDirections1'), questions.section1.directions, undefined, 'directions');
  for (const stimulus of questions.section1.stimuli) add(`stimulus-${stimulus.id}`, bt('scopeStimulus', { id: stimulus.id, title: stimulus.title }), stimulus.blocks, annotationScope.stimulus(stimulus.id));
  for (const question of questions.section1.questions) {
    const number = question.number;
    const inline = question.stimulus as { blocks?: unknown } | null;
    if (inline && Array.isArray(inline.blocks)) add(`q${number}-stimulus`, bt('scopeInlineStimulus', { number }), inline.blocks, annotationScope.inlineStimulus(number));
    add(`q${number}-stem`, bt('scopeStem', { number }), question.stem, annotationScope.stem(number));
    for (const [letter, option] of Object.entries(question.options)) add(`q${number}-option-${letter}`, bt('scopeOption', { number, letter }), option, annotationScope.choice(number, letter));
  }
  add('s2-directions', bt('scopeDirections2'), questions.section2.directions, undefined, 'directions');
  for (const source of questions.section2.sources) add(`source-${source.id}`, bt('scopeSource', { id: source.id, title: source.title }), source.blocks, annotationScope.source(source.id));
  const partName = (part: { part: string; sub: string | null }) => `${part.part}${part.sub ? `(${part.sub})` : ''}`;
  const partId = (part: { part: string; sub: string | null }) => `${part.part}${part.sub ? `-${part.sub}` : ''}`;
  for (const part of questions.section2.parts) add(`part-${partId(part)}-prompt`, bt('scopePrompt', { part: partName(part) }), part.prompt, annotationScope.prompt(part.part, part.sub));
  if (answers) {
    for (const entry of answers.explanations) add(`q${entry.number}-explanation`, bt('scopeExplanation', { number: entry.number }), entry.explanation);
    for (const part of answers.scoring.parts) add(`part-${partId(part)}-model`, bt('scopeModel', { part: partName(part) }), part.model_response);
  }
  return scopes;
}

/**
 * Content that would run if any of it were ever treated as markup: each would set `__apcySentinel`, which the
 * browser tests read. The renderer must show all of it as literal text.
 */
const PAYLOADS = [
  '<script>window.__apcySentinel = "script"</script>',
  '<img src="x" onerror="window.__apcySentinel = \'img\'">',
  '<svg onload="window.__apcySentinel = \'svg\'"><circle r="4"/></svg>',
  '<a href="javascript:window.__apcySentinel=\'link\'">a link</a> <b>not bold</b> &lt;escaped&gt; &amp;',
  '<iframe src="javascript:parent.__apcySentinel=1"></iframe> <style>body{display:none}</style> ${template} {{mustache}} <!-- comment -->',
];

export function hostileScopes(): GalleryScope[] {
  const [script, img, svg, link, frame] = PAYLOADS;
  const samples: ContentBlock[][] = [
    [{ type: 'paragraph', text: [script, { em: img }, ' ', { code: svg }] }, { type: 'list', style: 'ordered', items: [link, frame] }],
    [{ type: 'code', variant: 'terminal', lang: 'html', text: PAYLOADS.join('\n') }, { type: 'log', caption: img, rows: [{ n: 1, text: script }, { n: 2, text: frame }] }],
    [{ type: 'table', caption: link, columns: [script, img], rows: [[svg, frame]], row_numbers: true }],
    [{ type: 'figure', src: 'figures/fx-flow.svg', alt: img, caption: script }, { type: 'figure', src: 'javascript:window.__apcySentinel=1', alt: svg }],
    [{ type: 'message', headers: [{ name: script, value: img }], body: [{ type: 'paragraph', text: link }] }, { type: 'excerpt', title: frame, body: [{ type: 'code', text: svg }] }],
  ];
  return samples.map((list, index) => ({ id: `hostile--${index + 1}`, label: bt('scopeSample', { number: index + 1 }), blocks: list, variant: 'stem' }));
}
