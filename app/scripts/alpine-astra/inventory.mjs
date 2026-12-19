import { docTexts } from './documents.mjs';
import { readFileSync as read, writeFileSync, existsSync, cpSync } from 'node:fs';
import { parseExpression } from '../native-inventory-licence.mjs';

const root = '/w/Practice.AppDir';
const files = new Set(read('/w/files', 'utf8').trim().split('\n'));
const records = [];
for (const block of read('/lib/apk/db/installed', 'utf8').split('\n\n')) {
  let folder, included = false;
  const fields = {};
  for (const line of block.split('\n')) {
    const value = line.slice(2);
    if (line.startsWith('F:')) folder = value;
    if (line.startsWith('R:') && files.delete('/' + folder + '/' + value)) included = true;
    fields[line[0]] = value;
  }
  if (!included) continue;
  const { P:name, V:version, o:origin, L:license, c:commit } = fields;
  const texts = docTexts(origin, version, root);
  for (const key of new Set([name, origin])) {
    const path = '/usr/share/licenses/' + key;
    if (existsSync(path)) {
      cpSync(path,root + path,{recursive:true});
      texts.push(path);
    }
  }
  try { parseExpression(license); } catch (e) { console.log(name, license, e.message); }
  records.push({name,version,origin,license,commit,texts});
}
if (files.size) throw Error('missing apk owners ' + [...files]);
console.log('packages', records.length, 'with texts',records.filter(r=>r.texts.length).length);
writeFileSync(root + '/alpine.json',JSON.stringify(records,null,2) + '\n');
