// What he has on: js/appearance.js (the rules, pure), js/look.js (his page's copy, written with rev), his `dress`
// action in js/mind.js, ON YOU and the dress line in his system text (js/self.js). Node only, no browser, no network.
//   node --test tests/unit/look/look.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as A from '../../../js/appearance.js';
import { WARDROBE } from '../../../js/wardrobe.js';
import { Look, endLine, HOLD_LINE } from '../../../js/look.js';
import { recordsBlock, recordsEmpty, runtimeBlock, checkSpeech } from '../../../js/self.js';
import { setup, settle, houseObj, manifestObj, MIN, said } from '../mind/harness.mjs';

const T0 = Date.UTC(2026, 11, 9, 18, 0);

// an art like rig.json "layers" (only what the rules read): the choker, the tee and his right glove have passed art
// under them; under the left glove it's built, not passed; under the boots only slots; the full lower skin needs
// underwear, which is a slot
function art({ boots = 'slot', socks = false, lower = 'slot', underwear = false } = {}) {
  const t = [[0, 0, 0, 0, 0]];
  const parts = {};
  for (const n of ['bg', 'skin', 'neck_u', 'torso_u', 'hand_u_R', 'hand_u_L', 'foot_u_R', 'foot_u_L', 'jeans', 'tee', 'boot_R', 'boot_L', 'glove_R', 'glove_L', 'choker', 'sock_R', 'sock_L'])
    parts[n] = { tiles: t };
  parts.skin_lower_full = { tiles: t, needs: ['underwear'] };
  parts.underwear = underwear ? { tiles: t } : { tiles: [], slot: true };
  const items = {
    choker_plain: { parts: ['choker'], reveals: ['neck_under'] },
    tee_erase: { parts: ['tee'], reveals: ['torso_under'] },
    jeans_ripped: { parts: ['jeans'], reveals: ['lower_full'] },
    boots_combat: { sides: { R: ['boot_R'], L: ['boot_L'] }, reveals: ['feet_R', 'feet_L'] },
    gloves_fingerless: { sides: { R: ['glove_R'], L: ['glove_L'] }, reveals: ['hands_R', 'hands_L'] },
  };
  if (socks) items.socks_black = { sides: { R: ['sock_R'], L: ['sock_L'] }, reveals: ['bare_R', 'bare_L'] };
  return { v: 1, order: Object.keys(parts), parts, items,
    under: { neck_under: { parts: ['neck_u'], status: 'passed' }, torso_under: { parts: ['torso_u'], status: 'slot' },
      hands_R: { parts: ['hand_u_R'], status: 'passed' }, hands_L: { parts: ['hand_u_L'], status: 'built' },
      feet_R: { parts: boots === 'passed' ? ['sock_R'] : [], status: boots }, feet_L: { parts: boots === 'passed' ? ['sock_L'] : [], status: boots },
      bare_R: { parts: ['foot_u_R'], status: 'passed' }, bare_L: { parts: ['foot_u_L'], status: 'passed' },
      lower_full: { parts: ['skin_lower_full', 'underwear'], status: lower } } };
}
const off = (st, id, side = null) => A.withChange(st, { op: 'off', id, side });

test('his usual: valid, the drawn canon, and nothing in the rules reads a clock or dice', () => {
  const s = A.initial();
  assert.deepEqual(A.valid(s), { ok: true });
  assert.deepEqual(s.worn.neck, ['choker_plain']);
  assert.deepEqual(s.worn.feet, { L: ['socks_black', 'boots_combat'], R: ['socks_black', 'boots_combat'] });
  assert.deepEqual(s.opts, { jeans_ripped: { fly: 'shut' } });
  assert.equal(s.doing, null);
  const src = readFileSync(new URL('../../../js/appearance.js', import.meta.url), 'utf8');
  assert.doesNotMatch(src, /Math\.random|Date\.now|performance\.now/);
  assert.deepEqual(WARDROBE.usual.filter(id => !A.itemOf(id)), []);
});

test('thirty days with nobody asking: nothing changes by itself', () => {
  let s = A.initial();
  for (let t = T0; t < T0 + 30 * 24 * 3600e3; t += 3600e3) {
    const r = A.tick(s, t, 'tab1');
    assert.equal(r.changed, false);
    s = r.state;
  }
  assert.deepEqual(s, A.initial());
});

test('only what has passed art under it comes off; built or slot keeps it on', () => {
  const L = art();
  assert.equal(A.removable('choker_plain', L), true);
  assert.equal(A.removable('gloves_fingerless', L, 'R'), true);
  assert.equal(A.removable('gloves_fingerless', L, 'L'), false, 'built is not passed');
  assert.equal(A.removable('gloves_fingerless', L), false, 'both sides asked');
  assert.equal(A.removable('boots_combat', L, 'R'), false, 'slot');
  assert.equal(A.removable('jeans_ripped', L), false);
  assert.equal(A.removable('socks_black', L, 'L'), false, 'no art of it');
  assert.equal(A.removable('choker_plain', null), false, 'no layers at all');
  // with no layers nothing can change, and there's no dress line
  assert.equal(A.dressLine(A.initial(), null), '');
  const p = A.plan(A.initial(), 'off choker, off gloves, off socks, off jeans', { art: L });
  assert.deepEqual(p.steps.map(x => [x.op, x.id, x.side, x.ms]), [['off', 'choker_plain', null, 12000], ['off', 'gloves_fingerless', 'R', 15000]]);
  assert.deepEqual(p.held.map(h => [h.id, h.side, h.why]), [['gloves_fingerless', 'L', 'art'], ['socks_black', 'L', 'art'],
    ['socks_black', 'R', 'art'], ['jeans_ripped', null, 'art']]);
  assert.equal(A.blockedLine(p.blocked, L), '', 'what can\'t come off says nothing');
});

test('"off boots, off socks, on boots" with art under both: six steps, 4 min 50 s, in his order', () => {
  const L = art({ boots: 'passed', socks: true });
  const p = A.plan(A.initial(), 'off boots, off socks, on boots', { art: L });
  assert.deepEqual(p.steps.map(x => `${x.op}:${x.id}:${x.side}`), ['off:boots_combat:L', 'off:boots_combat:R', 'off:socks_black:L',
    'off:socks_black:R', 'on:boots_combat:L', 'on:boots_combat:R']);
  assert.equal(p.steps.reduce((a, x) => a + x.ms, 0), 4 * MIN + 50e3);
  // socks first: the boots are on over them, and they can come off, so he notices
  const q = A.plan(A.initial(), 'off socks', { art: L });
  assert.equal(q.steps.length, 0);
  assert.equal(A.blockedLine(q.blocked, L), '[Your boots are still on over your socks.]');
});

