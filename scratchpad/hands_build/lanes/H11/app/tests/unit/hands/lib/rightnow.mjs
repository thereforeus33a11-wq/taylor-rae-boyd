// The RIGHT NOW golden's fixture (tests/unit/hands/rightnow_golden.test.mjs): one clock, one set of his papers, one
// manifest and one look, read from fixtures/rightnow_golden.json, and the three houses the hashes were taken in:
//   bare      today's house with no hands keys at all
//   handsOff  every hands switch present and 'off', and house.hands with every key at its default
//   safetyOn  the same, and every new Safety key present and 'on'
// Not a test file: the golden test imports it. The caller sets TZ before loading js/self.js (the dates read local time).
import { readFileSync } from 'node:fs';
import crypto from 'node:crypto';

export const GOLDEN = JSON.parse(readFileSync(new URL('../fixtures/rightnow_golden.json', import.meta.url), 'utf8'));
export const DOC = readFileSync(new URL('../../../../persona/Taylor_ID.txt', import.meta.url), 'utf8');
export const sha = (t) => crypto.createHash('sha256').update(t).digest('hex');

const clone = (v) => JSON.parse(JSON.stringify(v));

export function houses() {
  const I = GOLDEN.inputs;
  const bare = clone(I.house);
  const handsOff = clone(I.house);
  handsOff.switches = { ...handsOff.switches, ...I.handsSwitches };
  handsOff.hands = clone(I.handsBlock);
  const safetyOn = clone(handsOff);
  safetyOn.safety = { ...safetyOn.safety, ...I.newSafety };
  return { bare, handsOff, safetyOn };
}

// self: js/self.js, A: js/appearance.js (loaded by the caller after its TZ is set)
export function texts(self, A) {
  const I = GOLDEN.inputs;
  const on = new Set(I.manifest.on);
  const manifest = { at: I.manifest.at, lines: Object.fromEntries(self.MANIFEST_KEYS.map(k => [k, on.has(k)
    ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) };
  const manifestText = self.renderManifest(DOC, manifest);
  let state = A.initial();
  for (const ch of I.look.changes) state = A.withChange(state, ch);
  const looks = { none: null, set: { state, art: I.look.art, hold: false } };
  const out = {};
  for (const [hk, house] of Object.entries(houses())) {
    for (const host of ['page', 'runner']) {
      for (const [lk, look] of Object.entries(looks)) {
        out[`${hk}_${host}_${lk}`] = self.runtimeBlock({ manifestText, house: clone(house), current: clone(I.current), host, look });
      }
    }
  }
  return out;
}
