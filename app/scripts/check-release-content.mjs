#!/usr/bin/env node
import path from 'node:path';
import { readFileSync } from 'node:fs';
import { checkWebFile, defaultRoot, walk } from './check-no-python-files.mjs';

const developmentProfiles = JSON.parse(readFileSync(
  path.resolve(import.meta.dirname, '../src/content/generated/profiles.development.json'), 'utf8'));

function rejectDevelopmentPath(name) {
  if (/(?:^|[\/._-])(?:fixtures?|gallery|fx)(?=[\/._-]|\d|$)|\.map(?:\.gz|\.br)?$/i.test(name)) {
    throw new Error('development content in release: ' + name);
  }
}

function hasProfileDefinition(source, id) {
  const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return new RegExp(`(?:\\bid\\s*:\\s*|["']id["']\\s*:\\s*)["']${escaped}["']`).test(source);
}

try {
  if (process.argv.length > 3) throw new Error('usage: node scripts/check-release-content.mjs [dist-directory]');
  const root = path.resolve(process.argv[2] || defaultRoot);
  const files = await walk(root, (name, file, bytes) => {
    rejectDevelopmentPath(name);
    const text = checkWebFile(name, bytes);
    if (text && /(?:\/\/|\/\*)\s*[@#]\s*sourceMappingURL\s*=|"sources"\s*:\s*\[[^\]]*\][^}]*"mappings"\s*:/i.test(text)) {
      throw new Error('source map in release: ' + name);
    }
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
  console.log('check-release-content: release tree passed (' + Object.keys(files).length + ' files)');
} catch (error) {
  console.error('check-release-content: ' + error.message);
  process.exitCode = 1;
}
