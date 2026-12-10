// Runtime verifier: assemble his system prompt with the app's own code across variants and check well-formedness.
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const LIVE = '/home/user/kyoko-agent/taylor/live';
const OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap/verify_rt';
const S = await import(path.join(LIVE, 'js/self.js'));
const L = await import(path.join(LIVE, 'js/life.js'));
const C = await import(path.join(LIVE, 'js/config.js'));
const docB = readFileSync(path.join(LIVE, 'persona/Taylor_ID.txt'));
const doc = docB.toString('utf8');
const sha = crypto.createHash('sha256').update(docB).digest('hex');
const bad = [];
const ok = (c, m) => { if (!c) bad.push(m); };
ok(sha === C.IDENTITY.expectedSha256, 'config sha != file sha');
const now = Date.parse('2026-12-08T08:00:00Z');
const big = (n, f) => Array.from({ length: n }, (_, i) => f(i));
const records = {
  self: {
    ledger: big(40, i => ({ at: now - i * 3600e3, kind: i % 3 ? 'open' : 'note', what: `lot ${i}`, price: `$${100 + i}`, why: 'cheap for the era' })),
    archive: big(20, i => ({ at: now - i * 3600e3, what: `a 1970s jacket ${i}`, read: 'the cut is right, the lining is wrong' })),
    notes: big(50, i => ({ at: now - i * 1000, line: `note ${i} about a hem` })),
    bookmarks: big(10, i => ({ at: now, url: `https://example.com/${i}`, title: `page ${i}`, why: 'the buttons' })),
    prefs: { 'like:wool': { kind: 'like', text: 'wool', w: 0.8, wAt: now } },
    checklist: { '18.selfhood.1': { done: true, at: now, note: 'wrote it' } },
    setAside: [{ at: now, from: 'x', to: sha, era: 'her', folder: 'data/set_aside/her-x', moved: 5, kept: { name: true, facts: 2, people: 1 } }],
    rhythms: null,
  },
  autobiography: big(60, i => ({ id: 'ab' + i, at: new Date(now - i * 86400e3).toISOString(), kind: i === 0 ? 'manual' : 'entry', text: `entry ${i} `.repeat(20) })),
  abCount: 59,
};
const memory = { them: { name: 'Sam', facts: big(40, i => `fact ${i} about them`) }, people: { Mia: ["their sister; she's in Austin"] },
  gossip: [{ who: 'a seller', what: 'relisted the coat', told: false }], summaries: big(10, i => `summary ${i}, we argued about hems`), stats: { firstMet: now - 86400e3 * 3, lastHeard: now - 3600e3 } };
const houses = [null, { quietHours: { on: true, start: '23:00', end: '07:00' }, privacy: 'close', notifications: { enabled: true } }];
let count = 0, maxLen = 0, sample = '';
for (const tz of ['America/Chicago', 'Pacific/Auckland', 'UTC']) {
  process.env.TZ = tz;
  for (let h = 0; h < 24; h += 4) {
    const t = now + h * 3600e3;
    const ck = L.clock(t);
    for (const house of houses) for (const recs of [null, records]) {
      const manifestText = S.renderManifest(doc, { at: t, lines: { 'FRONT CAM': { on: true, why: 'x' }, 'TEMP BODY (2D)': { on: false, why: "your body isn't drawn yet" } } });
      const current = S.currentFrom({ clock: ck, daypartWords: L.DAYPART_WORDS, energyBand: 'fine', records: recs, sha256: sha });
      const a = S.assemble({ doc, manifestText, house, current, records: recs, memory: recs ? memory : null, now: t });
      const txt = a.text;
      count++;
      maxLen = Math.max(maxLen, txt.length);
      ok(!/\bundefined\b|\[object Object\]|\bNaN\b|Invalid Date/.test(txt), `junk in prompt tz=${tz} h=${h}: ` + (txt.match(/.{30}(undefined|\[object Object\]|NaN|Invalid Date).{30}/) || [''])[0]);
      ok(txt.split('\n').filter(l => /^-{20,}$/.test(l)).every(l => l.length === 69), 'rule length');
      const gen = a.parts.filter(p => !p.verbatim).map(p => p.text).join('');
      const genNoPeople = gen.split('\n').filter(l => !/^- Other people in their life: /.test(l)).join('\n');
      ok(!/\b(she|her|hers|herself)\b/i.test(genNoPeople), 'she/her in generated blocks: ' + (genNoPeople.match(/.{30}\b(she|her|hers|herself)\b.{30}/i) || [''])[0]);
      ok(a.parts.find(p => p.name === 'records').text.length <= S.RECORDS_MAX, 'records over cap');
      ok(txt.endsWith('END OF DOCUMENT: Taylor Rae Boyd, complete.\n' + '='.repeat(69)), 'end banner');
      if (recs && house && tz === 'America/Chicago' && h === 16) sample = txt;
    }
  }
}
writeFileSync(path.join(OUT, 'assembled_full_records_sample.txt'), sample);
console.log(`assembled ${count} variants; max ${maxLen} chars (~${Math.round(maxLen / 4)} tokens); problems: ${bad.length}`);
for (const b of [...new Set(bad)].slice(0, 20)) console.log(' - ' + b);
