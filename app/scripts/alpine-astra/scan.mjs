import assert from 'node:assert/strict';
import { readFileSync as read, writeFileSync } from 'node:fs';
import { compareTrees, inspectNative } from '../native-scan.mjs';
import { checkDependency } from '../check-no-python-files.mjs';

const installed='/w/extracted/squashfs-root';
const report=await inspectNative({native:'src-tauri/target/release/practice-exam',
  bundle:'/w/Practice.AppImage', installed});
compareTrees(report.payload,report.installed);
for (const { name,origin } of JSON.parse(read(installed+'/alpine.json'))) {
  checkDependency(name);
  checkDependency(origin);
}
assert(read('dist/THIRD-PARTY-LICENSES.txt').equals(read(installed+'/THIRD-PARTY-LICENSES.txt')));
writeFileSync('/w/inspection.json',JSON.stringify(report,null,2));
console.log('native inspection only',report.bundle,Object.keys(report.payload).length,'paths',
  Object.keys(report.binaries).length,'binary records');
