#!/usr/bin/env node
import path from 'node:path';
import { readFile, readdir } from 'node:fs/promises';
import { checkWebFile, defaultRoot, walk } from './check-no-python-files.mjs';

const profileRoot = path.resolve(import.meta.dirname, '../../profiles');
const profilesSource = path.resolve(import.meta.dirname, '../src/content/generated/profiles.ts');

async function registeredProfileIds(directory = profileRoot, prefix = '') {
  const ids = [];
  for (const entry of (await readdir(directory, { withFileTypes: true })).sort((a, b) => a.name.localeCompare(b.name))) {
    const relative = prefix ? `${prefix}/${entry.name}` : entry.name;
    if (entry.isDirectory()) ids.push(...await registeredProfileIds(path.join(directory, entry.name), relative));
    else if (entry.name.endsWith('.json')) {
      const profile = JSON.parse(await readFile(path.join(directory, entry.name), 'utf8'));
      if (profile.id !== relative.slice(0, -5)) throw new Error(`profile ID disagrees with ${relative}`);
      ids.push(profile.id);
    }
  }
  return ids;
}

async function developmentProfileIds() {
  const source = await readFile(profilesSource, 'utf8');
  const registry = source.match(/const RELEASE_PROFILES:[^=]*=\s*\{([\s\S]*?)\n\};/);
  if (!registry) throw new Error('generated release profile registry is missing');
  const releaseIds = [...registry[1].matchAll(/["']([^"']+)["']\s*:/g)].map(match => match[1]);
  return (await registeredProfileIds()).filter(id => !releaseIds.includes(id));
}

function rejectDevelopmentPath(name) {
  if (/(?:^|[\/._-])(?:fixtures?|gallery|fx|fxtrainer)(?=[\/._-]|\d|$)|\.map(?:\.gz|\.br)?$/i.test(name)) {
    throw new Error('development content in release: ' + name);
  }
}

function hasProfileDefinition(source, id) {
  const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const variables = new Map([...source.matchAll(/(?:const|let|var)\s+([\w$]+)\s*=\s*(["'])([^"']*)\2/g)]
    .map(match => [match[1], match[3]]));
  const idValue = `(?:["']${escaped}["']|([\\w$]+))`;
  return [...source.matchAll(new RegExp(`(?:\\bid\\s*:\\s*|["']id["']\\s*:\\s*)${idValue}`, 'g'))].some(match => {
    const value = match[1] ? variables.get(match[1]) : id;
    if (value !== id) return false;
    const object = source.slice(match.index, match.index + 8192);
    return /(?:\bsubjects\s*:|["']subjects["']\s*:)/.test(object) &&
      /(?:\bscoring\s*:|["']scoring["']\s*:)/.test(object) &&
      /(?:\bpolicies\s*:|["']policies["']\s*:)/.test(object);
  });
}

// What a Trainer-only release may hold at its top: no exam package, plan, answer key or catalogue (#526).
// `paper.js` and `paper.css` are the phone's scratch paper and calculator (#721).
const TRAINER_ONLY = ['THIRD-PARTY-LICENSES.txt', 'app.css', 'app.js', 'fonts', 'index.html', 'licences', 'paper.css', 'paper.js', 'trainer'];

try {
  const args = process.argv.slice(2);
  // `--trainer-only`: the tree is the Trainer alone. A bank that is there is checked either way, against
  // RELEASE_PROGRAMS unless `--programs` names others.
  const trainerOnly = args[0] === '--trainer-only' && Boolean(args.shift());
  const programs = args[0]?.startsWith('--programs=') ? args.shift().slice('--programs='.length).split(',') : undefined;
  if (args.length > 1 || args[0]?.startsWith('--'))
    throw new Error('usage: node scripts/check-release-content.mjs [--trainer-only] [--programs=a,b] [dist-directory]');
  const developmentProfiles = await developmentProfileIds();
  const root = path.resolve(args[0] || defaultRoot);
  const files = await walk(root, (name, file, bytes) => {
    rejectDevelopmentPath(name);
    const text = checkWebFile(name, bytes);
    if (text && /(?:\/\/|\/\*)\s*[@#]\s*sourceMappingURL\s*=|"sources"\s*:\s*\[[^\]]*\][^}]*"mappings"\s*:/i.test(text)) {
      throw new Error('source map in release: ' + name);
    }
    // The Trainer fixture's packs are named by their real skills, so its ids and authors are what mark them (#523).
    if (text && /fxtrainer/i.test(text)) throw new Error('development content in release: ' + name);
    if (text && /\.(?:html|m?js|json)$/i.test(name) &&
        /["'\/](?:fx-|fixtures?(?=[\/._-]|\d)|gallery\.(?:html|m?js|css)\b)/i.test(text)) {
      throw new Error('development reference in release: ' + name);
    }
    if (name === 'app.js' && text) {
      const profile = developmentProfiles.find(id => hasProfileDefinition(text, id));
      if (profile) throw new Error(`development profile in release: ${profile}`);
    }
  }, { directory: rejectDevelopmentPath });
  if (!Object.hasOwn(files, 'index.html')) throw new Error('release missing index.html');
  if (trainerOnly) {
    const stray = Object.keys(files).find(name => !TRAINER_ONLY.includes(name.split('/')[0]));
    if (stray) throw new Error('not part of a Trainer-only release: ' + stray);
  }
  if (Object.keys(files).some(name => name.startsWith('trainer/'))) {
    const { bankSizes, readBank } = await import('./trainer-packs.mjs');
    bankSizes(await readBank(path.join(root, 'trainer'), { complete: true, programs }));
  } else if (trainerOnly) throw new Error('release lacks the Trainer bank');
  console.log('check-release-content: release tree passed (' + Object.keys(files).length + ' files)');
} catch (error) {
  console.error('check-release-content: ' + error.message);
  process.exitCode = 1;
}