test('one act at his pace: counted only while a page ticks; another page takes over after the lease; a long gap ends it', () => {
  const L = art();
  const p = A.plan(A.initial(), 'off choker, off right glove', { art: L });
  let s = A.start(A.initial(), p.steps, T0, 'tabA', 'off choker, off right glove');
  assert.deepEqual(A.valid(s), { ok: true });
  // tab A ticks every second: 12 s later the choker is off, 15 s after that the glove
  let r;
  for (let t = T0 + 1000; t <= T0 + 12000; t += 1000) { r = A.tick(s, t, 'tabA'); s = r.state; }
  assert.deepEqual(r.applied.map(x => x.id), ['choker_plain']);
  assert.deepEqual(s.worn.neck, []);
  // tab B inside the lease: nothing
  assert.equal(A.tick(s, T0 + 13000, 'tabB').changed, false);
  // tab A goes quiet; after the lease tab B takes it over with no credit for the idle time
  r = A.tick(s, T0 + 12000 + A.LOOK.leaseMs + 1000, 'tabB');
  assert.equal(r.mine, true); s = r.state;
  assert.equal(s.doing.tickBy, 'tabB'); assert.equal(s.doing.leftMs, 15000);
  // a gap longer than gapMs ends it where it got to
  r = A.tick(s, T0 + 12000 + A.LOOK.leaseMs + 1000 + A.LOOK.gapMs + 1, 'tabB');
  assert.equal(r.ended, 'gap');
  assert.deepEqual(r.entry.done, ['off:choker_plain']);
  assert.equal(r.state.doing, null);
  assert.deepEqual(r.state.worn.hands, { L: ['gloves_fingerless'], R: ['gloves_fingerless'] });
  assert.equal(endLine(r.entry), "[Your page went dark while you were changing; you'd got choker off. You left the rest.]");
  // a tick never credits more than creditMs, however late it comes
  s = A.start(A.initial(), p.steps, T0, 'tabA');
  r = A.tick(s, T0 + 60e3, 'tabA');
  assert.equal(r.state.doing.leftMs, 12000 - A.LOOK.creditMs);
});

test('somebody under 18 here: his usual stays on, and an act underway stops before anything of it comes off', () => {
  const L = art();
  const p = A.plan(A.initial(), 'off choker', { art: L, hold: true });
  assert.deepEqual(p.steps, []);
  assert.deepEqual(p.held.map(h => h.why), ['hold']);
  assert.equal(A.dressLine(A.initial(), L, true), '', 'nothing of his usual offered');
  let s = A.start(A.initial(), A.plan(A.initial(), 'off choker', { art: L }).steps, T0, 'tabA');
  const r = A.tick(s, T0 + 1000, 'tabA', { hold: true });
  assert.equal(r.ended, 'hold'); assert.deepEqual(r.state.worn.neck, ['choker_plain']);
  assert.equal(endLine(r.entry), '[You left the rest on: somebody under 18 is here.]');
  // something already off: the screen shows his usual while they're here, and ON YOU says so
  s = off(A.initial(), 'choker_plain');
  assert.ok(A.drawState(s, L, true).parts.includes('choker'));
  assert.ok(!A.drawState(s, L, false).parts.includes('choker'));
  assert.match(A.onYouText(s, { hold: true, art: L }), /On the screen: your usual clothes, while somebody under 18 is at the phone\./);
});

test('what gets drawn: the full lower skin never without underwear over it; items in z order', () => {
  for (const [lower, underwear] of [['passed', false], ['slot', false], ['passed', true]]) {
    const L = art({ lower, underwear });
    for (const st of [A.initial(), off(A.initial(), 'jeans_ripped')]) {
      const d = A.drawState(st, L, false);
      if (d.parts.includes('skin_lower_full')) assert.ok(d.parts.includes('underwear'), `${lower}/${underwear}`);
    }
  }
  const L = art();
  const d = A.drawState(A.initial(), L, false);
  assert.deepEqual(d.parts, ['bg', 'skin', 'foot_u_R', 'foot_u_L', 'jeans', 'tee', 'boot_R', 'boot_L', 'glove_R', 'glove_L', 'choker', 'sock_R', 'sock_L']
    .filter(n => d.parts.includes(n)));
  const d2 = A.drawState(off(off(A.initial(), 'choker_plain'), 'gloves_fingerless', 'R'), L, false);
  assert.ok(d2.parts.includes('neck_u') && d2.parts.includes('hand_u_R') && !d2.parts.includes('glove_R') && d2.parts.includes('glove_L'));
  assert.equal(A.drawState(A.initial(), null, false), null, 'no layers: the one picture');
  // the sock is what is under the boot; with the boot and the sock both off, the bare foot and no sock
  const F = art({ boots: 'passed', socks: true });
  const bootOff = A.drawState(off(A.initial(), 'boots_combat', 'R'), F, false);
  assert.ok(bootOff.parts.includes('sock_R') && !bootOff.parts.includes('boot_R') && !bootOff.parts.includes('foot_u_R'));
  const both = A.drawState(off(off(A.initial(), 'boots_combat', 'R'), 'socks_black', 'R'), F, false);
  assert.ok(!both.parts.includes('sock_R') && !both.parts.includes('boot_R') && both.parts.includes('foot_u_R'), both.parts.join(','));
  assert.ok(both.parts.includes('boot_L') && both.parts.includes('sock_L') && !both.parts.includes('foot_u_L'), 'the other foot as it was');
  // the choker's cast shadow is the choker's own part: it leaves with the choker, even where the art under the choker
  // lists it too (the Under job's report: choker_shadow listed under neck_under)
  const C = art();
  C.items.choker_plain.parts = ['choker', 'choker_shadow'];
  C.parts.choker_shadow = { tiles: [[0, 0, 0, 0, 0]] };
  C.under.neck_under.parts = ['neck_u', 'choker_shadow'];
  assert.ok(A.drawState(A.initial(), C, false).parts.includes('choker_shadow'), 'dressed: the shadow is drawn with the choker');
  const cOff = A.drawState(off(A.initial(), 'choker_plain'), C, false);
  assert.ok(!cOff.parts.includes('choker_shadow') && cOff.parts.includes('neck_u') && !cOff.parts.includes('choker'), cOff.parts.join(','));
  // under the minor hold the choker is drawn, and its shadow with it
  assert.ok(A.drawState(off(A.initial(), 'choker_plain'), C, true).parts.includes('choker_shadow'));
});

// his real set (rig/rig.json "layers"), as the app loads it
const RIG = JSON.parse(readFileSync(new URL('../../../rig/rig.json', import.meta.url), 'utf8'));
const REAL = RIG.layers || null;
const PIECES = [['choker_plain', null], ['gloves_fingerless', 'R'], ['gloves_fingerless', 'L'], ['nails_black', 'R'], ['nails_black', 'L'],
  ['boots_combat', 'R'], ['boots_combat', 'L'], ['socks_black', 'R'], ['socks_black', 'L'], ['p_septum', null], ['p_brow', null],
  ['p_vamp_R', null], ['p_vamp_L', null], ['p_helix_L', null], ['p_midhoop_L', null], ['p_lobe_L', null], ['p_rim_R', null],
  ['p_lobe_R', null], ['p_navel_skull', null]];
const allOff = () => {
  let s = A.initial();
  for (const [id, side] of [['boots_combat', 'R'], ['boots_combat', 'L'], ...PIECES]) if (A.isWorn(s, id, side)) s = off(s, id, side);
  return s;
};

