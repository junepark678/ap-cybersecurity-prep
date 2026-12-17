import { cp, mkdir, readdir } from 'node:fs/promises';
import { resolve } from 'node:path';

const root = resolve('..');
const out = resolve('src/content/generated');
await mkdir(out, { recursive: true });
for (const name of await readdir(resolve(root, 'schemas'))) {
  if (name.endsWith('.schema.json')) await cp(resolve(root, 'schemas', name), resolve(out, name));
}
