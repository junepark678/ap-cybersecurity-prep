import tsParser from '@typescript-eslint/parser';
import noLiteralJsxText from './eslint-rules/no-literal-jsx-text.js';

export default [{
  files: ['src/**/*.{ts,tsx}'],
  languageOptions: { parser: tsParser, parserOptions: { ecmaFeatures: { jsx: true } } },
  plugins: { local: { rules: { 'no-literal-jsx-text': noLiteralJsxText } } },
  rules: {
    'local/no-literal-jsx-text': 'error',
    'no-restricted-imports': ['error', { patterns: ['@tauri-apps/*'] }],
    'no-restricted-globals': ['error', { name: '__TAURI__' }, { name: '__TAURI_INTERNALS__' }]
  }
}];
