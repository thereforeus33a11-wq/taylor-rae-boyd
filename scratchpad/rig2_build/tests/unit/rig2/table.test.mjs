// node --test tests/unit/rig2/table.test.mjs -- his limits table, js/rig2/limits.json (R0, ARTICULATION_SPEC §3.4 group A).
// A1 every channel is well formed, and Comfort holds his rests and every non-effort pose of §5.7. A2 the JSON agrees
// with the spec's own rows, number by number. A3 his two sides have the same limits. A4 face millimetres and eye
// values match their pixels. Plus the lead decisions of §12 (drawing caps labelled, Fishman recorded, the mouth caps,
// his hip and straight-leg values, no hypermobility, no dominant hand) and the house rules for every rig2 file.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import path from 'node:path';
import { loadTable, TABLE_PATH, ROOT, specText, row, SPEC_PATH } from './lib/table.mjs';
import { createGovernor, compileLimits } from '../../../js/rig2/limits.js';
import { limitsText } from '../../../tools/rig2/make_limits.mjs';

const T = loadTable();
const byId = new Map(T.channels.map((c) => [c.id, c]));
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(a), Math.abs(b));

test('the table is what its maker writes, byte for byte (the JSON never drifts from tools/rig2/make_limits.mjs)', () => {
  assert.equal(readFileSync(TABLE_PATH, 'utf8'), limitsText());
});

test('A1: every channel has min < max, rest and art inside the range and inside Comfort, both speed caps, a draw label, a source', () => {
  const ids = new Set();
  for (const c of T.channels) {
    assert.ok(!ids.has(c.id), `${c.id} twice`); ids.add(c.id);
    assert.ok(c.min < c.max, `${c.id}: min < max`);
    for (const k of ['rest', 'art']) assert.ok(c[k] >= c.min && c[k] <= c.max, `${c.id}: ${k} ${c[k]} inside [${c.min}, ${c.max}]`);
    assert.ok(Array.isArray(c.comfort) && c.comfort.length === 2, `${c.id}: comfort`);
    const [lo, hi] = c.comfort;
    assert.ok(lo >= c.min && hi <= c.max && lo <= hi, `${c.id}: comfort inside the range`);
    for (const k of ['rest', 'art']) assert.ok(c[k] >= lo && c[k] <= hi, `${c.id}: ${k} inside Comfort`);
    // both speed caps > 0, except an aging amount (§12.13): forward only, in group aging, vDown 0 and vUp > 0
    if (c.forwardOnly) assert.ok(c.group === 'aging' && c.vUp > 0 && Number.isFinite(c.vUp) && c.vDown === 0, `${c.id}: forward only, vUp > 0 and vDown 0`);
    else assert.ok(c.vUp > 0 && c.vDown > 0 && Number.isFinite(c.vUp) && Number.isFinite(c.vDown), `${c.id}: speed caps`);
    assert.ok(['R', 'F', 'P', 'V', 'X'].includes(c.draw), `${c.id}: draw label`);
    assert.ok(['V', 'T', 'E'].includes(c.conf), `${c.id}: confidence code`);
    assert.ok(Array.isArray(c.src) && c.src.length && c.src.every((s) => s.sec && s.row), `${c.id}: source section and row`);
    assert.ok(['au', 'D', 'deg', 'mm', 'px', 'layer'].includes(c.unit), `${c.id}: unit`);
    if (c.maxActive !== undefined) assert.ok(c.maxActive <= c.max && hi <= c.maxActive, `${c.id}: active cap between Comfort and the hard cap`);
    if (c.min2d !== undefined || c.max2d !== undefined) {
      assert.ok(c.min2d >= c.min && c.max2d <= c.max, `${c.id}: the 2D cap is inside the human cap`);
      assert.match(c.drawing, /drawing limit, not a human one/, `${c.id}: the 2D cap is labelled a drawing limit`);
      assert.ok(c.art >= c.min2d && c.art <= c.max2d, `${c.id}: art inside the drawing cap`);
    }
  }
  assert.ok(T.channels.length >= 140, `${T.channels.length} channels`);
  // every derived quantity and constraint names real things
  assert.doesNotThrow(() => compileLimits(T));
});