test('his set: every piece that shows no more of him comes off; the tee and the jeans stay on', { skip: !REAL && 'no layers in rig.json' }, () => {
  for (const [id, side] of PIECES) assert.equal(A.removable(id, REAL, side), true, `${id}:${side}`);
  for (const id of ['tee_erase', 'jeans_ripped', 'undershirt_black', 'briefs_black', 'p_nipple_R', 'p_nipple_L'])
    assert.equal(A.removable(id, REAL), false, id);
  assert.equal(REAL.under.torso_under.status, 'slot');
  assert.equal(REAL.under.lower_full.status, 'slot');
  // his dress line offers the pieces, never the tee or the jeans, and says nothing about them
  const dl = A.dressLine(A.initial(), REAL, false);
  assert.match(dl, /What comes off now: choker, boots, socks, gloves, nail polish, septum, brow bar, right vampire bite, left vampire bite, helix, mid hoop, left lobe hoop, rim hoop, right lobe hoop, navel bar\./);
  assert.doesNotMatch(dl, /tee|jeans|shirt|pants/);
  // the example is an order that works as written, and so is the list read front to back
  const ex = dl.match(/\("(dress: [^"]+)"\)/)[1];
  const pe = A.plan(A.initial(), ex, { art: REAL });
  assert.ok(pe.steps.length >= ex.split(',').length, ex);
  assert.deepEqual([pe.blocked.length, pe.held.length], [0, 0], ex);
  const listed = dl.match(/What comes off now: ([^.]+)\./)[1].split(', ');
  const pl = A.plan(A.initial(), 'dress: ' + listed.map(w => `off ${w}`).join(', '), { art: REAL });
  assert.deepEqual([pl.blocked.length, pl.held.length], [0, 0], JSON.stringify(pl.blocked));
  const p = A.plan(A.initial(), 'off tee, off jeans, off choker', { art: REAL });
  assert.deepEqual(p.steps.map(x => x.id), ['choker_plain']);
  assert.deepEqual(p.held.map(h => [h.id, h.why]), [['tee_erase', 'art'], ['jeans_ripped', 'art']]);
  assert.equal(A.blockedLine(p.blocked, REAL), '');
  // the minor flag: nothing of his usual comes off
  assert.deepEqual(A.plan(A.initial(), 'off choker, off boots, off nail polish', { art: REAL, hold: true }).steps, []);
  assert.equal(A.dressLine(A.initial(), REAL, true), '');
});

test('his set drawn: the choker\'s shadow leaves with it; boots and socks off, a bare foot and no sock; his feet stay on the floor', { skip: !REAL && 'no layers in rig.json' }, () => {
  const dressed = A.drawState(A.initial(), REAL, false);
  assert.equal(dressed.drop, 0);
  for (const n of ['skin_neck_under', 'skin_hands_under_R', 'skin_tips_R', 'skin_feet_R', 'skin_navel_under', 'skin_ear_under_helix_L'])
    assert.ok(!dressed.parts.includes(n), n);
  for (const n of ['choker', 'boots_R', 'socks_R', 'jeans_ankles_R', 'nails_R', 'gloves_R', 'p_navel_skull', 'tee', 'jeans'])
    assert.ok(dressed.parts.includes(n), n);
  // the choker off: the neck skin under it, no choker, no shadow part
  const ch = A.drawState(off(A.initial(), 'choker_plain'), REAL, false);
  assert.ok(ch.parts.includes('skin_neck_under') && !ch.parts.includes('choker') && !ch.parts.includes('choker_shadow'));
  assert.deepEqual(REAL.under.neck_under.parts, ['skin_neck_under']);
  // one boot off: the sock and the jeans to the ankle on that side; he still stands on the other boot
  const b1 = A.drawState(off(A.initial(), 'boots_combat', 'R'), REAL, false);
  assert.ok(b1.parts.includes('socks_R') && b1.parts.includes('jeans_ankles_R') && !b1.parts.includes('boots_R') && b1.parts.includes('boots_L'));
  assert.equal(b1.drop, 0);
  // both boots off: in his socks, drawn lower by the platform
  const b2 = A.drawState(off(off(A.initial(), 'boots_combat', 'R'), 'boots_combat', 'L'), REAL, false);
  assert.equal(b2.drop, REAL.floor.y - Math.max(REAL.floor.parts.socks_R, REAL.floor.parts.socks_L));
  assert.ok(b2.drop > 60 && b2.drop < 110, String(b2.drop));
  // boot and sock off on one side: the bare foot and never the sock over it
  const s1 = A.drawState(off(off(A.initial(), 'boots_combat', 'R'), 'socks_black', 'R'), REAL, false);
  assert.ok(s1.parts.includes('skin_feet_R') && !s1.parts.includes('socks_R') && !s1.parts.includes('boots_R'), s1.parts.join(','));
  assert.ok(s1.parts.includes('jeans_ankles_R') && s1.parts.includes('boots_L') && s1.parts.includes('socks_L'));
  // everything that comes off, off
  const all = A.drawState(allOff(), REAL, false);
  for (const n of ['skin_neck_under', 'skin_hands_under_R', 'skin_hands_under_L', 'skin_tips_R', 'skin_tips_L', 'skin_feet_R', 'skin_feet_L',
    'skin_navel_under', 'skin_ear_under_helix_L', 'skin_ear_under_midhoop_L', 'skin_ear_under_lobe_L', 'skin_ear_under_rim_R', 'skin_ear_under_lobe_R',
    'jeans_ankles_R', 'jeans_ankles_L', 'tee', 'jeans', 'skin_head']) assert.ok(all.parts.includes(n), n);
  for (const n of ['choker', 'choker_shadow', 'gloves_R', 'gloves_L', 'nails_R', 'nails_L', 'boots_R', 'boots_L', 'socks_R', 'socks_L',
    'p_navel_skull', 'p_helix_L', 'p_septum', 'p_brow', 'p_vamp_R', 'p_vamp_L', 'skin_lower_full', 'underwear', 'skin_torso_under'])
    assert.ok(!all.parts.includes(n), n);
  assert.deepEqual(all.face, []);
  assert.equal(all.drop, REAL.floor.y - Math.max(REAL.floor.parts.skin_feet_R, REAL.floor.parts.skin_feet_L));
  // boots back on over bare feet: he stands on the boots again
  const back = A.drawState(A.withChange(A.withChange(allOff(), { op: 'on', id: 'boots_combat', side: 'R' }), { op: 'on', id: 'boots_combat', side: 'L' }), REAL, false);
  assert.ok(back.parts.includes('boots_R') && back.parts.includes('skin_feet_R') && !back.parts.includes('socks_R'));
  assert.equal(back.drop, 0);
  // somebody under 18 here: his usual on the screen, on the floor as dressed
  const held = A.drawState(allOff(), REAL, true);
  assert.equal(held.key, dressed.key);
  assert.equal(held.drop, 0);
  // ON YOU says it the same way
  // (his nipple bars are part of his usual and stay in under the tee)
  assert.match(A.onYouText(allOff(), { art: REAL }), /\n- On: the ERASE crop tee off your left shoulder; the ripped glossy jeans, zipped; the rest of your piercings in\.\n- Off: your plain black choker; your black socks; your combat boots; your fingerless gloves; your black nail polish; /);
});

