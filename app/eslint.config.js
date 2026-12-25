import tsParser from '@typescript-eslint/parser';
import noLiteralJsxText from './eslint-rules/no-literal-jsx-text.js';
import noHtmlSinks from './eslint-rules/no-html-sinks.js';
import moduleBoundaries from './eslint-rules/module-boundaries.js';

const restrictedSyntax = [
  {
    selector: 'Identifier[name=/^__TAURI/], JSXIdentifier[name=/^__TAURI/], Literal[value=/^__TAURI/], TemplateElement[value.cooked=/^__TAURI/]',
    message: 'Browser code must not reference Tauri globals.'
  },
  { selector: 'ImportExpression', message: 'The offline browser bundle must use static imports.' },
  { selector: 'CallExpression[callee.name="require"], TSImportEqualsDeclaration', message: 'Use static ES imports.' }
];

export default [{
  files: ['src/**/*.{js,jsx,mjs,cjs,ts,tsx,mts,cts}'],
  languageOptions: { parser: tsParser, parserOptions: { ecmaFeatures: { jsx: true } } },
  plugins: { local: { rules: {
    'no-literal-jsx-text': noLiteralJsxText,
    'no-html-sinks': noHtmlSinks,
    'module-boundaries': moduleBoundaries
  } } },
  rules: {
    'local/no-literal-jsx-text': 'error',
    'local/no-html-sinks': 'error',
    'local/module-boundaries': 'error',
    'no-restricted-imports': ['error', { patterns: ['@tauri-apps/*', 'preact/compat'] }],
    'no-restricted-syntax': ['error', ...restrictedSyntax]
  }
}, {
  // The native bridge is the one place that may call Tauri, and only through its core module (ADR 0010 section 3.10).
  files: ['src/native/**/*.{js,jsx,mjs,cjs,ts,tsx,mts,cts}'],
  rules: {
    'no-restricted-imports': ['error', { patterns: [{ regex: '^@tauri-apps/(?!api/core$)' }, { regex: '^preact/compat(?:/|$)' }] }]
  }
}, {
  // The engine and its contracts are UI-free and clock-injected (ADR 0001 sections 6 and 12):
  // no browser globals, no wall clock and no randomness of their own.
  files: ['src/{engine,contracts}/**/*.{js,jsx,mjs,cjs,ts,tsx,mts,cts}'],
  ignores: ['**/*.test.ts'],
  rules: {
    'no-restricted-globals': ['error', ...[
      'window', 'document', 'navigator', 'location', 'history', 'self', 'globalThis', 'localStorage', 'sessionStorage',
      'indexedDB', 'fetch', 'XMLHttpRequest', 'crypto', 'performance', 'setTimeout', 'setInterval', 'clearTimeout',
      'clearInterval', 'requestAnimationFrame', 'queueMicrotask', 'addEventListener', 'Date', 'Animation',
      'HTMLElement', 'Element', 'Node', 'MutationObserver', 'WebSocket', 'Worker', 'BroadcastChannel'
    ].map(name => ({ name, message: 'The engine reads time from its injected clock and touches no browser API.' }))],
    'no-restricted-properties': ['error', { object: 'Math', property: 'random', message: 'Ids come from the injected newId().' }]
  }
}, {
  // The learner model and the grader give the same result on every engine, in every locale and at any time (ADR 0010
  // sections 2.4 and 3.8): no rounding that may differ, no locale and no clock of their own.
  files: ['src/trainer/{model,grade,explain}.ts'],
  rules: {
    'no-restricted-globals': ['error', 'Date', 'Intl', 'performance', 'globalThis', 'window', 'self'],
    'no-restricted-properties': ['error',
      ...['exp', 'expm1', 'log', 'log2', 'log10', 'log1p', 'pow', 'random'].map(property => ({ object: 'Math', property })),
      ...['localeCompare', 'toLocaleString', 'toLocaleDateString', 'toLocaleTimeString', 'toLocaleLowerCase',
        'toLocaleUpperCase'].map(property => ({ property }))
    ],
    'no-restricted-syntax': ['error', ...restrictedSyntax,
      { selector: 'BinaryExpression[operator="**"], AssignmentExpression[operator="**="]', message: 'As Math.pow.' }
    ]
  }
}];