test('A1: the art pose (each eye and mouth pick) and the anatomical rest pass every constraint', () => {
  for (const picks of [['E1', 'MA'], ['E1', 'MB'], ['E2', 'MA'], ['E2', 'MB'], []]) {
    const pick = {};
    for (const p of picks) for (const [k, v] of Object.entries(T.meta.artPicks[p])) if (k !== 'note') pick[k] = v;
    for (const [id, v] of Object.entries(pick)) { const c = byId.get(id); assert.ok(v >= c.comfort[0] && v <= c.comfort[1], `${picks}: ${id} inside Comfort`); }
    for (const start of ['art', 'rest']) {
      const g = createGovernor(T, { pick: start === 'art' ? pick : undefined, start });
      g.constraints.forEach((c, k) => assert.ok(g.margin(k, g.applied) >= 0, `${start} ${picks}: ${c.id} holds (${g.margin(k, g.applied)})`));
    }
  }
});

// §5.7: every pose, as joint targets (his left side; the right has the same limits, A3). Where the spec gives a span the
// far end is used, and a side-to-side span is checked at both ends. Channels a pose does not name stay at the art value.
// Every finger a pose names gets its tip joint too, by the tie DIP = ⅔ PIP (§2.15), and every hand pose names the thumb:
// §12.6 keeps thumb Comfort at Hume's values (MP 21°, IP 18°) and relies on this test to catch any pose that needs more.
// Thumb and curl numbers the spec does not give are estimates (E) from each pose's words, noted beside it, and §5.7 says
// how to pick them: "Numbers are E: chosen inside Comfort unless the pose is marked effort". So every E number here is
// inside Comfort; only the spec's own numbers can need EFFORT, and then the pose says why it is effort.
const FINGERS = ['index', 'middle', 'ring', 'little'];
const fingers = (mcp, pip, which = FINGERS, s = 'L') => Object.fromEntries(which.flatMap((f) => [
  [`fingerMCP_${f}_${s}`, mcp], [`fingerPIP_${f}_${s}`, pip], [`fingerDIP_${f}_${s}`, (pip * 2) / 3]]));
const thumb = (abd, flex, mp, ip, s = 'L') => ({ [`thumbCMCAbd_${s}`]: abd, [`thumbCMCFlex_${s}`]: flex, [`thumbMP_${s}`]: mp, [`thumbIP_${s}`]: ip });
const THUMB_RELAXED = thumb(20, 10, 10, 10); // E: a relaxed thumb rests a little away from the palm and lightly bent
const handOnHip = (s) => ({ [`shoulderAbd_${s}`]: 50, [`shoulderRot_${s}`]: -40, [`elbowFlex_${s}`]: 100, [`forearmSup_${s}`]: 0, [`wristFlex_${s}`]: -20,
  [`wristDev_${s}`]: 10, ...fingers(20, 20, FINGERS, s), ...thumb(45, 0, 5, 0, s) }); // thumb back round the crest, nearly straight (E)
