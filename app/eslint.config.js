import tsParser from '@typescript-eslint/parser';
import noLiteralJsxText from './eslint-rules/no-literal-jsx-text.js';
import noHtmlSinks from './eslint-rules/no-html-sinks.js';
import moduleBoundaries from './eslint-rules/module-boundaries.js';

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
    'no-restricted-syntax': ['error',
      {
        selector: 'Identifier[name=/^__TAURI/], JSXIdentifier[name=/^__TAURI/], Literal[value=/^__TAURI/], TemplateElement[value.cooked=/^__TAURI/]',
        message: 'Browser code must not reference Tauri globals.'
      },
      { selector: 'ImportExpression', message: 'The offline browser bundle must use static imports.' },
      { selector: 'CallExpression[callee.name="require"], TSImportEqualsDeclaration', message: 'Use static ES imports.' }
    ]
  }
}];
