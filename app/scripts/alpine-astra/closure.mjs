// Resolve ELF SONAMEs from the locked Alpine builder. Do not execute inputs.
import { execFileSync } from 'node:child_process';
import { appendFileSync, copyFileSync, existsSync, readFileSync, realpathSync } from 'node:fs';
import { checkDependency } from '../check-no-python-files.mjs';

const root = '/w/Practice.AppDir';
const queue = new Set([root + '/usr/bin/practice-exam',
  ...readFileSync('/w/files','utf8').split('\n').filter(x=>x.startsWith('/usr/lib'))]);
const names = new Set();
function include(name) {
  if (names.has(name)) return;
  checkDependency(name);
  if (!/^[A-Za-z0-9_.+-]+$/.test(name)) throw Error(name);
  const file = ['/lib/', '/usr/lib/', '/usr/lib/libproxy/'].map(dir=>dir+name).find(existsSync);
  if (!file) throw Error('missing '+name);
  names.add(name);
  copyFileSync(file, root+'/usr/lib/'+name);
  appendFileSync('/w/files',realpathSync(file)+'\n');
  queue.add(realpathSync(file));
}
include('ld-musl-x86_64.so.1');
names.add('libc.musl-x86_64.so.1'); // provided by the running loader
for (const file of queue) {
  const dynamic = execFileSync('readelf',['-Wd',file],{encoding:'utf8'});
  for (const m of dynamic.matchAll(/\(NEEDED\).*?\[([^\]]+)\]/g)) include(m[1]);
}
console.log('ELF names',names.size);