// index straight, the others curled (a painted variant, V) as far as Comfort goes: MCP 60, PIP 60, DIP 40; the thumb
// laid over the middle finger, bent at its base (40, the whole base bend) more than at MP 20 and tip 15 (E)
const POINT_HAND = { ...fingers(0, 0, ['index']), ...fingers(60, 60, ['middle', 'ring', 'little']), ...thumb(20, 40, 20, 15) };
const POSES = {
  'art rest': {},
  'relaxed stand': { shoulderAbd_L: 18, elbowFlex_L: 15, ...THUMB_RELAXED },
  contrapposto: { pelvisShift: 60, pelvisDrop: 5, kneeFlex_R: 15, trunkSide: 4, clavElev_L: 3, neckRoll: -5 },
  'weight shift': { pelvisShift: -60, pelvisDrop: -5, kneeFlex_L: 15, trunkSide: -4, clavElev_R: 3, neckRoll: 5 },
  'hip popped': { pelvisShift: 80, pelvisDrop: 8, kneeFlex_R: 15 },
  'feet planted wide': { hipAbd_L: 10, hipAbd_R: 10, kneeFlex_L: 0 },
  'knees together, one foot rolled': { hipAbd_L: -5, hipRot_L: -10, ankleInv_L: 15, kneeFlex_L: 5 },
  'thighs pressed': { hipRot_L: -10, hipRot_R: -10, hipAbd_L: -3, hipAbd_R: -3 },
  slump: { trunkFlex: 8, clavProt_L: 10, clavElev_L: -5, neckPitch: 10 },
  'chin up, chest out': { neckPitch: -15, trunkFlex: -5, clavProt_L: -10 },
  'lean in': { trunkFlex: 10, neckPitch: -5 },
  'turn away': { neckYaw: 20, trunkTwist: 10 },
  'hand on hip': handOnHip('L'),
  'both hands on hips': { ...handOnHip('L'), ...handOnHip('R') },
  'arms crossed': { shoulderFlex_L: 25, shoulderRot_L: -60, elbowFlex_L: 110, ...fingers(30, 40), ...thumb(40, 15, 15, 10) }, // thumb round the upper arm (E)
  'hand in a back pocket': { shoulderFlex_L: -20, shoulderRot_L: -45, elbowFlex_L: 60, ...THUMB_RELAXED },
  'thumb in the belt': { shoulderAbd_L: 20, elbowFlex_L: 70, ...fingers(20, 30), ...thumb(30, 35, 20, 15) }, // the thumb hooks over the belt from its base (35 of 40) and MP 20, the tip only 15 (E)
  'hand at the choker (pinch)': { shoulderFlex_L: 30, shoulderAbd_L: -10, elbowFlex_L: 135, wristFlex_L: 10, ...fingers(45, 50, ['index']), ...fingers(30, 40, ['middle', 'ring', 'little']), ...thumb(40, 30, 20, 15) }, // a pad pinch on a spike, thumb tip 15 (E)
  'hand at the neck (fingertips)': { shoulderFlex_L: 30, shoulderAbd_L: -10, elbowFlex_L: 135, wristFlex_L: 10, ...fingers(20, 20), ...THUMB_RELAXED },
  'fingers on the hem': { shoulderAbd_L: 15, shoulderFlex_L: 15, elbowFlex_L: 90, ...fingers(40, 60), ...THUMB_RELAXED }, // hooking the edge (E)
  'hand pushing the fringe back': { shoulderAbd_L: 110, shoulderRot_L: 40, elbowFlex_L: 130, forearmSup_L: -50, fingerSpread_L: 10, ...fingers(10, 15), ...thumb(35, 5, 5, 5) },
  'checking his nails': { shoulderFlex_L: 35, elbowFlex_L: 120, wristFlex_L: 40, ...fingers(60, 60), ...THUMB_RELAXED },
  'hand flat on the chest': { shoulderFlex_L: 30, shoulderRot_L: -50, elbowFlex_L: 120, ...fingers(0, 0), ...thumb(15, 0, 0, 0) },
  'hand to the mouth': { shoulderFlex_L: 40, elbowFlex_L: 140, ...fingers(15, 15), ...THUMB_RELAXED },
  'shrug, palms up': { clavElev_L: 15, shoulderAbd_L: 15, shoulderRot_L: 30, elbowFlex_L: 90, forearmSup_L: 80, wristFlex_L: -20, fingerSpread_L: 15, neckRoll: 10, ...fingers(5, 5), ...thumb(45, 0, 0, 0) },
  'point to the side': { shoulderAbd_L: 90, elbowFlex_L: 10, ...POINT_HAND },
  'point at the viewer': { shoulderAbd_L: 70, shoulderFlex_L: 45, elbowFlex_L: 10, ...POINT_HAND }, // up to 45° toward the viewer (E split)
  // the wave's "±10–15°" at both ends: 10° toward the thumb (its Comfort) and 15° toward the little finger (its Comfort)
  'small wave (thumb side)': { shoulderAbd_L: 60, elbowFlex_L: 90, forearmSup_L: 80, wristDev_L: -10, ...fingers(0, 0), ...thumb(20, 0, 0, 0) },
  'small wave (little-finger side)': { shoulderAbd_L: 60, elbowFlex_L: 90, forearmSup_L: 80, wristDev_L: 15, ...fingers(0, 0), ...thumb(20, 0, 0, 0) },
  'finger wag': { elbowFlex_L: 90, forearmSup_L: 80, ...POINT_HAND, fingerMCP_index_L: -10 }, // index raised, the rest as the pointing hand (E)
  'self-hug': { shoulderFlex_L: 30, shoulderAbd_L: -20, shoulderRot_L: -60, elbowFlex_L: 120, ...fingers(30, 40), ...thumb(40, 15, 15, 10) },
  'hand drum on the thigh': { ...fingers(30, 10), ...THUMB_RELAXED },
  sigh: { clavElev_L: 4, neckPitch: 5 },
  'laugh (body)': { trunkFlex: 10, neckPitch: -20 },
  'chin-lift nod': { neckPitch: -10 },
  dozing: { trunkFlex: 8, neckPitch: 25 },
  'phone posture': { neckPitch: 20, eyePitch_L: -25, eyePitch_R: -25 },
};
// marked effort in §5.7, or a reflex, which sets EFFORT under §2.15's rule. Their targets are still checked against the caps.
const EFFORT_POSES = {
  stretch: { why: 'marked effort in §5.7', targets: { shoulderFlex_L: 170, elbowFlex_L: -5, forearmSup_L: 70, trunkFlex: -10, trunkSide: 15, anklePlantar_L: 15, neckPitch: -15, clavElev_L: 15, ...fingers(20, 30), ...thumb(20, 10, 10, 10) } },
  startle: { why: 'a reflex (§2.15: reflexes set EFFORT)', targets: { clavElev_L: 15, neckPitch: 10, shoulderAbd_L: 5, trunkFlex: 5 } },
  // the spec's own numbers (MCP 90, PIP 100, DIP 65 = ⅔ PIP) are a full grip, far past Hume's functional Comfort. §5.7
  // uses fists only for clenched anger (x03), and §2.15 sets EFFORT for strong emotion and felt strength ≥ 0.6. R0
  // marks the pose effort (builder's reading of §2.15, for the lead to confirm). A weaker clench without EFFORT is
  // clamped to Comfort by the governor, which shows as a looser curl.
  fists: { why: 'clenched anger (x03): a full grip is effort (§2.15)', targets: { ...fingers(90, 100), ...thumb(10, 40, 45, 30) } }, // thumb across the middle joints of index and middle (E)
};
const outsideComfort = (targets) => Object.entries(targets).filter(([id, v]) => { const c = byId.get(id); return v < c.comfort[0] || v > c.comfort[1]; });