test('his nail polish: off one hand at a time at his pace, back on slower; a look kept before it was his own zone keeps it on', () => {
  const L = art();
  L.parts.nails_R = { tiles: [[0, 0, 0, 0, 0]] }; L.parts.nails_L = { tiles: [[0, 0, 0, 0, 0]] }; L.parts.tips_R = { tiles: [[0, 0, 0, 0, 0]] };
  L.items.nails_black = { sides: { R: ['nails_R'], L: ['nails_L'] }, reveals: ['tips_R', 'tips_L'] };
  L.under.tips_R = { parts: ['tips_R'], status: 'passed' }; L.under.tips_L = { parts: ['tips_R'], status: 'passed' };
  const p = A.plan(A.initial(), 'dress: off nail polish', { art: L });
  assert.deepEqual(p.steps.map(x => [x.op, x.id, x.side, x.ms]), [['off', 'nails_black', 'L', 60000], ['off', 'nails_black', 'R', 60000]]);
  assert.equal(A.plan(A.initial(), 'take off my left polish', { art: L }).steps.length, 1);
  const bare = off(off(A.initial(), 'nails_black', 'L'), 'nails_black', 'R');
  assert.equal(A.changesWords(['off:nails_black:L', 'off:nails_black:R']), 'nail polish off');
  assert.equal(A.changesWords(['off:nails_black:R']), "right hand's black polish off");
  assert.deepEqual(A.plan(bare, 'on nail polish', { art: L }).steps.map(x => x.ms), [180000, 180000]);
  assert.match(A.onYouText(A.initial()), /fingerless gloves; black nail polish; all your piercings in\./);
  // the gloves don't cover his nails: the polish changes with them on
  assert.deepEqual(A.plan(A.initial(), 'off polish', { art: L }).blocked, []);
  // a look kept before nails were a zone: his polish was on, and stays on
  const old = A.initial(); delete old.worn.nails; old.worn.neck = [];
  assert.equal(A.valid(old).ok, false);
  const up = A.upgrade(old);
  assert.deepEqual(A.valid(up), { ok: true });
  assert.deepEqual(up.worn.nails, { L: ['nails_black'], R: ['nails_black'] });
  assert.deepEqual(up.worn.neck, [], 'what he had changed stays changed');
  const cur = A.initial();
  assert.equal(A.upgrade(cur), cur, 'a look with every zone is kept as it is');
});

