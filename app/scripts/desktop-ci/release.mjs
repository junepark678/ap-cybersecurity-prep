import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { text, t } from '../../src/text/catalogue.ts';

// #96 will replace this empty catalogue and the corresponding launch expectation
// together. A missing registration also renders an alert, but lacks the detail.
export const catalogue = { schema_version: 1, exams: [] };
export const expected = [text.heading, text.loadError, t('catalogueInvalid', { path: 'exams', reason: text.reasonSize })];

export function checkCatalogue(source) {
  const encoded = source.match(/\br\.catalog=JSON\.parse\((".*")\);/)?.[1];
  assert.ok(encoded, 'missing release catalogue registration');
  assert.deepEqual(JSON.parse(JSON.parse(encoded)), catalogue, 'expected the empty pre-#96 catalogue');
}

export function checkPage(page, platform) {
  assert.equal(page.title, text.windowTitle);
  assert.equal(page.origin, platform === 'win32' ? 'https://tauri.localhost' : 'tauri://localhost');
  assert.deepEqual(page.catalogue, catalogue);
  assert.equal(page.items, 0);
  assert.deepEqual(page.lines, expected, 'wrong or missing visible release content');
}

// WebDriver executes this in the installed app. Nothing is injected at build time.
function readPage() {
  const main = document.querySelector('main');
  return {
    title: document.title, origin: self.origin, catalogue: self.APCY_DATA?.catalog,
    items: document.querySelectorAll('.ExamList li').length,
    lines: main?.innerText.split(/\n+/).map(line => line.trim()).filter(Boolean) ?? [],
  };
}

export async function launch(application, format, evidence) {
  const { startDriver } = await import('../../desktop-smoke/driver.mjs');
  const { which } = await import('../../desktop-smoke/harness.mjs');
  const { createProfile, RELEASE_IDENTIFIER } = await import('../../desktop-smoke/profile.mjs');
  const linux = process.platform === 'linux';
  const nativeDriver = await which(linux ? 'WebKitWebDriver' : 'msedgedriver');
  assert.ok(nativeDriver, 'native webview driver missing');
  const profile = linux ? createProfile({
    identifier: RELEASE_IDENTIFIER, token: randomUUID(), requireDev: false,
  }) : null;
  const env = profile?.env ?? process.env;
  if (!linux) {
    assert.ok(!existsSync(join(env.LOCALAPPDATA, RELEASE_IDENTIFIER)), 'refusing an existing release profile');
  }
  let driver;
  try {
    driver = await startDriver({
      driverBin: 'tauri-driver', nativeDriver,
      env, logDir: evidence, label: format + '-driver',
    });
    const { client } = driver;
    await client.newSession({ browserName: 'wry', 'tauri:options': { application } });
    const deadline = Date.now() + 15_000;
    let page;
    do {
      page = await client.execute('return (' + readPage.toString() + ')()');
      if (page.lines.length >= expected.length) break;
      await delay(200);
    } while (Date.now() < deadline);
    writeFileSync(join(evidence, format + '-window.png'), await client.screenshot());
    writeFileSync(join(evidence, format + '-page.json'), JSON.stringify(page, null, 2) + '\n');
    checkPage(page, process.platform);
    await client.deleteSession();
  } finally {
    await driver?.stop();
    profile?.cleanup();
  }
}

export function checkPackedNotices(combined, rust, installed) {
  assert.ok(rust.trim() && combined.endsWith(rust), 'Rust notices missing from release content');
  assert.ok(readFileSync(installed).equals(Buffer.from(combined)), 'installed licence notices differ');
}
