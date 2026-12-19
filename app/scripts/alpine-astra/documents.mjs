// The cache holds only -doc archives fetched against the frozen signed indexes.
import { execFileSync } from 'node:child_process';
import { mkdirSync, readdirSync, writeFileSync } from 'node:fs';

const archives = readdirSync('/w/doc-apks');
export function docTexts(origin, version, root) {
  const file = origin + '-doc-' + version + '.apk';
  if (!archives.includes(file)) return [];
  const path = '/w/doc-apks/' + file;
  const names = execFileSync('tar',['-tzf',path],{encoding:'utf8'}).split('\n');
  const texts = [];
  for (const name of names) {
    if (!/^usr\/share\/(licenses\/[^/]+\/[^/]+|doc\/[^/]+\/(copying|licen[cs]e|copyright)[^/]*)$/i.test(name)) continue;
    const bytes = execFileSync('tar',['-xOzf',path,name]);
    if (!bytes.length) continue;
    const folder = '/usr/share/licenses/' + origin + '/';
    mkdirSync(root + folder,{recursive:true});
    const dest = folder + name.split('/').at(-1);
    writeFileSync(root + dest,bytes);
    texts.push(dest);
  }
  return [...new Set(texts)];
}