test('A1: every pose of §5.7 is inside the human cap, and Comfort holds every non-effort pose', () => {
  const all = { ...POSES, ...Object.fromEntries(Object.entries(EFFORT_POSES).map(([k, v]) => [k, v.targets])) };
  for (const [name, targets] of Object.entries(all)) {
    for (const [id, v] of Object.entries(targets)) {
      const c = byId.get(id);
      assert.ok(c, `${name}: ${id} is a channel`);
      assert.ok(v >= c.min && v <= (c.maxActive ?? c.max), `${name}: ${id} ${v} inside the human cap [${c.min}, ${c.maxActive ?? c.max}]`);
    }
  }
  for (const [name, targets] of Object.entries(POSES)) {
    assert.deepEqual(outsideComfort(targets), [], `${name}: outside Comfort`);
  }
  // every hand pose names the thumb, and every finger it names has its tip joint (so A1 is not hollow where §12.6 leans on it)
  for (const [name, targets] of Object.entries(POSES)) {
    const ids = Object.keys(targets);
    if (ids.some((id) => /^(finger|wrist|forearm)/.test(id) && id.endsWith('_L'))) assert.ok(ids.includes('thumbMP_L') && ids.includes('thumbIP_L'), `${name}: names the thumb`);
    for (const id of ids) if (id.startsWith('fingerPIP_')) assert.ok(ids.includes(id.replace('PIP', 'DIP')), `${name}: ${id} has its tip joint`);
  }
  // every hand pose marked effort names the thumb too, and every effort pose really needs it (it passes Comfort somewhere)
  for (const [name, { targets }] of Object.entries(EFFORT_POSES)) {
    const ids = Object.keys(targets);
    if (ids.some((id) => /^finger/.test(id))) assert.ok(ids.includes('thumbMP_L') && ids.includes('thumbIP_L'), `${name}: names the thumb`);
    for (const id of ids) if (id.startsWith('fingerPIP_')) assert.ok(ids.includes(id.replace('PIP', 'DIP')), `${name}: ${id} has its tip joint`);
  }
  assert.ok(outsideComfort(EFFORT_POSES.stretch.targets).length > 0 && outsideComfort(EFFORT_POSES.fists.targets).length > 0, 'the effort poses pass Comfort');
  assert.deepEqual(Object.keys(EFFORT_POSES), ['stretch', 'startle', 'fists'], 'effort: §5.7’s stretch, the startle reflex, and fists (clenched anger)');
  // the spec's own fist numbers, as §5.7 gives them (DIP = ⅔ PIP)
  assert.deepEqual([EFFORT_POSES.fists.targets.fingerMCP_middle_L, EFFORT_POSES.fists.targets.fingerPIP_middle_L], [90, 100]);
});

