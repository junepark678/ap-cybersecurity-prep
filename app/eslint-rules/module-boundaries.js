import { relative, resolve, dirname, sep } from 'node:path';

const src = resolve(import.meta.dirname, '../src');
const localPath = file => relative(src, file).split(sep).join('/').replace(/\.[cm]?[jt]sx?$/, '');

// ADR 0001 §12. Same-module imports are implicit. Screens and the two
// type-only edges need finer checks than a pattern on the raw import string.
const allowed = {
  contracts: [],
  engine: ['contracts'],
  content: ['contracts'],
  storage: [],
  render: ['content', 'text'],
  annotations: [],
  editor: ['contracts'],
  components: ['text', 'styles', 'assets'],
  screens: ['contracts', 'engine', 'content', 'storage', 'render', 'annotations', 'editor', 'components', 'text', 'styles', 'assets'],
  // The graph panel (calculator/plot) draws its words from the text catalogue; the evaluator core imports nothing.
  calculator: ['text'],
  // ADR 0010 section 3.10: the Trainer's model, its sync and the native bridge. trainer has two finer edges below.
  trainer: ['contracts'],
  sync: ['trainer', 'native'],
  native: [],
  text: [],
  styles: [],
  assets: []
};

// ADR 0004 section 1: the calculator core (src/calculator/) is pure TypeScript and imports nothing of ours outside
// itself; its workspace (src/calculator/ui/) draws with the shared primitives and the text catalogue. The core
// never imports the workspace. The graph panel (src/calculator/plot/, #348) draws with Preact and the text catalogue
// too. Restrict the workspace allowances to the panel and its legend formatter.
const CALCULATOR_UI = ['components', 'text', 'styles', 'assets'];
const calculatorUi = path => path.startsWith('calculator/ui/') || path.startsWith('calculator/field/') || path.startsWith('calculator/graph/')
  || ['calculator/plot/GraphPanel', 'calculator/plot/facts'].includes(path);
// The Trainer's screens reach the model, never the exam engine, storage or content.
const TRAINER_SCREENS = ['trainer', 'components', 'render', 'text', 'styles', 'assets'];
const calculatorPanelTest = path => /^calculator\/plot\/GraphPanel(?:\.points|\.relations)?\.test$/.test(path);

function permits(from, to, typeOnly) {
  const [source, screen] = from.split('/');
  const [target, otherScreen, ...rest] = to.split('/');
  // Tests use Node helpers outside src and can consume shared testing fixtures.
  if (target === '..' || target === 'testing') return from.endsWith('.test') || (source === 'testing' && target === 'testing');
  if (source === 'calculator') {
    if (target === 'calculator') return calculatorUi(from) || otherScreen !== 'ui';
    return ((calculatorUi(from) || calculatorPanelTest(from)) && CALCULATOR_UI.includes(target))
      || (screen === 'plot' && ['calculator/plot/points-text', 'calculator/plot/relation-text', 'calculator/plot/curve-text',
        'calculator/plot/fit-curve', 'calculator/plot/sweep.test'].includes(from) && target === 'text');
  }
  if (source === 'screens' && target === 'screens') return screen === otherScreen;
  if (source === 'screens' && screen === 'trainer') return TRAINER_SCREENS.includes(target);
  // The log takes a PrivateStore and checks each record it reads or writes, so the Trainer may use the bridge's types
  // module, which calls nothing, and the generated validators. Everything else generated is for its types only.
  if (source === 'trainer' && ['native/types', 'content/generated/validators'].includes(to)) return true;
  if (source === 'trainer' && to.startsWith('content/generated/')) return typeOnly;
  if (source === target) return true;
  if (source === 'shell' && target === 'screens') return !rest.length || rest.join('/') === 'index';
  if (source === 'screens' && target === 'shell') return to === 'shell/hooks' || to.startsWith('shell/hooks/');
  if (source === 'storage' && target === 'engine') return typeOnly;
  if (source === 'engine' && target === 'content') return typeOnly && to === 'content/types';
  if (source === 'annotations' && target === 'render') return to === 'render/dom-contract';
  // The loader reports validation failures through the text catalogue.
  if (to === 'text/catalogue' && ['content/loader', 'content/semantic', 'content/exam-catalogue'].includes(from)) return true;
  // So does the check of a dropped pack, whose refusals are read under the Trainer's Settings.
  if (from === 'content/dropped-pack' && ['text/trainer', 'text/trainer-packs'].includes(to)) return true;
  if (['main', 'main-trainer', 'gallery', 'shell', 'testing'].includes(source)) return true;
  return Object.hasOwn(allowed, source) && allowed[source].includes(target);
}

export default {
  meta: {
    type: 'problem', schema: [],
    messages: { boundary: '{{from}} may not import from {{specifier}} (ADR 0001 §12, ADR 0010 §3.10).' }
  },
  create(context) {
    const from = localPath(context.filename);
    const source = from.split('/')[0];
    function check(node) {
      const specifier = node.source?.value;
      if (!specifier) return;
      const typeOnly = node.type === 'TSImportType' || node.importKind === 'type' || node.exportKind === 'type' ||
        (node.specifiers?.length && node.specifiers.every(s => s.importKind === 'type' || s.exportKind === 'type'));
      let forbidden = false;
      if (specifier.startsWith('.') || specifier.startsWith('/')) {
        const to = localPath(resolve(dirname(context.filename), specifier));
        forbidden = !permits(from, to, typeOnly);
      } else if (node.type === 'TSImportType' && /^(?:@tauri-apps\/|preact\/compat\b)/.test(specifier)) {
        // Core no-restricted-imports sees declarations, but not inline import types.
        forbidden = !(source === 'native' && specifier === '@tauri-apps/api/core');
      } else if (/^prosemirror-/.test(specifier)) {
        forbidden = source !== 'editor';
      } else if (/^preact(?:\/|$)/.test(specifier)) {
        forbidden = ['engine', 'annotations', 'trainer', 'sync', 'native'].includes(source) || (source === 'calculator' && !calculatorUi(from) && !calculatorPanelTest(from));
      }
      if (forbidden) context.report({ node, messageId: 'boundary', data: { from, specifier } });
    }
    return { ImportDeclaration: check, ExportNamedDeclaration: check, ExportAllDeclaration: check, TSImportType: check };
  }
};
