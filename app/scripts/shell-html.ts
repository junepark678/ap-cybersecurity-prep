import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { findDuplicateKey } from '../src/content/strict-json.ts';

// Only generated directories can remain after switching back to a browser-only checkout.
function hasNativeSource(dir: string): boolean {
  try {
    return readdirSync(dir).some(name => !['target', 'gen', 'icons'].includes(name));
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === 'ENOENT') return false;
    throw error;
  }
}

// The static template is also read directly by the desktop config check. Validate the
// exact HTML we emit, without needing a prior build or racing the CI build in dist/.
export function shellHtml(appDir: string): string {
  const html = readFileSync(join(appDir, 'index.html'), 'utf8');
  const policy = /<head>\s*<meta charset="utf-8">\s*<meta http-equiv="Content-Security-Policy" content="([^"]+)">/i.exec(html)?.[1];
  if (!policy?.trim() || html.match(/Content-Security-Policy/gi)?.length !== 1)
    throw new Error('index.html must have one Content-Security-Policy meta immediately after charset');

  const nativeDir = join(appDir, 'src-tauri');
  if (hasNativeSource(nativeDir)) {
    const config = readFileSync(join(nativeDir, 'tauri.conf.json'), 'utf8');
    if (findDuplicateKey(config)) throw new Error('Duplicate key in tauri.conf.json');
    if (JSON.parse(config)?.app?.security?.csp !== policy)
      throw new Error('tauri.conf.json app.security.csp must equal the index.html policy');
  }
  return html;
}