test('A2: the per-level split of the neck and trunk: the two caps add up to the whole cap, and match §2.15', () => {
  const spec = specText();
  assert.equal(T.levels.length, 6);
  for (const lv of T.levels) {
    const c = byId.get(lv.channel);
    assert.equal(lv.rule, 'proportional');
    assert.equal(lv.pos[0] + lv.pos[1], c.max, `${lv.channel}: + caps add up to ${c.max}`);
    assert.equal(lv.neg[0] + lv.neg[1], -c.min, `${lv.channel}: − caps add up to ${-c.min}`);
    assert.equal(lv.bones.length, 2);
    if (!spec) continue;
    for (const s of lv.src) {
      const r = row(spec, s.sec, s.row);
      assert.ok(r, `${lv.channel}: §${s.sec} has "${s.row}"`);
      for (const v of Object.values(s.nums)) assert.ok(r.nums.includes(v), `${lv.channel}: ${v} in "${r.line.slice(0, 80)}"`);
    }
  }
  const twist = T.levels.find((l) => l.channel === 'trunkTwist');
  assert.deepEqual([twist.bones[0], twist.pos[0], twist.neg[0]], ['lumbar', 5, 5], 'lumbar twist only about 5° each side');
  const neck = new Set(T.levels.filter((l) => l.channel.startsWith('neck')).flatMap((l) => l.bones));
  const trunk = new Set(T.levels.filter((l) => l.channel.startsWith('trunk')).flatMap((l) => l.bones));
  assert.deepEqual([[...neck], [...trunk]], [['head', 'neckLow'], ['lumbar', 'chest']], 'the §2.14 bones');
});

test('A2: every row agrees with the spec, number by number', (t) => {
  const spec = specText();
  if (!spec) { t.skip(`spec not found at ${SPEC_PATH}`); return; }
  const field = {
    min: (c) => Math.abs(c.min), max: (c) => c.max, rest: (c) => Math.abs(c.rest), art: (c) => Math.abs(c.art),
    comfortLo: (c) => Math.abs(c.comfort[0]), comfortHi: (c) => c.comfort[1], vUp: (c) => c.vUp, vDown: (c) => c.vDown,
    tMinMs: (c) => c.tMin * 1000, tUpMs: (c) => (1.9 / c.vUp) * 1000, tDownMs: (c) => (1.9 / c.vDown) * 1000, maxActive: (c) => c.maxActive,
    prefHi: (c) => c.pref[1], prefLo: (c) => Math.abs(c.pref[0]), riseS: (c) => 1 / c.vUp, fallS: (c) => 1 / c.vDown,
  };
  let rows = 0, numbers = 0;
  for (const c of T.channels) {
    for (const s of c.src) {
      const r = row(spec, s.sec, s.row);
      assert.ok(r, `${c.id}: §${s.sec} has a row with "${s.row}"`);
      rows++;
      for (const [k, v] of Object.entries(s.nums || {})) {
        assert.ok(r.nums.some((n) => near(n, v)), `${c.id}: ${v} (${k}) is in §${s.sec} "${r.line.slice(0, 90)}"`);
        assert.ok(field[k], `${c.id}: field ${k} has a reading`);
        assert.ok(near(field[k](c), v), `${c.id}: ${k} = ${field[k](c)} against the spec's ${v}`);
        numbers++;
      }
    }
  }
  for (const list of [T.constraints, T.derived]) {
    for (const c of list) {
      const r = row(spec, c.src.sec, c.src.row);
      assert.ok(r, `${c.id}: §${c.src.sec} has "${c.src.row}"`);
      for (const v of Object.values(c.src.nums || {})) { assert.ok(r.nums.some((n) => near(n, v)), `${c.id}: ${v} in §${c.src.sec}`); numbers++; }
      rows++;
    }
  }
  for (const c of [...T.checks, ...Object.values(T.clothes)]) { assert.ok(row(spec, c.src.sec, c.src.row), `§${c.src.sec} has "${c.src.row}"`); rows++; }
  for (const u of T.units) { assert.ok(row(spec, u.sec, u.row), `unit row §${u.sec} "${u.row}"`); rows++; }
  assert.ok(rows > 300 && numbers > 250, `${rows} rows, ${numbers} numbers compared`);
});

