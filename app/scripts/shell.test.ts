import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { expect, it } from 'vitest';
import { text } from '../src/text/catalogue';
import { shellHtml } from './shell-html.ts';

it('checks the checkout policy against the native config and starts with the catalogue alone', () => {
  const html = shellHtml(process.cwd());
  expect(html).toContain(`<title>${text.windowTitle}</title>`);
  expect([...html.matchAll(/<script[^>]*src="([^"]+)"/g)].map(hit => hit[1]))
    .toEqual(['exams/catalog.js', 'app.js']);
});

it('accepts a matching native policy and rejects drift on either side', ({ onTestFinished }) => {
  const dir = mkdtempSync(join(tmpdir(), 'shell-'));
  onTestFinished(() => rmSync(dir, { recursive: true, force: true }));
  const template = readFileSync('index.html', 'utf8');
  const html = join(dir, 'index.html');
  writeFileSync(html, template);
  expect(shellHtml(dir)).toBe(template);

  const native = join(dir, 'src-tauri');
  mkdirSync(join(native, 'target'), { recursive: true });
  expect(shellHtml(dir)).toBe(template);
  writeFileSync(join(native, 'Cargo.toml'), '');
  expect(() => shellHtml(dir)).toThrow(/tauri\.conf\.json/);

  const config = join(native, 'tauri.conf.json');
  const setPolicy = (csp?: string) => writeFileSync(config, JSON.stringify({ app: { security: { csp } } }));
  const policy = template.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/)![1];
  writeFileSync(config, '{');
  expect(() => shellHtml(dir)).toThrow(SyntaxError);
  writeFileSync(config, '{"app": {}, "app": {}}');
  expect(() => shellHtml(dir)).toThrow(/Duplicate key/);
  setPolicy();
  expect(() => shellHtml(dir)).toThrow(/app\.security\.csp/);
  setPolicy(policy + ' ');
  expect(() => shellHtml(dir)).toThrow(/app\.security\.csp/);
  setPolicy(policy);
  expect(shellHtml(dir)).toBe(template);
  writeFileSync(html, template.replace("connect-src 'none'", "connect-src 'self'"));
  expect(() => shellHtml(dir)).toThrow(/app\.security\.csp/);
  writeFileSync(html, template.replace('Content-Security-Policy', 'other'));
  expect(() => shellHtml(dir)).toThrow(/Content-Security-Policy/);
});
