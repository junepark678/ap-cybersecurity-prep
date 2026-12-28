import { shellHtml } from './shell-html.ts';
import { appVersion } from './app-version.mjs';
import { checkFonts, readManifest } from './fonts.mjs';
import { execFileSync } from 'node:child_process';
import { copyFile, cp, mkdir, readFile, readdir, rm, stat, writeFile } from 'node:fs/promises';
import { runInNewContext } from 'node:vm';
import { basename, dirname, resolve } from 'node:path';
import { build } from 'esbuild';
import { rustStd, writeLicences } from './licences.mjs';
import { catalogueScript, FIXTURE_DISPLAY, FIXTURE_PLANS, planCatalogue, readCompiledPlan, readPlanDisplay } from './plan-catalogue.mjs';
import { buildPaper, CHUNK_CODE, noDesktopCalculator } from './paper-chunk.mjs';
import { bankSizes, FIXTURE_BANK, readBank, RELEASE_PROGRAMS, writeBank } from './trainer-packs.mjs';

export async function buildApp({ release, loadExams, extraFixturePlans = [], compiledPlanDirectories = [], releasePlansRoot, isolatedTestRunner = false, includeFixturePlans = true,
  trainerOnly = false, releaseTrainerRoot, releasePrograms = isolatedTestRunner ? [] : RELEASE_PROGRAMS,
  output = process.env.APCY_BUILD_OUT ?? (trainerOnly ? 'dist-trainer' : 'dist') }) {
  // APCY_BUILD_OUT builds elsewhere (the build tests write a release build to a temporary directory).
  const dist = resolve(output);
  // ADR 0002 section 6: a release build fails before it writes anything unless every type role resolves to a vendored
  // WOFF2 face whose bytes match the manifest. APCY_FONT_MANIFEST names another manifest (the seeded-failure test).
  const fonts = checkFonts(readManifest().manifest, { release });
  for (const problem of fonts.problems) console.warn(`build: font warning: ${problem}`);
  // The Trainer's bank is read and checked before anything is written too. A development build takes the fixture's, or
  // the compiled bank APCY_TRAINER_BANK names. A release takes the compiled bank of the finished programs, and the
  // desktop release none while there is no such program.
  if (release && trainerOnly && !releasePrograms.length)
    throw new Error('a Trainer-only release needs a finished program: RELEASE_PROGRAMS in scripts/trainer-packs.mjs is empty');
  let bank;
  if (!release || trainerOnly || releasePrograms.length) {
    let root = process.env.APCY_TRAINER_BANK ?? FIXTURE_BANK;
    if (release) {
      root = typeof releaseTrainerRoot === 'function' ? releaseTrainerRoot() : releaseTrainerRoot;
      if (!root) throw new Error('this release carries the Trainer and needs a compiled bank');
    }
    bank = await readBank(root, { complete: release, programs: releasePrograms });
    const sizes = bankSizes(bank);
    console.log(`build: Trainer bank ${sizes.packs} packs, ${sizes.raw} bytes, largest pack ${sizes.pack}, index ${sizes.index}, ${sizes.embedded} compressed`);
  }
  // The licences of what an APK holds beside this page, from scripts/android/apk-licences.mjs.
  if (release && trainerOnly && !process.env.APCY_APK_LICENCES) throw new Error('a Trainer-only release goes into an APK and needs the licences of its other parts: APCY_APK_LICENCES');
  if (trainerOnly) return buildTrainer({ release, releasePrograms, bank, fonts, dist });
  if (release) execFileSync(process.execPath, [resolve(import.meta.dirname, 'calculator-qualification-budget.mjs')], {
    cwd: resolve(import.meta.dirname, '..'), stdio: 'inherit',
  });
  const { packages, figures, define } = await loadExams();
  if (release && !isolatedTestRunner) {
    const expected = ['exam-1', 'exam-2', 'exam-3', 'exam-4', 'exam-5'];
    if (packages.map(pack => pack.exam).join('\n') !== expected.join('\n')) throw new Error('release legacy forms must be exactly exam-1 through exam-5 in order');
    if (!releasePlansRoot) throw new Error('release builds require staged versioned plans');
  }
  let productionPlans = [];
  if (releasePlansRoot) {
    if (!release) throw new Error('releasePlansRoot is only valid for release builds');
    const { releasePlans } = await import('./release-plans.mjs');
    // The web release compiles only after the inexpensive asset checks.
    // Desktop packaging supplies a directory compiled outside the container.
    const root = typeof releasePlansRoot === 'function' ? releasePlansRoot() : releasePlansRoot;
    productionPlans = await releasePlans(root);
  }

  await rm(dist, { recursive: true, force: true });
  await mkdir(resolve(dist, 'exams'), { recursive: true });
  const htmlPath = resolve(dist, 'index.html');
  const indexHtml = shellHtml(process.cwd());
  await writeFile(htmlPath, indexHtml);

  define.__APCY_RELEASE__ = JSON.stringify(release);
  define.__APCY_VERSION__ = JSON.stringify(appVersion(release));
  const bundle = bundler(dist, define, release);
  await copyFonts(fonts, dist);
  if (bank) await writeBank(bank, resolve(dist, 'trainer'));

  // The primitive gallery (#73) is a development page: built only without --release.
  if (!release) {
    // The Trainer on its own, over the bank in dist/trainer/ (#526).
    const trainerHtml = await readFile('index-trainer.html', 'utf8');
    await writeFile(resolve(dist, 'gallery-trainer.html'), trainerHtml.replace('"app.css"', '"gallery-trainer.css"').replace('"app.js"', '"gallery-trainer.js"'));
    await bundle('src/main-trainer.tsx', 'gallery-trainer.js');
    // The phone's scratch paper and calculator, which that page fetches when a math question is drawn (#721).
    await buildPaper(dist, define);
    const galleryHtml = await readFile('gallery.html', 'utf8');
    const policy = html => /<meta http-equiv="Content-Security-Policy" content="([^"]+)">/i.exec(html)?.[1];
    if (!policy(galleryHtml) || policy(galleryHtml) !== policy(indexHtml)) throw new Error('gallery.html must carry the same Content-Security-Policy meta as index.html');
    await writeFile(resolve(dist, 'gallery.html'), galleryHtml);
    await bundle('src/gallery.tsx', 'gallery.js');
    // The content-block gallery (#77) draws the fixture exams with the content renderer; development builds only too.
    const blocksHtml = await readFile('gallery-blocks.html', 'utf8');
    if (policy(blocksHtml) !== policy(indexHtml)) throw new Error('gallery-blocks.html must carry the same Content-Security-Policy meta as index.html');
    await writeFile(resolve(dist, 'gallery-blocks.html'), blocksHtml);
    await bundle('src/gallery/blocks.tsx', 'gallery-blocks.js');
    // The response-editor lab (#93): the editor on the real engine and storage adapter, for the browser tests.
    const labHtml = await readFile('gallery-editor.html', 'utf8');
    if (policy(labHtml) !== policy(indexHtml)) throw new Error('gallery-editor.html must carry the same Content-Security-Policy meta as index.html');
    await writeFile(resolve(dist, 'gallery-editor.html'), labHtml);
    await bundle('src/gallery/editor-lab.tsx', 'gallery-editor.js');
    // The surface lab (#716): the new graph alone, at any size and in both looks, for the browser tests and for showing it.
    const surfaceHtml = await readFile('gallery-surface.html', 'utf8');
    if (policy(surfaceHtml) !== policy(indexHtml)) throw new Error('gallery-surface.html must carry the same Content-Security-Policy meta as index.html');
    await writeFile(resolve(dist, 'gallery-surface.html'), surfaceHtml);
    await bundle('src/gallery/surface-lab.tsx', 'gallery-surface.js');


    // The formula lab (#342): the synthetic formula exam, as compiled into e2e/fixtures/plans/fx-math by
    // `apcy compile-plan`, opened by the versioned loader and drawn by the v2 renderer. Development builds only too.
    const mathHtml = await readFile('gallery-math.html', 'utf8');
    if (policy(mathHtml) !== policy(indexHtml)) throw new Error('gallery-math.html must carry the same Content-Security-Policy meta as index.html');
    await writeFile(resolve(dist, 'gallery-math.html'), mathHtml);
    await bundle('src/gallery/math-lab.tsx', 'gallery-math.js');
    await cp(resolve('e2e/fixtures/plans/fx-math'), resolve(dist, 'gallery-math/fx-math'), { recursive: true });
    const registry = {};
    runInNewContext(await readFile(resolve(dist, 'gallery-math/fx-math/plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
    const plan = registry['cyber/1/fx-math/plan'];
    const entry = { id: 'cyber/1/fx-math', directory: 'gallery-math/fx-math', hash: plan.exam_hash, manifestHash: plan.payload.manifest_hash };
    await writeFile(resolve(dist, 'gallery-math/catalog.js'), `(function(r){r.mathLab=${JSON.stringify(entry)};})(self.APCY_DATA=self.APCY_DATA||{});\n`);
    // The calculator lab (#717, #719): the calculator in a box of any size and in the exam frame, for the browser tests.
    const calculatorHtml = await readFile('gallery-calculator.html', 'utf8');
    if (policy(calculatorHtml) !== policy(indexHtml)) throw new Error('gallery-calculator.html must carry the same Content-Security-Policy meta as index.html');
    await writeFile(resolve(dist, 'gallery-calculator.html'), calculatorHtml);
    await bundle('src/gallery/calculator-lab.tsx', 'gallery-calculator.js');
    // The field lab (#715): the calculator's field alone, in the exam's look and in the phone's.
    const fieldHtml = await readFile('gallery-field.html', 'utf8');
    if (policy(fieldHtml) !== policy(indexHtml)) throw new Error('gallery-field.html must carry the same Content-Security-Policy meta as index.html');
    await writeFile(resolve(dist, 'gallery-field.html'), fieldHtml);
    await bundle('src/gallery/field-lab.tsx', 'gallery-field.js');
    // The plan lab (#341): the v2 fixture forms through the subject view, the frame and the score providers.
    const planHtml = await readFile('gallery-plan.html', 'utf8');
    if (policy(planHtml) !== policy(indexHtml)) throw new Error('gallery-plan.html must carry the same Content-Security-Policy meta as index.html');
    await writeFile(resolve(dist, 'gallery-plan.html'), planHtml);
    // Its forms: each v2 fixture's authored plan and keys, as one classic script (no uv or compile step here).
    const labForms = {};
    // fx-sat-routing carries the SAT profile's student-produced responses (#372).
    for (const form of ['fx-paper4', 'fx-branch', 'fx-sat-routing']) {
      const directory = resolve('..', 'exams/fixtures', form);
      const keys = {};
      for (const file of (await readdir(resolve(directory, 'keys'))).sort())
        Object.assign(keys, JSON.parse(await readFile(resolve(directory, 'keys', file), 'utf8')));
      labForms[form] = { plan: JSON.parse(await readFile(resolve(directory, 'plan.json'), 'utf8')), keys };
    }
    await writeFile(resolve(dist, 'gallery-plan-data.js'), `self.APCY_PLAN_LAB = ${JSON.stringify(labForms)};\n`);
    await bundle('src/gallery/plan-lab.tsx', 'gallery-plan.js');
  }

  const exams = [];
  for (const [index, source] of packages.entries()) {
    const id = source.exam;
    const { answers, ...questions } = source;
    const encode = (key, kind, payload) => {
      const envelope = { format: 1, kind, exam_id: id, exam_hash: source.exam_hash, schema_version: source.schema_version, payload };
      const json = JSON.stringify(envelope).replace(/</g, '\\u003c').replace(/[\u007f-\uffff]/g, (char) => `\\u${char.charCodeAt(0).toString(16).padStart(4, '0')}`);
      return `(function(r){r[${JSON.stringify(key)}]=JSON.parse(${JSON.stringify(json)});})(self.APCY_DATA=self.APCY_DATA||{});\n`;
    };
    await writeFile(resolve(dist, 'exams', `${id}.questions.js`), encode(`${id}/questions`, 'questions', questions));
    await writeFile(resolve(dist, 'exams', `${id}.answers.js`), encode(`${id}/answers`, 'answers', answers));
    exams.push({ id, title: source.title, order: index, hash: source.exam_hash, question_count: source.section1.questions.length,
      questions: `exams/${id}.questions.js`, answers: `exams/${id}.answers.js` });
  }
  for (const [name, bytes] of figures) {
    const file = resolve(dist, 'exams', name);
    await mkdir(dirname(file), { recursive: true });
    await writeFile(file, bytes);
  }
  // Production packages have already passed the release inventory checks.
  // Fixture packages are available only in development builds.
  const compiled = [];
  for (const entry of productionPlans) {
    await cp(entry.sourceDirectory, resolve(dist, 'exams', entry.id.split('/').at(-1)), { recursive: true });
    const { sourceDirectory, ...catalogueEntry } = entry;
    compiled.push(catalogueEntry);
  }
  if (!release) {
    const display = await readPlanDisplay(resolve(FIXTURE_DISPLAY));
    for (const form of (includeFixturePlans ? [...FIXTURE_PLANS, ...extraFixturePlans] : extraFixturePlans)) {
      await cp(resolve('e2e/fixtures/plans', form), resolve(dist, 'exams', form), { recursive: true });
      compiled.push(await readCompiledPlan(resolve(dist, 'exams', form), `exams/${form}`, display));
    }
    for (const { form, directory } of compiledPlanDirectories) {
      await cp(directory, resolve(dist, 'exams', form), { recursive: true });
      compiled.push(await readCompiledPlan(resolve(dist, 'exams', form), `exams/${form}`, display));
    }
  }
  const developmentProfiles = JSON.parse(await readFile(resolve(import.meta.dirname, '../src/content/generated/profiles.development.json'), 'utf8'));
  const { listed: plans, dropped } = planCatalogue(compiled, { release, developmentProfiles });
  if (release && dropped.length) throw new Error('release catalogue dropped a required production profile');
  for (const plan of dropped) console.warn(`build: plan ${plan.id} left out of the release catalogue: profile ${plan.profile} is not release-allowlisted`);
  await writeFile(resolve(dist, 'exams/catalog.js'), catalogueScript({ schema_version: 1, exams }, plans));

  const noticeText = await writeNotices(dist, release);
  // Give Help the very same text even under file://, where a separate fetch cannot be relied on.
  define.__LICENCE_NOTICES__ = JSON.stringify(noticeText);
  const main = await bundle('src/main.tsx', 'app.js');
  if (release) await checkRelease(dist, [main], bank ? [`--programs=${releasePrograms}`] : [], `${exams.length + plans.length} exams`);
}

// Font files are not bundled: app.css names them by a URL relative to itself, and they are copied by copyFonts.
function bundler(dist, define, metafile, plugins = []) {
  return (entry, outfile) => build({
    define, metafile, plugins, entryPoints: [entry], bundle: true, format: 'iife', target: ['es2020', 'safari16.4', 'chrome111'],
    outfile: resolve(dist, outfile), minify: true, legalComments: 'none', external: ['fonts/*']
  });
}

async function copyFonts(fonts, dist) {
  for (const { from, to } of fonts.copies) {
    await mkdir(dirname(resolve(dist, to)), { recursive: true });
    await copyFile(from, resolve(dist, to));
  }
}

async function writeNotices(dist, release) {
  const allowedLicences = new Set(['MIT', 'ISC', 'BSD-2-Clause', 'BSD-3-Clause', 'Apache-2.0', '0BSD']);
  const { createRequire } = await import('node:module');
  const { existsSync, realpathSync } = await import('node:fs');
  const visited = new Set();
  const notices = [];
  const web = [], fonts = [];
  // Found by directory rather than by `require.resolve('<name>/package.json')`: packages with an `exports` map that
  // leaves out ./package.json (the ProseMirror packages) refuse that subpath.
  function packageJsonOf(packageName, from) {
    for (const base of [resolve('node_modules'), ...(createRequire(from).resolve.paths(packageName) ?? [])]) {
      const file = resolve(base, packageName, 'package.json');
      if (existsSync(file)) return realpathSync(file);
    }
    throw new Error(`Cannot find the package.json of runtime dependency ${packageName}`);
  }
  async function collectNotice(packageName, from = import.meta.url) {
    const packageFile = packageJsonOf(packageName, from);
    if (visited.has(packageFile)) return;
    visited.add(packageFile);
    const packageDir = resolve(packageFile, '..');
    const metadata = JSON.parse(await readFile(packageFile, 'utf8'));
    const declared = typeof metadata.license === 'string' ? metadata.license : '';
    // A dual-licensed package (@tauri-apps/api) is taken under MIT, whose text it ships as LICENSE-MIT.
    const elected = declared === 'Apache-2.0 OR MIT';
    const license = elected ? 'MIT' : declared;
    if (!allowedLicences.has(license)) throw new Error(`Unapproved runtime licence for ${metadata.name}: ${license || 'missing'}`);
    const licenseFile = (await readdir(packageDir)).find((name) => (elected ? name === 'LICENSE-MIT' : /^(licen[cs]e|copying)(\.|$)/i.test(name)));
    if (!licenseFile) throw new Error(`Missing licence text for ${metadata.name}`);
    const text = await readFile(resolve(packageDir, licenseFile), 'utf8');
    notices.push(`\n${metadata.name} ${metadata.version} (${license})\n${'='.repeat(metadata.name.length + String(metadata.version).length + license.length + 5)}\n${text}`);
    web.push({ name: metadata.name, version: metadata.version, licence: license, texts: [text] });
    for (const dependency of Object.keys(metadata.dependencies ?? {}).sort()) await collectNotice(dependency, packageFile);
  }
  for (const dependency of Object.keys(JSON.parse(await readFile('package.json', 'utf8')).dependencies).sort()) await collectNotice(dependency);
  // The vendored fonts travel as dist/fonts/<family>/ with their licence file; their notices are repeated here.
  for (const family of Object.values(readManifest().manifest.roles)) {
    const heading = `${family.family}, from ${family.source.package} ${family.source.version} (${family.licence}), fonts/${family.directory}/`;
    const text = await readFile(resolve('src/assets/fonts', family.directory, family.licenceFile), 'utf8');
    notices.push(`\n${heading}\n${'='.repeat(heading.length)}\n${text}`);
    fonts.push({ name: family.family, version: family.source.version, licence: family.licence, texts: [text] });
  }
  // Both programs link the Rust standard library, which the lists of crates leave out.
  const std = await rustStd();
  const stdHeading = `${std.name} ${std.version} (${std.licence})`;
  notices.push(`\n${stdHeading}\n${'='.repeat(stdHeading.length)}\n${std.texts.join('\n')}`);
  if (release && process.env.APCY_RUST_NOTICES) {
    const rust = await readFile(process.env.APCY_RUST_NOTICES, 'utf8');
    if (!rust.trim()) throw new Error('Empty Rust notices');
    notices.push(rust);
  }
  const noticeText = `Third-party software in this program.\n${notices.join('\n')}`;
  await writeFile(resolve(dist, 'THIRD-PARTY-LICENSES.txt'), noticeText);
  // The same for the Trainer's Licences page, package by package, with what an APK holds besides.
  const shell = process.env.APCY_APK_LICENCES ? JSON.parse(await readFile(process.env.APCY_APK_LICENCES, 'utf8')) : [];
  const crates = shell.find(({ id }) => id === 'rust')?.packages ?? [];
  await writeLicences(dist, [{ id: 'web', packages: web }, { id: 'fonts', packages: fonts }, { id: 'rust', packages: [std, ...crates] }, ...shell.filter(({ id }) => id !== 'rust')]);
  return noticeText;
}

async function checkRelease(dist, bundles, options, holds) {
  // Minification can erase the names of harness functions. Check imports too.
  for (const name of bundles.flatMap(({ metafile }) => Object.keys(metafile.inputs))) {
    if (/(?:^|\/)(?:e2e|testing|fixtures|gallery)(?:\/|\.)|\.(?:test|spec)\.[jt]sx?$/.test(name))
      throw new Error(`development input in release: ${name}`);
  }
  execFileSync(process.execPath, [resolve(import.meta.dirname, 'check-release-content.mjs'), ...options, dist], { stdio: 'inherit' });
  let bytes = 0;
  for (const file of await readdir(dist, { recursive: true, withFileTypes: true })) {
    if (file.isFile()) bytes += (await stat(resolve(file.parentPath, file.name))).size;
  }
  console.log(`build: release ${basename(dist)}/ ${bytes} bytes, ${holds}`);
}

// The exam engine, its storage, content, screens and words: none of it belongs in the Trainer alone.
const EXAM_CODE = /^src\/(?:engine|storage|annotations|shell\/(?:app|trainer-mocks)|content\/(?:exam-catalogue|semantic|plan-catalogue|generated\/profiles)|text\/catalogue|screens\/(?!trainer\/))/;

// `--trainer-only` (#526): the Android build's content. No exam code, form, answer file, figure or catalogue.
async function buildTrainer({ release, releasePrograms, bank, fonts, dist }) {
  const trainerHtml = await readFile('index-trainer.html', 'utf8');
  const policy = html => /<meta http-equiv="Content-Security-Policy" content="([^"]+)">/i.exec(html)?.[1];
  if (policy(trainerHtml) !== policy(shellHtml(process.cwd()))) throw new Error('index-trainer.html must carry the same Content-Security-Policy meta as index.html');

  await rm(dist, { recursive: true, force: true });
  await mkdir(dist, { recursive: true });
  await writeFile(resolve(dist, 'index.html'), trainerHtml);
  await copyFonts(fonts, dist);
  await writeBank(bank, resolve(dist, 'trainer'));
  await writeNotices(dist, release);
  // This build makes the Trainer's validators alone, so anything that reached for an exam validator fails to build.
  const { generateValidators } = await import('./gen.mjs');
  const trainerValidators = { name: 'trainer-validators', setup: ({ onLoad }) => {
    onLoad({ filter: /[\\/]content[\\/]generated[\\/]validators\.js$/ },
      async () => ({ contents: await generateValidators(name => name.startsWith('validateTrainer')), loader: 'js' }));
  } };
  const define = { __APCY_RELEASE__: JSON.stringify(release), __APCY_VERSION__: JSON.stringify(appVersion(release)) };
  const main = await bundler(dist, define, true, [trainerValidators, noDesktopCalculator])('src/main-trainer.tsx', 'app.js');
  const paper = await buildPaper(dist, define);
  // What is left in the bundle after tree shaking: nothing of the exam engine, its storage, its screens or its words.
  for (const output of Object.values(main.metafile.outputs)) {
    for (const [name, { bytesInOutput }] of Object.entries(output.inputs)) {
      if (bytesInOutput && EXAM_CODE.test(name)) throw new Error(`exam code in the Trainer build: ${name}`);
      // The scratch paper and the calculator come later, in their own chunk (#721): the start does not load them.
      if (bytesInOutput && CHUNK_CODE.test(name)) throw new Error(`in what the phone loads at its start: ${name}`);
    }
  }
  for (const output of Object.values(paper.metafile.outputs)) {
    for (const [name, { bytesInOutput }] of Object.entries(output.inputs)) {
      if (bytesInOutput && EXAM_CODE.test(name)) throw new Error(`exam code in the Trainer build: ${name}`);
    }
  }
  if (release) await checkRelease(dist, [main, paper], ['--trainer-only', `--programs=${releasePrograms}`], `${bank.index.packs.length} packs`);
}