test('A2: face speed caps are 1.9 × range / T_min (lid down passive at 1.3× slower), physiology caps 1 / its time', () => {
  for (const c of T.channels) {
    if (c.tMin !== undefined) {
      const v = (1.9 * (c.max - c.min)) / c.tMin;
      // the upper lid down is passive: AU5 letting go, more droop, more AU7 (§2.19 'Upper lid (non-blink)' names all three)
      const slow = c.id.startsWith('AU5_') ? 'vDown' : c.id.startsWith('droop_') || c.id.startsWith('AU7_') ? 'vUp' : null;
      for (const k of ['vUp', 'vDown']) assert.ok(near(c[k], k === slow ? v / 1.3 : v), `${c.id} ${k}`);
      if (slow) assert.match(c.speedNote, /passive/);
    }
  }
  assert.ok(near(byId.get('jawGap').vUp, 200) && near(byId.get('jawGap').vDown, 250));
  assert.ok(near(byId.get('pupil').vUp, 2.5) && near(byId.get('pupil').vDown, 7), 'pupil: dilate 2.5 mm/s, constrict 7 mm/s');
  assert.ok(near(byId.get('flush').vUp, 1 / 8) && near(byId.get('flush').vDown, 1 / 90));
  assert.ok(near(byId.get('neckYaw').vUp, 780), 'the head cap is the human peak, 780°/s');
});

test('A3: paired channels have the same range, comfort and caps on both sides', () => {
  let pairs = 0;
  for (const c of T.channels) {
    if (!c.pair) continue;
    const o = byId.get(c.pair);
    assert.ok(o && o.pair === c.id, `${c.id} <-> ${c.pair}`);
    for (const k of ['min', 'max', 'maxActive', 'vUp', 'vDown', 'unit', 'uni', 'draw', 'min2d', 'max2d']) assert.deepEqual(c[k], o[k], `${c.id}.${k}`);
    assert.deepEqual(c.comfort, o.comfort, `${c.id}.comfort`);
    pairs++;
  }
  assert.ok(pairs >= 120, `${pairs} paired channels`);
  assert.equal(T.meta.dominantHand, null, 'dominantHand is unset: both hands equal (§12.10)');
});

test('A4: face millimetres × 1.6 and eye values × D match their pixels within 1 px', () => {
  const s = T.meta.scales;
  let known = 0;
  for (const u of T.units) {
    let px;
    if (u.scale === 'face') px = u.mm * s.facePxPerMm;
    else if (u.scale === 'D') px = u.D * s.irisD;
    else if (u.scale === 'eyeMm') px = u.eyeMm * s.eyePxPerEyeMm;
    else if (u.scale === 'eyeDeg') px = s.eyeRadiusPx * Math.abs(Math.sin((u.toDeg * Math.PI) / 180) - Math.sin((u.fromDeg * Math.PI) / 180));
    const off = Math.abs(px - u.px);
    if (u.known) { known++; assert.ok(off < 1.2, `${u.what}: ${off.toFixed(2)} px (known: ${u.known})`); continue; }
    assert.ok(off <= 1, `${u.what}: ${px.toFixed(2)} px against ${u.px}`);
  }
  assert.equal(known, 1, 'one known spec rounding, recorded with its reason');
  // the derived lid and brow numbers in px at rest
  const g = createGovernor(T, { start: 'rest' });
  assert.ok(Math.abs(g.derived('lidOpening_L') * s.irisD - 23) <= 1, 'opening at neutral 23 px');
  const gap = g.derived('browLidGap_L');
  assert.ok(gap >= 30 && gap <= 35, `brow-to-lid gap at rest ${gap} (30–35 px)`);
});

