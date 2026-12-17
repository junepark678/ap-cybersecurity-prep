import { describe, expect, it } from 'vitest';
import { Linter } from 'eslint';
import tsParser from '@typescript-eslint/parser';
// @ts-expect-error The ESLint rule is plain Node JavaScript shared with eslint.config.js.
import noLiteralJsxText from '../../eslint-rules/no-literal-jsx-text.js';

describe('text catalogue lint rule', () => {
  it('rejects a seeded visible string literal in component markup', () => {
    const linter = new Linter();
    const messages = linter.verify('const View = () => <p>Seeded literal</p>;', {
      languageOptions: { parser: tsParser, parserOptions: { ecmaFeatures: { jsx: true } } },
      plugins: { local: { rules: { 'no-literal-jsx-text': noLiteralJsxText } } },
      rules: { 'local/no-literal-jsx-text': 'error' }
    });
    expect(messages.some((message) => message.message.includes('text catalogue'))).toBe(true);
  });

  const lint = (code: string) => new Linter().verify(code, {
    languageOptions: { parser: tsParser, parserOptions: { ecmaFeatures: { jsx: true } } },
    plugins: { local: { rules: { 'no-literal-jsx-text': noLiteralJsxText } } },
    rules: { 'local/no-literal-jsx-text': 'error' }
  });

  it('accepts enumerated primitive props and ARIA states, which are never shown', () => {
    expect(lint('const V = () => <Pill variant="primary" size="nav" icon="close" state="hover" aria-expanded="false" aria-haspopup="menu" />;')).toEqual([]);
  });

  it('still rejects words in spoken ARIA attributes and other props', () => {
    expect(lint('const V = () => <button aria-brailleroledescription="Plain words" />;')).toHaveLength(1);
    expect(lint('const V = () => <button aria-label="Close panel" />;')).toHaveLength(1);
    expect(lint('const V = () => <Pill title="Seeded" label={"Seeded"} />;')).toHaveLength(2);
  });
});