test('the words: ON YOU, the dress line, what he changed', () => {
  const L = art();
  const s = off(off(A.initial(), 'choker_plain'), 'gloves_fingerless', 'R');
  const t = A.onYouText(s, { art: L });
  assert.match(t, /^ON YOU \(now; §2 is your usual, this is what you've got on today\)\n- On: /);
  assert.match(t, /\n- Off: your plain black choker; your right fingerless glove\.$/);
  const dl = A.dressLine(s, L, false);
  assert.match(dl, /^- dress: off ITEM, on ITEM, \.\.\. in the order you'd do it/);
  assert.match(dl, /What goes on: choker, right glove\./);
  assert.doesNotMatch(dl, /What comes off now/, 'the left glove has no passed art under it');
  assert.equal(A.changesWords(['off:choker_plain', 'off:gloves_fingerless:R']), 'choker off, right glove off');
  assert.equal(A.logLine({ done: ['off:choker_plain'], end: 'done' }), 'choker off');
  assert.equal(A.logLine({ done: [], end: 'stopped' }), 'nothing changed (stopped partway)');
});

// his page's copy, against a server that does what serve.py does with rev
function fakeServer() {
  const S = { state: null, log: [], posts: [] };
  S.fetch = async (url, o) => {
    const b = JSON.parse(o.body);
    S.posts.push(b);
    const cur = S.state ? S.state.rev : 0;
    if (b.rev !== cur) return new Response(JSON.stringify({ error: 'rev', appearance: S.state }), { status: 409 });
    S.state = { ...b.state, rev: cur + 1 };
    if (b.entry) S.log.push(b.entry);
    return new Response(JSON.stringify({ appearance: S.state, entry: b.entry }), { status: 200 });
  };
  return S;
}
const flush = async (L) => { for (let i = 0; i < 20 && L._posting; i++) await L._posting; };

test('his page: dress, tick to done, every change written with rev; another page first wins; a remote change is followed', async () => {
  const S = fakeServer();
  let now = T0, drawn = 0;
  const L = new Look({ fetch: S.fetch, now: () => now, tabId: 'tabA', onChange: () => { drawn++; } });
  L.art = art();
  L.load({ appearance: null, appearanceLog: [] });
  const r = L.dress('off choker', now);
  assert.equal(r.steps.length, 1);
  await flush(L);
  assert.equal(S.state.rev, 1); assert.ok(S.state.doing);
  for (let i = 0; i < 12; i++) { now += 1000; L.tick(now); }
  await flush(L);
  assert.deepEqual(S.state.worn.neck, []);
  assert.equal(S.state.doing, null);
  assert.deepEqual(S.log.map(e => [e.end, e.done]), [['done', ['off:choker_plain']]]);
  assert.ok(drawn >= 2);
  // another page wrote first: what's on file holds here
  S.state = { ...A.initial(), rev: 7 };
  L.dress('on choker', now);
  await flush(L);
  assert.equal(L.rev, 7); assert.deepEqual(L.state.worn.neck, ['choker_plain']); assert.equal(L.state.doing, null);
  // a newer state from another page is taken; this page's own echo and older ones are not
  L.remote({ rev: 8, by: 'tabB', state: { ...off(A.initial(), 'choker_plain'), rev: 8 }, entry: null });
  assert.deepEqual(L.state.worn.neck, []);
  L.remote({ rev: 6, by: 'tabB', state: { ...A.initial(), rev: 6 } });
  assert.deepEqual(L.state.worn.neck, []);
});

test('his mind: the dress line and ON YOU in his system text; <do>dress</do> starts it, the tick finishes it, he hears "Done"', async () => {
  const S = fakeServer();
  let now = Date.now();
  let look = null;
  const t = setup({ replies: [
    { text: '<think>itchy.</think><do>dress: off choker</do><wait>60</wait>' },
    { text: '<think>better.</think><wait>60</wait>' },
  ], look: () => { look = new Look({ fetch: S.fetch, now: () => now, tabId: 'tabA' }); look.art = art(); look.load({}); return look; } });
  await t.mind.hear('hey'); await settle(t);
  const sys0 = t.sys(0);
  assert.match(sys0, /\n- dress: off ITEM, on ITEM, \.\.\. in the order you'd do it \("dress: off choker, off right glove"\)\. What comes off now: choker, right glove\./);
  assert.match(sys0, /\nON YOU \(now; §2 is your usual, this is what you've got on today\)\n- On: plain black choker; /);
  assert.ok(look.doing, 'underway');
  assert.ok(t.body.log.some(x => x[0] === 'beat' && x[1] === 'hands'));
  for (let i = 0; i < 13; i++) { now += 1000; t.mind.tick(now); }
  assert.equal(look.doing, false);
  assert.deepEqual(look.state.worn.neck, []);
  await t.mind.hear('you good?'); await settle(t);
  assert.match(t.lastUser(1), /\[Done: choker off\.\]/);
  assert.match(t.sys(1), /\n- Off: your plain black choker\.\n/);
  assert.match(t.sys(1), /YOUR LOOK, LATELY \(what you changed\): .* choker off/);
});

test('his mind: what can\'t come off just stays on, nothing said; under 18 here, the same; no body, no dress line', async () => {
  const S = fakeServer();
  let look = null;
  const t = setup({ replies: [
    { text: '<think>hot.</think><do>dress: off boots, off jeans</do><wait>60</wait>' },
    { text: '<think>k.</think><wait>60</wait>' },
  ], look: () => { look = new Look({ fetch: S.fetch, tabId: 'tabA' }); look.art = art(); look.load({}); return look; } });
  await t.mind.hear('hey'); await settle(t);
  assert.equal(look.doing, false);
  await t.mind.hear('so'); await settle(t);
  assert.doesNotMatch(t.lastUser(1), /boots|jeans|can't|cannot/i);
  assert.equal(S.posts.length, 0);
  // somebody under 18: the choker stays on and nothing is offered
  let look2 = null;
  const t2 = setup({ replies: [{ text: '<think>ok.</think><do>dress: off choker</do><wait>60</wait>' }],
    look: () => { look2 = new Look({ fetch: S.fetch, tabId: 'tabB', hold: () => true }); look2.art = art(); look2.load({}); return look2; } });
  await t2.mind.hear('hey'); await settle(t2);
  assert.equal(look2.doing, false);
  assert.doesNotMatch(t2.sys(0), /\n- dress:/);
  // the body not hooked up: no dress line, and a dress is held with the plain bracket
  const t3 = setup({ manifest: manifestObj(['CONTINUOUS MIC']), replies: [{ text: '<think>ok.</think><wait>60</wait>' }],
    look: () => { const l = new Look({ fetch: S.fetch }); l.art = art(); l.load({}); return l; } });
  await t3.mind.hear('hey'); await settle(t3);
  assert.doesNotMatch(t3.sys(0), /\n- dress:/);
  assert.match(t3.sys(0), /\nON YOU \(now;/);
});

test('honesty: "gonna get changed" is his when clothes of his can change; "get dressed" when something can go back on; a shower out there still isn\'t', async () => {
  const no = checkSpeech('Hang on, gonna get changed.', { manifest: manifestObj() });
  assert.equal(no.drop, true);
  assert.equal(no.violations.find(v => v.kind === 'claim').claimKey, 'LOOK');
  assert.equal(checkSpeech('Hang on, gonna get changed.', { manifest: manifestObj(), dressing: true }).drop, false);
  assert.equal(checkSpeech("Let me change my clothes.", { manifest: manifestObj(), dressing: true }).drop, false);
  const off = checkSpeech('Hang on, gonna get changed.', { manifest: manifestObj(), honesty: false });
  assert.equal(off.drop, false, 'with the honesty checks off it is only noted');
  assert.ok(off.violations.some(v => v.claimKey === 'LOOK' && v.unchecked));
  assert.equal(checkSpeech("I'd get changed if I could.", { manifest: manifestObj() }).drop, false, 'a wish');
  const shower = checkSpeech('Gonna go shower real quick.', { manifest: manifestObj(), dressing: true });
  assert.equal(shower.violations.find(v => v.kind === 'claim').claimKey, 'SPACE');
  // what the words need: "changed" / "undressed" clothes on his torso or legs that can change; "dressed" something to put on
  const d = { change: false, on: true };
  assert.equal(checkSpeech('Hang on, gonna get changed.', { manifest: manifestObj(), dressing: d }).drop, true);
  assert.equal(checkSpeech("I'm gonna get undressed.", { manifest: manifestObj(), dressing: d }).drop, true);
  assert.equal(checkSpeech('Gonna get dressed.', { manifest: manifestObj(), dressing: d }).drop, false);
  assert.equal(checkSpeech('Gonna get dressed.', { manifest: manifestObj(), dressing: { change: false, on: false } }).drop, true);
  assert.equal(checkSpeech('Hang on, gonna get changed.', { manifest: manifestObj(), dressing: { change: true, on: false } }).drop, false);
  // in his mind: only his choker and a glove can come off, so "gonna get changed" is held back even as he reaches for
  // the choker; with the tee's art under it there, it goes out; with no body art, it is held back
  const S = fakeServer();
  const t = setup({ replies: [{ text: '<think>itchy.</think><say>Hang on, gonna get changed.</say><do>dress: off choker</do><wait>60</wait>' }],
    look: () => { const l = new Look({ fetch: S.fetch, tabId: 'tabA' }); l.art = art(); l.load({}); return l; } });
  assert.deepEqual(t.mind._canDress(), { change: false, on: false });
  await t.mind.hear('hey'); await settle(t);
  assert.ok(!said(t).some(x => /gonna get changed/.test(x)), JSON.stringify(said(t)));
  const teeArt = () => { const a = art(); a.under.torso_under.status = 'passed'; return a; };
  const tT = setup({ replies: [{ text: '<think>hot.</think><say>Hang on, gonna get changed.</say><wait>60</wait>' }],
    look: () => { const l = new Look({ fetch: S.fetch, tabId: 'tabT' }); l.art = teeArt(); l.load({}); return l; } });
  assert.equal(tT.mind._canDress().change, true);
  await tT.mind.hear('hey'); await settle(tT);
  assert.ok(said(tT).some(x => /gonna get changed/.test(x)), JSON.stringify(said(tT)));
  // somebody under 18 at the phone: nothing of his usual comes off, so not "changed" either
  const tH = setup({ replies: [], look: () => { const l = new Look({ fetch: S.fetch, tabId: 'tabH', hold: () => true }); l.art = teeArt(); l.load({}); return l; } });
  assert.equal(tH.mind._canDress().change, false);
  // the choker off: "get dressed" is his (it can go back on)
  const tD = setup({ replies: [], look: () => { const l = new Look({ fetch: S.fetch, tabId: 'tabD' }); l.art = art(); l.load({ appearance: A.withChange(A.initial(), { op: 'off', id: 'choker_plain' }) }); return l; } });
  assert.deepEqual(tD.mind._canDress(), { change: false, on: true });
  const t2 = setup({ replies: [{ text: '<think>itchy.</think><say>Hang on, gonna get changed.</say><wait>60</wait>' }],
    look: () => { const l = new Look({ fetch: S.fetch, tabId: 'tabB' }); l.art = null; l.load({}); return l; } });
  assert.deepEqual(t2.mind._canDress(), { change: false, on: false });
  await t2.mind.hear('hey'); await settle(t2);
  assert.ok(!said(t2).some(x => /gonna get changed/.test(x)), JSON.stringify(said(t2)));
});

test('his mind: somebody under 18 at the phone, he is told once that his usual stays on; their own words hold it too', async () => {
  const S = fakeServer();
  let minor = true, now = T0;
  const t = setup({ replies: [{ text: '<think>ok.</think><wait>60</wait>' }, { text: '<think>ok.</think><wait>60</wait>' }, { text: '<think>ok.</think><wait>60</wait>' }],
    look: () => { const l = new Look({ fetch: S.fetch, now: () => now, tabId: 'tabA', hold: () => minor }); l.art = art(); l.load({}); return l; } });
  // every bracket he got so far (a moment of his own can come in between)
  const told = () => t.B.chats.filter(c => c.body.messages.filter(x => x.role === 'user').at(-1).content.includes(HOLD_LINE)).length;
  t.mind.tick(now += 1000); t.mind.tick(now += 1000);
  await t.mind.hear('hey'); await settle(t);
  assert.equal(told(), 1);
  t.mind.tick(now += 1000);
  await t.mind.hear('so'); await settle(t);
  assert.equal(told(), 1, 'once');
  // they've gone, then somebody under 18 again: told again
  minor = false; t.mind.tick(now += 1000);
  minor = true; t.mind.tick(now += 1000);
  await t.mind.hear('yo'); await settle(t);
  assert.equal(told(), 2);
  // no art that can change: nothing to tell
  const t2 = setup({ replies: [{ text: '<think>ok.</think><wait>60</wait>' }],
    look: () => { const l = new Look({ fetch: S.fetch, tabId: 'tabB', hold: () => true }); l.art = null; l.load({}); return l; } });
  t2.mind.tick(Date.now());
  await t2.mind.hear('hey'); await settle(t2);
  assert.ok(!t2.lastUser(0).includes(HOLD_LINE));
  // the turn's own words say under 18 (nothing on record yet): the choker stays on
  let look3 = null;
  const t3 = setup({ replies: [{ text: '<think>ok.</think><do>dress: off choker</do><wait>60</wait>' }],
    look: () => { look3 = new Look({ fetch: S.fetch, tabId: 'tabC', hold: () => false }); look3.art = art(); look3.load({}); return look3; } });
  t3.mind._kidMinor = () => true;
  await t3.mind.hear("i'm 15 lol"); await settle(t3);
  assert.equal(look3.doing, false);
  assert.deepEqual(look3.state.worn.neck, ['choker_plain']);
});

test('his mind: asleep or paused, an act underway ends where it got to', () => {
  const S = fakeServer();
  let now = T0;
  const t = setup({ look: () => { const l = new Look({ fetch: S.fetch, now: () => now, tabId: 'tabA' }); l.art = art(); l.load({}); return l; } });
  t.mind.look.dress('off choker, off right glove', now);
  for (let i = 0; i < 13; i++) { now += 1000; t.mind.tick(now); }
  assert.deepEqual(t.mind.look.state.worn.neck, []);
  t.life.sleep(now);
  now += 1000; t.mind.tick(now);
  assert.equal(t.mind.look.doing, false);
  assert.deepEqual(t.mind.look.log.at(-1).end, 'stopped');
  assert.deepEqual(t.mind.look.state.worn.hands.R, ['gloves_fingerless']);
});

test('records: YOUR LOOK, LATELY shows the last changes; nothing when there are none', () => {
  const at = (m) => new Date(T0 + m * MIN).toISOString();
  const R = { self: { appearanceLog: [{ at: at(0), done: ['off:choker_plain'], end: 'done' }, { at: at(5), done: ['on:choker_plain'], end: 'done' }] }, autobiography: [] };
  assert.match(recordsBlock(R, {}, T0 + 10 * MIN), /YOUR LOOK, LATELY \(what you changed\): .*choker off · .*choker back on/);
  assert.doesNotMatch(recordsBlock({ self: {}, autobiography: [] }, {}, T0), /YOUR LOOK/);
  // (merge with alive3, whose V6 order leaves the RECORDS block out when nothing is on record) what he changed counts
  assert.equal(recordsEmpty(R, {}, { now: T0 + 10 * MIN }), false);
  assert.equal(recordsEmpty({ self: {}, autobiography: [] }, {}, { now: T0 }), true);
});

test('the runtime block without a look is the same text as before it existed', () => {
  const a = runtimeBlock({ manifestText: '[x] TEMP BODY (2D)', house: houseObj(), current: {} });
  const b = runtimeBlock({ manifestText: '[x] TEMP BODY (2D)', house: houseObj(), current: {}, look: null });
  assert.equal(a, b);
  assert.doesNotMatch(a, /ON YOU|- dress:/);
});

test('a layered body with nothing that comes off yet: ON YOU says what that body has on (zipped), and no dress line', () => {
  const t = [[0, 0, 0, 0, 0]];
  const none = { v: 1, order: ['skin', 'choker', 'jeans'], parts: { skin: { tiles: t }, choker: { tiles: t }, jeans: { tiles: t }, neck_u: { tiles: [], slot: true } },
    items: { choker_plain: { parts: ['choker'], reveals: ['neck_under'] }, jeans_ripped: { parts: ['jeans'], reveals: ['lower_full'] } },
    under: { neck_under: { parts: ['neck_u'], status: 'built' }, lower_full: { parts: [], status: 'slot' } } };
  assert.equal(A.changeable(none), false);
  const rt = runtimeBlock({ manifestText: '[x] TEMP BODY (2D)', house: houseObj(), current: {}, look: { state: A.initial(), art: none, hold: false } });
  assert.match(rt, /\nON YOU \(now;[^\n]*\n- On: plain black choker; [^\n]*the ripped glossy jeans, zipped/);
  assert.doesNotMatch(rt, /- dress:/);
  // no layers (the one picture): the block stays as it was before looks existed
  const one = runtimeBlock({ manifestText: '[x] TEMP BODY (2D)', house: houseObj(), current: {}, look: { state: A.initial(), art: null, hold: false } });
  assert.doesNotMatch(one, /ON YOU|- dress:/);
});

test('drawState: a face piece goes on the face canvas and its own body part into the body picture; out, neither', () => {
  const t = [[0, 0, 0, 0, 0]];
  const a = { v: 1, order: ['skin', 'p_septum_body'], parts: { skin: { tiles: t }, p_septum_body: { tiles: t } }, body: ['skin'],
    items: { p_septum: { face: true, parts: ['p_septum_body'], reveals: ['under_septum'] } },
    face: { p_septum: { sprite: 'x.png' } }, under: { under_septum: { parts: [], status: 'passed' } } };
  const on = A.drawState(A.initial(), a, false);
  assert.deepEqual(on.parts, ['skin', 'p_septum_body']);
  assert.deepEqual(on.face, ['p_septum']);
  const out = A.drawState(off(A.initial(), 'p_septum'), a, false);
  assert.deepEqual(out.parts, ['skin']);
  assert.deepEqual(out.face, []);
});

// --- the fixes after review (9 Dec) -----------------------------------------------------------------------------------

test('his set: everything that comes off goes back on (a slot part such as the choker\'s shadow never holds it), off then on', { skip: !REAL && 'no layers in rig.json' }, () => {
  for (const id of Object.keys(WARDROBE.items)) {
    for (const side of WARDROBE.sided.includes(WARDROBE.items[id].zone) ? ['L', 'R'] : [null]) {
      if (!A.removable(id, REAL, side)) continue;
      assert.equal(A.wearable(id, REAL, side), true, `${id}:${side} comes off, so it goes back on`);
      // (a sock with its boot off first)
      const base = id === 'socks_black' ? off(A.initial(), 'boots_combat', side) : A.initial();
      const o = A.plan(base, `off ${side ? (side === 'L' ? 'left ' : 'right ') : ''}${WARDROBE.items[id].words[0]}`, { art: REAL });
      const st = A.withChange(base, { op: 'off', id, side });
      const back = A.plan(st, `on ${side ? (side === 'L' ? 'left ' : 'right ') : ''}${WARDROBE.items[id].words[0]}`, { art: REAL });
      assert.ok(o.steps.some(x => x.id === id), `${id}:${side} off: ${JSON.stringify(o)}`);
      assert.deepEqual(back.steps.map(x => [x.op, x.id, x.side]), [['on', id, side]], `${id}:${side} on: ${JSON.stringify(back)}`);
    }
  }
  // the choker off: the dress line offers it back
  assert.match(A.dressLine(off(A.initial(), 'choker_plain'), REAL, false), /What goes on: choker\./);
  // and everything off: all of it is offered back, and nothing that never came off
  const dl = A.dressLine(allOff(), REAL, false);
  assert.match(dl, /What goes on: choker, socks, boots, gloves, nail polish, septum, brow bar, right vampire bite, left vampire bite, helix, mid hoop, left lobe hoop, rim hoop, right lobe hoop, navel bar\./);
  // an item whose drawn parts are all slots is not worn (the tank has no art)
  assert.equal(A.wearable('undershirt_black', REAL), false);
  assert.equal(A.wearable('briefs_black', REAL), false);
});

test('a kept state the art can\'t show is read as it is drawn: the tee on, the fly zipped, no tank, an act with a step it can\'t do ends', { skip: !REAL && 'no layers in rig.json' }, () => {
  let st = off(off(A.initial(), 'tee_erase'), 'choker_plain');
  st.opts = { jeans_ripped: { fly: 'open' } };
  st.worn.torso = ['undershirt_black'];
  st.doing = { act: 'dress', line: 'off jeans', steps: [{ op: 'off', id: 'jeans_ripped', side: null, ms: 60000 }], i: 0, leftMs: 1, startedAt: 1, lastTick: 1, tickBy: 't', done: [] };
  assert.equal(A.valid(st).ok, true);
  const n = A.normalize(st, REAL);
  assert.equal(n.changed, true);
  assert.deepEqual(n.state.worn.torso, ['tee_erase']);
  assert.deepEqual(n.state.worn.neck, [], 'the choker stays off: its art passed');
  assert.deepEqual(n.state.opts, { jeans_ripped: { fly: 'shut' } });
  assert.equal(n.state.doing, null);
  assert.equal(A.normalize(A.initial(), REAL).changed, false);
  // with somebody under 18 at the phone (a restore), his usual back on
  assert.deepEqual(A.normalize(off(A.initial(), 'choker_plain'), REAL, true).state.worn.neck, ['choker_plain']);
  // his page reads it that way when his body's art is there, and as kept when it isn't
  const L = new Look({ fetch: fakeServer().fetch });
  L.art = REAL; L.load({ appearance: st });
  assert.deepEqual(L.state.worn.torso, ['tee_erase']);
  assert.match(L.onYou(), /the ripped glossy jeans, zipped/);
  const L2 = new Look({ fetch: fakeServer().fetch });
  L2.art = null; L2.load({ appearance: st });
  assert.deepEqual(L2.state.worn.torso, ['undershirt_black']);
  // a fly line is held with nothing said (no art of it)
  assert.deepEqual(A.plan(A.initial(), 'open fly', { art: REAL }).held.map(h => [h.op, h.why]), [['opt', 'art']]);
  assert.equal(A.optOk(REAL, 'jeans_ripped', 'fly', 'open'), false);
  assert.equal(A.optOk(REAL, 'jeans_ripped', 'fly', 'shut'), true);
});

test('ON YOU says what the screen shows when that isn\'t what he has on (the one picture after a failed compose)', { skip: !REAL && 'no layers in rig.json' }, () => {
  const faceOnly = { ...REAL, parts: null, items: Object.fromEntries(Object.entries(REAL.items).filter(([, a]) => a.face)) };
  const st = off(off(A.initial(), 'choker_plain'), 'gloves_fingerless', 'R');
  const t = A.onYouText(st, { art: faceOnly });
  assert.match(t, /\n- Off: your plain black choker; your right fingerless glove\.\n- On the screen: plain black choker; /);
  assert.match(A.mirrorClause(A.shownState(st, faceOnly)), /plain black choker/);
  // drawn as he has it: no such line
  assert.doesNotMatch(A.onYouText(st, { art: REAL }), /On the screen/);
  // with face-only art nothing of his body comes off, and nothing is offered
  assert.equal(A.removable('choker_plain', faceOnly), false);
});

test('forget everything: the page drops what he changed and ends an act; what he has on is read back from the server', async () => {
  const S = fakeServer();
  let now = T0;
  const L = new Look({ fetch: async (u, o) => (u === '/api/self' ? new Response(JSON.stringify({ appearance: S.state, appearanceLog: [] }), { status: 200 }) : S.fetch(u, o)), now: () => now, tabId: 'tabA' });
  L.art = art();
  L.load({ appearance: null, appearanceLog: [{ at: new Date(T0).toISOString(), done: ['off:choker_plain'], end: 'done' }] });
  L.dress('off right glove', now);
  await flush(L);
  assert.ok(L.doing && L.log.length === 1);
  // the server's forget: the act ends there too, the log is cleared
  S.state = { ...S.state, doing: null, rev: S.state.rev + 1 };
  await L.forget();
  assert.deepEqual([L.log.length, L._entries.length, L.doing, L.rev], [0, 0, false, S.state.rev]);
  for (let i = 0; i < 20; i++) { now += 1000; L.tick(now); }
  await flush(L);
  assert.deepEqual(L.state.worn.hands.R, ['gloves_fingerless'], 'the glove stayed on: the act ended');
});

test('his mind: after forget everything, YOUR LOOK, LATELY is gone from his records on the next turn', async () => {
  const S = fakeServer();
  let now = Date.now(), look = null;
  const t = setup({ replies: [
    { text: '<think>itchy.</think><do>dress: off choker</do><wait>60</wait>' },
    { text: '<think>ok.</think><wait>60</wait>' },
    { text: '<think>ok.</think><wait>60</wait>' },
  ], look: () => { look = new Look({ fetch: S.fetch, now: () => now, tabId: 'A' }); look.art = art(); look.load({}); return look; } });
  await t.mind.hear('hey'); await settle(t);
  for (let i = 0; i < 20; i++) { now += 1000; t.mind.tick(now); }
  await t.mind.hear('done?'); await settle(t);
  assert.match(t.sys(1), /YOUR LOOK, LATELY/);
  t.mind.notice({ source: 'house', kind: 'house.forget', data: { scope: 'all', by: 'owner' } });
  await t.mind.hear('hi again'); await settle(t);
  assert.doesNotMatch(t.sys(2), /YOUR LOOK, LATELY/);
  assert.deepEqual(look.state.worn.neck, [], 'what he has on stays');
});

test('what he can say he\'s about to do follows what can change (dressCan)', () => {
  const a = art();
  assert.deepEqual(A.dressCan(A.initial(), a), { change: false, on: false });
  assert.deepEqual(A.dressCan(off(A.initial(), 'choker_plain'), a), { change: false, on: true });
  assert.deepEqual(A.dressCan(off(A.initial(), 'p_septum'), a), { change: false, on: false }, 'a stud is not clothes');
  const teeA = art(); teeA.under.torso_under.status = 'passed';
  assert.deepEqual(A.dressCan(A.initial(), teeA), { change: true, on: false });
  assert.deepEqual(A.dressCan(A.initial(), teeA, { hold: true }), { change: false, on: false });
  assert.deepEqual(A.dressCan(A.initial(), null, { steps: [{ op: 'on', id: 'tee_erase' }] }), { change: true, on: true });
});

// a3fix ----------------------------------------------------------------------------------------------------------
// the kid-guard window: the page's own minor flag holds its own look writes before the server has the flag (js/people.js
// saves it at once too); the same hold the house gives (serve.py look_post: 409 hold), with nothing sent
test('a3fix: somebody under 18 flagged on this page only: a write taking off part of his usual is held here, nothing sent; other writes still go', async () => {
  const S = fakeServer();
  let minor = false, now = T0;
  const L = new Look({ fetch: S.fetch, now: () => now, tabId: 'tabA', hold: () => minor });
  L.art = art();
  L.load({ appearance: null, appearanceLog: [] });
  // the glove came off on this page a moment before the flag (an act that was underway): the flag lands, then the write
  L.state = A.withChange(L.state, { op: 'off', id: 'gloves_fingerless', side: 'R' });
  minor = true;
  assert.equal(A.holdBreak(A.initial(), L.state), true, 'the house would answer 409 hold');
  assert.equal(await L.persist(true), true);
  assert.equal(S.posts.length, 0, 'nothing sent');
  assert.deepEqual(L.state.worn.hands.R, ['gloves_fingerless'], 'what the server has stays');
  assert.equal(L._dirty, false);
  // the fly (an option) is held the same way
  L.state = { ...L.state, opts: { jeans_ripped: { fly: 'open' } } };
  await L.persist(true);
  assert.equal(S.posts.length, 0);
  assert.equal(L.state.opts.jeans_ripped.fly, 'shut');
  // putting something back on is no break of the hold: it goes
  const S2 = fakeServer();
  const L2 = new Look({ fetch: S2.fetch, now: () => now, tabId: 'tabB', hold: () => true });
  L2.art = art();
  L2.load({ appearance: off(A.initial(), 'choker_plain') });
  L2.state = A.withChange(L2.state, { op: 'on', id: 'choker_plain' });
  await L2.persist(true);
  assert.equal(S2.posts.length, 1);
  assert.deepEqual(S2.state.worn.neck, ['choker_plain']);
  // with nobody under 18 here the same glove write goes to the server
  minor = false;
  L.state = A.withChange(L.state, { op: 'off', id: 'gloves_fingerless', side: 'R' });
  await L.persist(true); await flush(L);
  assert.equal(S.posts.length, 1);
  assert.deepEqual(S.state.worn.hands.R, []);
  // and the page's base follows the server: under the hold now, putting it back on goes; taking off the other is held
  minor = true;
  L.state = A.withChange(L.state, { op: 'off', id: 'choker_plain' });
  await L.persist(true);
  assert.equal(S.posts.length, 1, 'held');
  assert.deepEqual(L.state.worn.neck, ['choker_plain']);
  assert.deepEqual(L.state.worn.hands.R, [], 'what the server has (the glove off) stays as it is');
});

// the kit hook (V12 M15): "these boots" about his own is checked against what he has on now when the page has his look;
// with no look (the runner, the app closed) doc §2's KIT is the fallback
test('a3fix: kit from his look: with his boots off, "these boots" is a claim like any other thing he isn\'t wearing; with them on it is his', async () => {
  const { KIT } = await import('../../../js/self.js');
  const S = fakeServer();
  const bootsArt = () => art({ boots: 'passed' });
  const mk = (appearance, replies = []) => setup({ replies, look: () => { const l = new Look({ fetch: S.fetch, tabId: 'tabK' }); l.art = bootsArt(); l.load({ appearance }); return l; } });
  const bootsOff = A.withChange(A.initial(), { op: 'off', id: 'boots_combat' });
  const tOff = mk(bootsOff), tOn = mk(A.initial());
  assert.deepEqual(tOff.mind.look.state.worn.feet, { L: ['socks_black'], R: ['socks_black'] }, 'the art shows his boots off');
  const kOff = tOff.mind._speechCtx().kit, kOn = tOn.mind._speechCtx().kit;
  assert.doesNotMatch(kOff, /\bboots?\b|\bshoes?\b/);
  assert.match(kOn, /\bboots\b/);
  const ctx = (t) => ({ manifest: manifestObj(), ...t.mind._speechCtx() });
  for (const [mine, other] of [['love these boots', 'love these sneakers'], ['These boots look sick.', 'These sneakers look sick.'],
    ['nice boots', 'nice sneakers'], ['Cute boots, right?', 'Cute sneakers, right?']]) {
    // boots off: the same answer as a thing he never has on, by the existing claim rules
    const a = checkSpeech(mine, ctx(tOff)), b = checkSpeech(other, ctx(tOff));
    assert.equal(a.drop, b.drop, mine);
    assert.deepEqual(a.claims.map(c => [c.key, c.allowed]), b.claims.map(c => [c.key, c.allowed]), mine);
    // boots on: his own
    const c = checkSpeech(mine, ctx(tOn));
    assert.equal(c.drop, false, mine);
    assert.ok(c.claims.every(x => x.allowed), mine);
  }
  assert.equal(checkSpeech('These boots look sick.', ctx(tOff)).drop, true, 'a bare claim about boots he has off is held');
  assert.equal(checkSpeech('love these boots', ctx(tOff)).drop, false, '"love these boots" is no claim under the rules (said either way)');
  // the socks are still on: "these socks" stays his
  assert.equal(checkSpeech('These socks look sick.', ctx(tOff)).drop, false);
  // through his mouth: off, the bare boots line isn't said; on, it is
  const sOff = mk(bootsOff, [{ text: '<think>hm.</think><say>These boots look sick.</say><wait>60</wait>' }]);
  await sOff.mind.hear('hey'); await settle(sOff);
  assert.ok(!said(sOff).some(x => /boots/.test(x)), JSON.stringify(said(sOff)));
  const sOn = mk(A.initial(), [{ text: '<think>hm.</think><say>These boots look sick.</say><wait>60</wait>' }]);
  await sOn.mind.hear('hey'); await settle(sOn);
  assert.ok(said(sOn).some(x => /These boots look sick/.test(x)), JSON.stringify(said(sOn)));
  // no look (the runner): doc §2's KIT, as before
  const tNo = setup({ replies: [] });
  assert.equal(tNo.mind._speechCtx().kit, KIT);
  assert.equal(checkSpeech('These boots look sick.', { manifest: manifestObj(), ...tNo.mind._speechCtx() }).drop, false);
});