test('§12: drawing caps labelled, Fishman recorded, mouth caps, his hip and straight leg, no hypermobility', () => {
  const yaw = byId.get('neckYaw'), pitch = byId.get('neckPitch');
  assert.deepEqual([yaw.min2d, yaw.max2d, yaw.min, yaw.max], [-25, 25, -75, 75], 'head turn: ±25° drawing cap, 75° human cap kept');
  assert.deepEqual([pitch.min2d, pitch.max2d], [-20, 20], 'head pitch ±20° drawing cap');
  assert.ok(T.meta.drawingLimits.some((d) => /dozing/.test(d.what)), 'dozing on his feet is labelled a temporary drawing limit');
  const f = T.meta.fishman;
  for (const k of ['checked', 'paper', 'found', 'axisDefinitions', 'used']) assert.ok(typeof f[k] === 'string' && f[k].length > 20, `fishman.${k}`);
  assert.ok(Math.abs(f.visibleShare - 0.82) < 0.005, `visible share ${f.visibleShare}`);
  const cons = new Map(T.constraints.map((c) => [c.id, c]));
  assert.equal(cons.get('cornerVec_L').hi, 26); assert.equal(cons.get('cornerVec_R').hi, 26);
  assert.ok(Math.abs(0.82 * 20 * 1.6 - 26) < 0.5, 'corner cap = 82% of 20 mm at 1.6 px/mm');
  assert.equal(cons.get('mouthWidth').hi, 1.5 * 78);
  const hip = byId.get('hipFlex_L');
  assert.equal(hip.maxActive, 120); assert.equal(hip.max, 130);
  const sl = T.derived.find((d) => d.id === 'straightLegRoom_L');
  assert.equal(sl.c, 90, 'straight-leg raise 90°');
  assert.equal(T.meta.build.hypermobile, false);
  assert.equal(byId.get('elbowFlex_L').min, -5); assert.equal(byId.get('kneeFlex_L').min, -4);
  // the derived quantities the governor checks themselves (§12.4)
  const dids = new Set(T.derived.map((d) => d.id));
  for (const id of ['lidU_L', 'lidL_L', 'lidU_R', 'lidL_R', 'cornerOut_L', 'cornerUp_L', 'cornerOut_R', 'cornerUp_R', 'tongueTipY', 'foldY', 'mouthWidth']) assert.ok(dids.has(id), id);
  // the governor table never names habit: capability and habit stay apart
  assert.match(T.meta.capabilityVsHabit, /never shrinks/);
});

