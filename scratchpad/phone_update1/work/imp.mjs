import { pathToFileURL } from 'node:url';
const root = process.argv[2];
const mods = ['js/mind.js','js/self.js','js/life.js','js/feel.js','js/people.js','js/eyes.js','js/voicecheck.js','js/guards.js','runner/shims.mjs'];
for (const m of mods) {
  try { await import(pathToFileURL(root + '/' + m).href); console.log('ok  ', m); }
  catch (e) { console.log('FAIL', m, String(e && e.message || e).slice(0, 200)); }
}
