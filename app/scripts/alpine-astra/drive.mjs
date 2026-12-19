// WebDriver attaches from a separate network-isolated Podman container.
// The OS key, native window and close are X11 events outside the page.
import { execFileSync, spawn } from 'node:child_process';
import { writeFileSync, readFileSync, readdirSync, existsSync } from 'node:fs';
import { setTimeout as sleep } from 'node:timers/promises';
import { randomUUID } from 'node:crypto';
import assert from 'node:assert/strict';
import { contentStats, decodePng } from '/png.mjs';

const touch = name => writeFileSync('/out/' + name, '');
const os = (...args) => execFileSync('xdotool',args,{encoding:'utf8',stdio:['ignore','pipe','ignore']}).trim();
const token = randomUUID();
async function waitFor(fn) {
  const start = Date.now();
  let error;
  while (Date.now() - start < 25000) {
    try { const value = await fn(); if (value) return value; } catch (e) { error = e; }
    await sleep(80);
  }
  throw error ?? Error('timeout ' + fn);
}
async function request(path, body) {
  const res = await fetch('http://127.0.0.1:4444/' + path, {
    method: body ? 'POST' : 'GET', body: body && JSON.stringify(body),
    headers: { 'Content-Type':'application/json' }, signal: AbortSignal.timeout(8000),
  });
  const { value } = await res.json();
  if (!res.ok) throw Error(JSON.stringify(value));
  return value;
}
for (const n of [1,2]) {
  const start = Date.now();
  touch('go' + n);
  const win = await waitFor(()=>os('search','--onlyvisible','--name','^Practice Exam$'));
  assert.equal(os('getwindowname',win),'Practice Exam');
  const mapped = Date.now()-start;
  const driver = spawn('WebKitWebDriver-4.1',['--target=127.0.0.1:9222','-p','4444'],{stdio:'inherit'});
  try {
    await waitFor(()=>request('status'));
    const {sessionId, capabilities} = await waitFor(()=>request('session',{capabilities:{alwaysMatch:{}}}));
    const session = 'session/' + sessionId + '/';
    const run = (script,...args) => request(session+'execute/sync',{script,args});
    const info = await waitFor(()=>run(`return document.querySelector('main') && document.body.innerText && {
      title: document.title, origin: self.origin, text: document.body.innerText, previous: localStorage.getItem('astra'),
      secure: isSecureContext, fonts: [...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family)
    }`));
    assert.equal(info.title,'Practice Exam');
    assert.equal(info.origin,'tauri://localhost');
    assert.equal(info.secure,true);
    assert.match(info.text,/Available practice exams/);
    assert.match(info.text,/catalogue is invalid at exams/);
    assert.equal(info.previous, n===1 ? null : token);
    const paint = await waitFor(async()=>{
      const png = Buffer.from(await request(session+'screenshot'),'base64');
      const stats = contentStats(decodePng(png));
      writeFileSync('/out/page'+n+'.png',png);
      if (stats.foregroundRatio > 0.001 && stats.colours >= 4) return stats;
    });
    console.log({n, mappedMs:mapped, paintedMs:Date.now()-start, capabilities,info,paint});
    await run(`window.keySeen=null;addEventListener('keydown',e=>window.keySeen=[e.code,e.isTrusted],{capture:true,once:true})`);
    os('windowfocus','--sync',win);
    os('key','a');
    const key = await waitFor(()=>run('return window.keySeen'));
    assert.deepEqual(key,['KeyA',true]);
    if (n===1) {
      await run(`localStorage.setItem('astra',arguments[0]);
        const a=document.createElement('a');
        a.href=URL.createObjectURL(new Blob([JSON.stringify({token:arguments[0]})],{type:'application/json'}))+'#attempt-export';
        a.download='ignored.json';document.body.append(a);a.click();a.remove()`,token);
      await sleep(1500);
    }
    touch('maps'+n);
    await waitFor(()=>existsSync('/out/mapped'+n));
    const dir='/out/Downloads'+n;
    const files=readdirSync(dir);
    assert.equal(files.length,1);
    assert.match(files[0],/^practice-attempt-\d{8}-\d{6}(-\d+)?\.json$/);
    assert.deepEqual(JSON.parse(readFileSync(dir+'/'+files[0],'utf8')),{token});
    const maps=readdirSync('/out').filter(f=>f.startsWith('maps-'+n+'-')).map(f=>readFileSync('/out/'+f,'utf8'));
    for (const pattern of ['practice-exam','WebKitWebProcess.bin','WebKitNetworkProcess.bin','libwebkit2gtkinjectedbundle.so']) {
      assert(maps.some(m=>m.includes('/'+pattern)),pattern);
    }
    for (const m of maps) {
      assert(m.includes('/ld-musl-x86_64.so.1') && m.includes('/redirect.so'));
      for (const row of m.split('\n')) if (/ r.x. .*\//.test(row)) assert(row.includes('/tmp/appimage_extracted_'),row);
    }
    console.log({key,token,files,processes:maps.length});
    execFileSync('/tmp/close',[win]);
    await waitFor(()=>existsSync('/out/closed'+n));
    console.log('clean exit',n);
  } finally {
    driver.kill('SIGKILL');
    await sleep(200);
  }
}