test('worked examples from the spec come out of the derived quantities', () => {
  const g = createGovernor(T, { start: 'rest' });
  const v = Float64Array.from(g.applied);
  const set = (o) => { v.set(g.compiled.rest); for (const [k, x] of Object.entries(o)) v[g.index(k)] = x; };
  // MB smirk tone AU12_L 0.45 + AU14_L 0.5 = about (5.7, 6.8) px (§2.9)
  set({ AU12_L: 0.45, AU14_L: 0.5 });
  assert.ok(near(g.derived('cornerOutX_L', v), 5.7, 1e-6) && near(g.derived('cornerUpX_L', v), 6.8, 1e-6));
  // x11: AU12 1.0 + AU20 0.4 = (20, 13.4) px, length 24.1 (§2.17)
  set({ AU12_L: 1, AU20_L: 0.4 });
  assert.ok(Math.abs(g.derived('cornerVec_L', v) - 24.1) < 0.05);
  // x02: AU4 0.8, AU5 0.6, eyes up 15°: the brow stays 12 px off the lid; at 20° it would not (§8.1, review fix 12)
  set({ AU4_L: 0.8, AU5_L: 0.6, eyePitch_L: 15 });
  assert.ok(g.derived('browLidGap_L', v) >= 12, `15°: ${g.derived('browLidGap_L', v)}`);
  set({ AU4_L: 0.8, AU5_L: 0.6, eyePitch_L: 20 });
  assert.ok(g.derived('browLidGap_L', v) < 12, `20°: ${g.derived('browLidGap_L', v)}`);
  // surprise at full: AU1 1 + AU2 1 puts the inner brow at +15 px, inside the limit (review fix 3)
  set({ AU1_L: 1, AU2_L: 1 });
  assert.equal(g.derived('browInner_L', v), 15);
  // white above the iris needs AU5 about 0.8 or more (§2.4)
  set({ AU5_L: 0.6 });
  assert.ok(g.derived('lidWhiteAbove_L', v) > 0, 'AU5 0.6: the lid still covers the iris top');
  set({ AU5_L: 1 });
  assert.ok(g.derived('lidWhiteAbove_L', v) < 0 && g.derived('lidWhiteAbove_L', v) >= -0.12, 'AU5 1: white shows, within 4 px');
  // x02's tongue at G 18: the fold sits near y 482–485 and stops a 30 mm tongue
  set({ jawGap: 18, tongueOut: 30 });
  assert.ok(Math.abs(g.derived('foldY', v) - 483) < 3);
  assert.ok(g.derived('tongueFoldRoom', v) < 0, 'a 30 mm tongue at G 18 passes the fold, so the governor stops it (expected clamp)');
});

// house rules for every rig2 file (§7.2): no bare name for his clothes word (eyes use gaze, the body pose), no HTML string writes, no model names, no goal or
// to-do fields for him, and no clock or randomness inside the logic
const SCAN_DIRS = ['js/rig2', 'tools/rig2', 'tests/unit/rig2'];
function files(dir) {
  const out = [];
  const abs = path.join(ROOT, dir);
  if (!existsSync(abs)) return out;
  for (const n of readdirSync(abs)) {
    const p = path.join(abs, n);
    if (statSync(p).isDirectory()) out.push(...files(path.join(dir, n))); else out.push(path.join(dir, n));
  }
  return out;
}
const w = (...parts) => parts.join('');
test('house rules: gaze and pose names, no HTML writes, no model names, no goals for him, no clock or randomness in the logic', () => {
  const lookRe = new RegExp(w('\\b', 'lo', 'ok', '(s|ed|ing)?\\b'), 'i');
  const htmlRe = new RegExp(w('inner', 'HTML|outer', 'HTML|insertAdjacent', 'HTML|document\\.wr', 'ite'));
  const modelRe = new RegExp(w('\\b(', ['gem' + 'ma', 'lla' + 'ma', 'qw' + 'en', 'mis' + 'tral', 'deep' + 'seek', 'g' + 'pt', 'cl' + 'aude', 'dol' + 'phin', 'her' + 'mes', 'son' + 'net', 'op' + 'us'].join('|'), ')\\b'), 'i');
  // a field or key named for a goal or a to-do, written as a key or an assignment
  const goalRe = new RegExp(w('(["\'.]|\\b)(go', 'als?|to', 'dos?|to_', 'do)["\']?\\s*[:=](?!=)'), 'i');
  const clockRe = new RegExp(w('Math\\.ran', 'dom|Date\\.no', 'w|performance\\.no', 'w|new Da', 'te\\('));
  let n = 0;
  for (const dir of SCAN_DIRS) {
    for (const f of files(dir)) {
      if (!/\.(m?js|json)$/.test(f)) continue;
      const src = readFileSync(path.join(ROOT, f), 'utf8');
      n++;
      for (const [re, what] of [[lookRe, 'the bare clothes word as a name (use gaze or pose)'], [htmlRe, 'an HTML string write'], [modelRe, 'a model name'], [goalRe, 'a goal or to-do field']]) {
        const m = src.match(re);
        assert.equal(m, null, `${f}: ${what}: "${m && m[0]}"`);
      }
      if (f.startsWith('js/') || f.startsWith('tools/')) assert.doesNotMatch(src, clockRe, `${f}: a clock or randomness inside the logic`);
    }
  }
  assert.ok(n >= 6, `${n} files scanned`);
});
