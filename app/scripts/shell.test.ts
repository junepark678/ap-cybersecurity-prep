import { readFileSync } from 'node:fs';
import { ESLint } from 'eslint';
import { expect, it } from 'vitest';
import { text } from '../src/text/catalogue';

it('starts with the catalogue alone and the correct native window title', () => {
  const html = readFileSync('index.html', 'utf8');
  expect(html).toContain(`<title>${text.windowTitle}</title>`);
  expect([...html.matchAll(/<script[^>]*src="([^"]+)"/g)].map(hit => hit[1]))
    .toEqual(['exams/catalog.js', 'app.js']);
  expect(html.indexOf('Content-Security-Policy')).toBeGreaterThan(0);
  expect(html.indexOf('Content-Security-Policy')).toBeLessThan(html.indexOf('<link'));
});

it('rejects literal component text but permits catalogue strings and numbers', async () => {
  const lint = new ESLint();
  const [result] = await lint.lintText(
    '<main><p>Seeded words</p><p>{text.heading}</p><p>123</p></main>',
    { filePath: 'src/seed.tsx' }
  );
  expect(result.messages.map(message => message.ruleId)).toEqual(['local/no-literal-jsx-text']);
});
