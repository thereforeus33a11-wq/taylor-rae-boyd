// node --test tests/unit/rig2/r0b_table.test.mjs -- R0b, the body-life additions to his limits table (BODY_LIFE_SPEC
// §5.1, §5.2, §5.5, §2.2, §2.8, §2.15, §8.4; DECISIONS FG, FI). Additions only: every name and value R0 wrote, and
// every name the canon tools read from snapshot 98398ed, is still there. The body-life rows are well formed, each
// speed cap is its spec row's time, the condition rows are two-way with per-day caps that never cut what the health
// lane needs, every body channel names the bone it drives (one of the 53), and every carry2d text has a range that
// agrees with it. Every added name is listed in notes/R0b.md.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { loadTable, ROOT } from './lib/table.mjs';
import { rowOf, sectionOf, docText, haveDocs } from './lib/r0b_specs.mjs';
import { compileLimits, createGovernor, FLAG, REASONS } from '../../../js/rig2/limits.js';
import { DRIVES_VOCABULARY, axisSigns, mirrorSign, isBodyChannel } from '../../../tools/rig2/make_limits_r0b.mjs';

const T = loadTable();
const R0 = JSON.parse(readFileSync(path.join(ROOT, 'tests/unit/rig2/lib/r0_frozen/limits.json'), 'utf8'));
const CANON = JSON.parse(readFileSync(path.join(ROOT, 'tests/unit/rig2/lib/canon_98398ed_names.json'), 'utf8'));
const LIFE = T.bodyLife.channels;
const byId = new Map(T.channels.map((c) => [c.id, c]));
const lifeById = new Map(LIFE.map((c) => [c.id, c]));
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(a), Math.abs(b));
const R0B_ROW_KEYS = new Set(['drives', 'carry2dRange', 'carry2dFrom']);

test('additions only: every R0 name and value is unchanged, and every name of canon snapshot 98398ed is still here', () => {
  for (const k of Object.keys(R0)) assert.ok(k in T, `top-level ${k}`);
  assert.equal(T.channels.length, R0.channels.length, 'R0b adds no row to channels (its rows are in bodyLife)');
  R0.channels.forEach((c, i) => {
    const n = T.channels[i];
    assert.equal(n.id, c.id, `channel ${i} is still ${c.id}, at the same place`);
    for (const [k, v] of Object.entries(c)) assert.deepEqual(n[k], v, `${c.id}.${k} unchanged`);
    for (const k of Object.keys(n)) assert.ok(k in c || R0B_ROW_KEYS.has(k), `${c.id}: ${k} is one of R0b's row keys`);
  });
  for (const k of ['derived', 'constraints', 'levels', 'clothes', 'units']) assert.deepEqual(T[k], R0[k], `${k} unchanged`);
  R0.checks.forEach((c, i) => {
    const { soft, ...rest } = T.checks[i];
    assert.deepEqual(rest, c, `check ${c.id} unchanged apart from its added soft list`);
  });
  for (const [k, v] of Object.entries(R0.meta)) {
    if (k === 'flags' || k === 'flagNotes') { for (const [f, x] of Object.entries(v)) assert.deepEqual(T.meta[k][f], x, `meta.${k}.${f} unchanged`); continue; }
    assert.deepEqual(T.meta[k], v, `meta.${k} unchanged`);
  }
  // the canon tools' snapshot (names only: R0's fix rounds after it only added derived quantities)
  for (const k of CANON.top) assert.ok(k in T, `snapshot key ${k}`);
  for (const k of CANON.meta) assert.ok(k in T.meta, `snapshot meta.${k}`);
  for (const [list, names] of [['channels', CANON.channels], ['derived', CANON.derived], ['constraints', CANON.constraints], ['checks', CANON.checks]]) {
    const have = new Set(T[list].map((x) => x.id));
    for (const id of names) assert.ok(have.has(id), `snapshot ${list} ${id}`);
  }
  const keys = new Set(T.channels.flatMap((c) => Object.keys(c)));
  for (const k of CANON.channelKeys) assert.ok(keys.has(k), `snapshot row key ${k}`);
  for (const lv of CANON.levels) assert.deepEqual(T.levels.find((l) => l.channel === lv.channel).bones, lv.bones, `snapshot level ${lv.channel}`);
  for (const k of CANON.clothes) assert.ok(k in T.clothes, `snapshot clothes ${k}`);
  // the governor keeps R0's flags and reasons where they were
  assert.deepEqual(Object.entries(FLAG).slice(0, 5), Object.entries(R0.meta.flags));
  assert.equal(REASONS.indexOf('output overwritten'), 15);
  assert.equal(REASONS[REASONS.length - 1], 'minor');
});

test('every added name is listed in notes/R0b.md', () => {
  const notes = readFileSync(path.join(ROOT, 'notes/R0b.md'), 'utf8');
  const named = (x) => notes.includes('`' + x + '`');
  const added = [
    ...LIFE.map((c) => c.id), ...Object.keys(T.bodyLife.events),
    ...Object.keys(T).filter((k) => !(k in R0)),
    ...Object.keys(T.meta).filter((k) => !(k in R0.meta)),
    ...[...new Set(T.channels.flatMap((c) => Object.keys(c)))].filter((k) => R0B_ROW_KEYS.has(k)),
    ...[...new Set(T.checks.flatMap((c) => Object.keys(c)))].filter((k) => !(k in R0.checks[0])),
    ...[...new Set(T.softRegions.flatMap((r) => Object.keys(r)))],
    ...[...new Set(LIFE.flatMap((c) => Object.keys(c)))].filter((k) => !new Set(T.channels.flatMap((c) => Object.keys(c))).has(k)),
    'MINOR', 'minor', 'softDepth', 'bodyLife', 'minorRest', 'softMended',
  ];
  const missing = [...new Set(added)].filter((x) => !named(x));
  assert.deepEqual(missing, [], 'names added by R0b but not listed in notes/R0b.md');
  assert.ok(added.length > 70, `${added.length} added names`);
});

test('the body-life rows are well formed: range, rest inside, Comfort the whole range, two speed caps, a source', () => {
  const r0ids = new Set([...T.channels.map((c) => c.id), ...T.derived.map((d) => d.id)]);
  const seen = new Set();
  for (const c of LIFE) {
    assert.ok(!seen.has(c.id) && !r0ids.has(c.id), `${c.id}: a new name`); seen.add(c.id);
    assert.equal(c.unit, 'layer', `${c.id}: unit`);
    assert.ok(c.min < c.max && [0, -1].includes(c.min) && c.max === 1, `${c.id}: range`);
    for (const k of ['rest', 'art']) assert.ok(c[k] >= c.min && c[k] <= c.max, `${c.id}: ${k}`);
    assert.deepEqual(c.comfort, [c.min, c.max], `${c.id}: Comfort is the whole range (body state is never gated by EFFORT)`);
    assert.ok(c.vUp > 0 && c.vDown > 0 && Number.isFinite(c.vUp) && Number.isFinite(c.vDown), `${c.id}: both speed caps`);
    assert.ok(!c.forwardOnly && c.group !== 'aging', `${c.id}: two-way, never in group aging`);
    for (const k of ['maxActive', 'min2d', 'max2d']) assert.equal(c[k], undefined, `${c.id}: no ${k}`);
    assert.ok(['R', 'V'].includes(c.draw) && c.conf === 'E', `${c.id}: draw and confidence`);
    assert.ok(Array.isArray(c.src) && c.src.length && c.src.every((s) => s.doc && s.sec && s.row), `${c.id}: sources`);
    if (c.pair) {
      const o = lifeById.get(c.pair);
      assert.ok(o && o.pair === c.id && o.side !== c.side, `${c.id} <-> ${c.pair}`);
      for (const k of ['min', 'max', 'rest', 'vUp', 'vDown', 'unit', 'uni', 'draw', 'minor', 'group']) assert.deepEqual(c[k], o[k], `${c.id}.${k}`);
    }
  }
  // MINOR rows: nipples and his genital state, each resting at its minimum (so "at rest" and "cannot rise" agree)
  assert.deepEqual(LIFE.filter((c) => c.minor).map((c) => c.id), ['nipple_L', 'nipple_R', 'tumesce', 'scrotTight', 'coldShrink']);
  for (const c of LIFE.filter((x) => x.minor)) assert.ok(c.minor === 'rest' && c.rest === c.min, `${c.id}: minor rest`);
  // §5.1's list, one row (or set of rows) for each name
  const has = (re) => LIFE.some((c) => re.test(c.id));
  for (const re of [/^sweatBody_/, /^flushBody$/, /^flushBodySpread$/, /^pilo$/, /^nipple_L$/, /^nipple_R$/, /^tumesce$/, /^scrotTight$/, /^tint(Warm|Cold)$/, /^condFat$/, /^condMuscle$/,
    /^tense_/, /^shiver$/, /^tremor_/, /^condFat_/, /^condMuscle_/]) assert.ok(has(re), `a row for ${re}`);
  assert.deepEqual(LIFE.filter((c) => c.id.startsWith('sweatBody_')).map((c) => c.id.slice(10)), ['chest', 'belly', 'back', 'neck', 'armpits', 'upperLip', 'forehead'], '§5.2’s seven sweat zones');
});

test('each body-life speed cap is its spec row’s time, number by number', (t) => {
  if (!haveDocs()) { t.skip('specs not found beside the build tree'); return; }
  const field = {
    riseS: (c) => 1 / c.vUp, fallS: (c) => 1 / c.vDown, halfFallS: (c) => 0.5 / c.vDown, riseMs: (c) => 1000 / c.vUp, tauS: (c) => 1 / c.vDown,
    min: (c) => Math.abs(c.min), max: (c) => c.max, canon: (c) => c.rest,
  };
  // numbers a source names for the record, checked by the condition test below
  const context = new Set(['interimKgWeek', 'gainKgWeek', 'lossKgWeek', 'pxDay', 'muscleWeek', 'gainPct', 'lossPct', 'hi']);
  let rows = 0, numbers = 0;
  for (const c of LIFE) {
    for (const s of c.src) {
      const r = rowOf(s.doc, s.sec, s.row);
      assert.ok(r, `${c.id}: ${s.doc} §${s.sec} has a row with "${s.row}"`);
      rows++;
      for (const [k, v] of Object.entries(s.nums || {})) {
        assert.ok(r.nums.some((n) => near(n, v)), `${c.id}: ${v} (${k}) is in ${s.doc} §${s.sec} "${r.line.slice(0, 90)}"`);
        if (field[k]) assert.ok(near(field[k](c), v), `${c.id}: ${k} = ${field[k](c)} against the spec's ${v}`);
        else assert.ok(context.has(k), `${c.id}: ${k} has a reading`);
        numbers++;
      }
    }
  }
  for (const e of Object.values(T.bodyLife.events)) { assert.ok(rowOf(e.src.doc, e.src.sec, e.src.row), `event row ${e.src.row}`); rows++; }
  for (const c of T.checks.filter((x) => x.soft)) { assert.ok(rowOf(c.soft.src.doc, c.soft.src.sec, c.soft.src.row), `${c.id}: soft source`); rows++; }
  assert.ok(rows > 100 && numbers > 120, `${rows} rows, ${numbers} numbers compared`);
  // the spot values, as §5.2 and §5.5 give them
  const v = (id) => lifeById.get(id);
  assert.ok(near(v('sweatBody_chest').vUp, 1 / 30) && near(v('sweatBody_chest').vDown, 1 / 180), 'sweat: rise 30 s, fall 180 s');
  assert.ok(near(v('flushBody').vUp, 1 / 15) && near(v('flushBody').vDown, 1 / 120), 'body flush: rise 15 s, fall 120 s');
  assert.ok(near(v('pilo').vUp, 1 / 3) && near(v('pilo').vDown, 1 / 10), 'goosebumps: rise 3 s, fall 10 s');
  assert.ok(near(v('nipple_L').vUp, 1 / 8) && near(v('nipple_R').vDown, 1 / 120), 'nipples: rise 8 s, fall 120 s');
  assert.ok(near(v('tumesce').vUp, 1 / 20) && near(0.5 / v('tumesce').vDown, 60), 'tumescence: rise no faster than 20 s; 1 → 0.5 in 60 s');
  assert.ok(near(v('scrotTight').vUp, 1) && near(v('scrotTight').vDown, 1 / 60), 'cremaster under 1 s; fall 60 s');
  assert.ok(near(v('shiver').vUp, 1 / 60) && near(v('shiver').vDown, 1 / 30), 'shiver: onset 60 s, stops 30 s');
});

test('body condition: two-way, per-day rate caps that never cut the health lane’s rates nor pass the interim caps by more than the unit allows', (t) => {
  const cond = LIFE.filter((c) => c.group === 'condition');
  for (const c of cond) {
    assert.ok(c.ratePerDay && c.ratePerDay.up > 0 && c.ratePerDay.down > 0, `${c.id}: two-way per-day caps`);
    assert.ok(near(c.vUp * 86400, c.ratePerDay.up) && near(c.vDown * 86400, c.ratePerDay.down), `${c.id}: speed caps are the per-day caps ÷ 86400`);
    assert.ok(typeof c.measure === 'string' && c.measure.length > 10, `${c.id}: says what its unit means`);
  }
  const fat = lifeById.get('condFat'), muscle = lifeById.get('condMuscle');
  assert.deepEqual([fat.min, fat.max, fat.rest], [-1, 1, 0], 'fat −1..+1, canon 0');
  assert.deepEqual([muscle.min, muscle.max, muscle.rest], [0, 1, 0.2], 'muscle 0..1, canon 0.2');
  // the numbers, read from the specs where they are present
  let interim = 0.6, gain = 0.5, loss = 0.75, muscleInterim = 0.02;
  if (haveDocs()) {
    const rc = rowOf('BODY_LIFE_SPEC', '2.15', '**Rate caps**');
    assert.match(rc.line, /±0\.6 kg a week/); assert.match(rc.line, /0\.02 a week/);
    assert.match(rowOf('AGING_SPEC', '15.5.5', 'never faster than').line, /\+0\.5 kg a week/);
    assert.match(rowOf('AGING_SPEC', '15.5.5', 'losing (losing').line, /−0\.75 kg a week/);
  } else t.diagnostic('specs not found: using the numbers as written in the table sources');
  const kgUnit = 8; // below canon one unit is 8 kg (above, 12): a kg cap in units is taken at the larger, 1/8
  assert.ok(near(fat.ratePerDay.up, Math.max(interim, gain) / kgUnit / 7), 'fat up: max(0.6, 0.5) kg a week');
  assert.ok(near(fat.ratePerDay.down, Math.max(interim, loss) / kgUnit / 7), 'fat down: max(0.6, 0.75) kg a week');
  // never lower than what the health lane needs, in either regime (above canon 12 kg a unit, below 8)
  for (const perUnit of [8, 12]) {
    assert.ok(fat.ratePerDay.up * 7 * perUnit >= gain - 1e-12, `gain 0.5 kg a week fits at ${perUnit} kg a unit`);
    assert.ok(fat.ratePerDay.down * 7 * perUnit >= loss - 1e-12, `loss 0.75 kg a week fits at ${perUnit} kg a unit`);
  }
  assert.ok(near(muscle.ratePerDay.up, muscleInterim / 7) && near(muscle.ratePerDay.down, muscleInterim / 7), 'muscle 0.02 a week both ways');
  // AGING §15.5.6: loss and regain 3% of the current value a week, gain 1.5%, inside 0.05–0.6: at most 0.018 a week
  assert.ok(muscle.ratePerDay.down * 7 >= 0.03 * 0.6 && muscle.ratePerDay.up * 7 >= 0.03 * 0.6, 'the health lane’s muscle rates fit');
  // the depots: BODY_LIFE §2.2's soft regions (genital has none), the ids AGING §15.5.9's depots use
  const depots = cond.filter((c) => c.id.startsWith('condFat_')).map((c) => c.id.slice(8));
  assert.deepEqual(depots.slice().sort(), T.softRegions.map((r) => r.id).filter((id) => id !== 'genital').sort());
  const groups = cond.filter((c) => c.id.startsWith('condMuscle_')).map((c) => c.id.slice(11));
  if (haveDocs()) {
    const sec = sectionOf('AGING_SPEC', '15.5.9').join('\n');
    const list = (re) => sec.match(re)[1].split(',').map((x) => x.trim()).filter(Boolean);
    assert.deepEqual(depots.slice().sort(), list(/depots: \{([^}]*)\}/).sort(), 'the same ids as AGING §15.5.9’s depots');
    assert.deepEqual(groups, list(/muscleBy: \{([^}]*)\}/), 'the same groups as AGING §15.5.9’s muscleBy');
  }
  for (const c of cond.filter((x) => x.id.startsWith('condFat_'))) {
    assert.ok(near(c.ratePerDay.up, 2 * fat.ratePerDay.up) && near(c.ratePerDay.down, 2 * fat.ratePerDay.down), `${c.id}: twice the whole-body cap`);
    assert.deepEqual([c.min, c.max, c.rest], [-1, 1, 0]);
  }
  for (const c of cond.filter((x) => x.id.startsWith('condMuscle_'))) assert.deepEqual([c.min, c.max, c.rest, c.ratePerDay], [0, 1, 0.2, muscle.ratePerDay]);
});

test('drives: every body channel names the bone it turns (one of the 53), the axis, and which way + goes in the front view', () => {
  const bones = T.bones.map((b) => b.id);
  assert.equal(bones.length, 53, '§2.14: pelvis 1 + spine 2 + neck 2 + 20 per arm × 2 + 4 per leg × 2');
  assert.equal(new Set(bones).size, 53);
  T.bones.forEach((b, i) => { if (b.parent !== null) assert.ok(bones.indexOf(b.parent) >= 0 && bones.indexOf(b.parent) < i, `${b.id}: parent ${b.parent} comes first`); });
  assert.equal(T.bones.filter((b) => b.parent === null).length, 1, 'one root, the pelvis');
  for (const lv of T.levels) for (const b of lv.bones) assert.ok(bones.includes(b), `level bone ${b}`);
  for (const r of T.softRegions) for (const b of r.bones) assert.ok(bones.includes(b), `soft region ${r.id}: bone ${b}`);
  const body = T.channels.filter(isBodyChannel);
  assert.equal(body.length, 77, 'the body group’s 77 channels (R0 notes)');
  const used = new Set();
  for (const c of body) {
    const d = c.drives;
    assert.ok(d && bones.includes(d.bone), `${c.id}: drives a bone of the 53 (${d && d.bone})`);
    assert.ok(d.axis in axisSigns && axisSigns[d.axis].includes(d.signFront), `${c.id}: ${d.axis}/${d.signFront} is in the vocabulary`);
    used.add(d.bone);
    if (c.side) assert.ok(d.bone.endsWith(`_${c.side}`), `${c.id}: a bone on his ${c.side} side`);
    const lv = T.levels.find((l) => l.channel === c.id);
    if (lv) assert.deepEqual([d.bones, d.split, d.bone], [lv.bones, 'levels', lv.bones[0]], `${c.id}: the levels split`);
    if (d.bones) for (const b of d.bones) assert.ok(bones.includes(b), `${c.id}: ${b}`);
    // his right mirrors his left
    if (c.side === 'L') {
      const o = byId.get(c.pair).drives;
      assert.equal(o.bone, d.bone.replace(/_L$/, '_R'), `${c.pair}: mirrored bone`);
      assert.deepEqual([o.axis, o.signFront], [d.axis, mirrorSign(d.signFront)], `${c.pair}: mirrored sign`);
    }
  }
  for (const c of T.channels.filter((x) => !isBodyChannel(x))) assert.equal(c.drives, undefined, `${c.id}: not a body channel, no drives`);
  // a few signs read off the front view by hand
  const sign = (id) => { const d = byId.get(id).drives; return `${d.bone} ${d.axis} ${d.signFront}`; };
  assert.equal(sign('shoulderAbd_L'), 'upperArm_L z ccw', 'his left arm out: image right, counterclockwise');
  assert.equal(sign('shoulderAbd_R'), 'upperArm_R z cw');
  assert.equal(sign('neckYaw'), 'head y imageRight', 'turned to his left: the face turns to image right');
  assert.equal(sign('neckRoll'), 'head z cw', 'tilt toward his left shoulder');
  assert.equal(sign('kneeFlex_L'), 'shin_L x away', 'the shin swings back');
  assert.equal(sign('fingerDIP_little_R'), 'little3_R x toward');
  assert.equal(sign('pelvisShift'), 'pelvis tx imageRight');
  // most of the 53 are driven by some channel (the toes, palm arch, finger segments and thumb included)
  assert.ok(used.size >= 45, `${used.size} bones driven directly`);
  assert.ok(DRIVES_VOCABULARY.frame && DRIVES_VOCABULARY.pairs && T.meta.drivesVocabulary.axes.z, 'the vocabulary is in meta');
});

test('carry2dRange: every carry2d text has a range in degrees beside it, and the two agree', (t) => {
  const rows = T.channels.filter((c) => c.carry2d !== undefined);
  assert.equal(rows.length, 8, 'trunk forward and twist, shoulder forward, hip forward and knee, each side');
  for (const c of rows) {
    const keys = Object.keys(c);
    assert.equal(keys.indexOf('carry2dRange'), keys.indexOf('carry2d') + 1, `${c.id}: the range sits beside the text`);
    const [lo, hi] = c.carry2dRange;
    assert.ok(lo < hi && lo >= c.min && hi <= c.max, `${c.id}: inside the human cap`);
    assert.ok(c.art >= lo && c.art <= hi && c.rest >= lo && c.rest <= hi, `${c.id}: holds the art and the rest`);
    const nums = (c.carry2d.replace(/−/g, '-').match(/\d+(?:\.\d+)?/g) || []).map(Number).filter((n) => n !== 4.5); // the §4.5 reference is not a range
    // each end is a number of the text, or the channel's own limit where the text names one end only (from §4.5)
    for (const [end, lim] of [[lo, c.min], [hi, c.max]]) {
      if (nums.includes(Math.abs(end))) continue;
      assert.equal(end, lim, `${c.id}: ${end} is in "${c.carry2d}" or is the channel's limit`);
      assert.match(c.carry2dFrom, /§4\.5/, `${c.id}: says which §4.5 row carries the other end`);
    }
    // the far end the text gives is the one taken
    assert.equal(hi, Math.max(...nums), `${c.id}: + end is the text's far end`);
    assert.equal(c.carry2d, R0.channels.find((x) => x.id === c.id).carry2d, `${c.id}: the text stays`);
  }
  if (!haveDocs()) { t.diagnostic('specs not found: §4.5 rows not read'); return; }
  assert.match(rowOf('ARTICULATION_SPEC', '4.5', '| Back (extension) | 55°').line, /\| full/);
  assert.match(rowOf('ARTICULATION_SPEC', '4.5', '| Back (extension) | 20°').line, /\| full/);
  assert.ok(rowOf('ARTICULATION_SPEC', '4.5', '| Knee straight | −4°'));
});

test('dent caps: every region’s cap is at most 0.6 × its thinnest tissue (BODY_LIFE §2.4 hard cap)', (t) => {
  // read against the §2.4 line itself, so a change of the spec's figure fails here
  let k = 0.6;
  if (haveDocs()) {
    const row = rowOf('BODY_LIFE_SPEC', '2.4', 'Hard cap: dent ≤');
    assert.ok(row, '§2.4 hard cap line');
    const m = row.line.match(/dent ≤ (\d+(?:\.\d+)?) ?h/);
    assert.ok(m, `the factor in "${row.line}"`);
    k = Number(m[1]);
    assert.equal(k, 0.6);
  } else t.diagnostic('specs not found: §2.4 read as 0.6');
  const want = { belly: 15, hip_L: 15, hip_R: 15, thigh_L: 12, thigh_R: 12, chest_L: 6, chest_R: 6, uarm_L: 9, uarm_R: 9,
    calf_L: 6, calf_R: 6, cheek_L: 6, cheek_R: 6, seat_L: 24, seat_R: 24, genital: 0 };
  for (const r of T.softRegions) {
    assert.equal(r.dentCapMm, want[r.id], `${r.id}: dent cap`);
    if (r.h0Mm === null) continue;
    assert.ok(r.dentCapMm > 0 && r.dentCapMm <= k * r.h0Mm[0] + 1e-9, `${r.id}: ${r.dentCapMm} mm ≤ ${k} × ${r.h0Mm[0]} mm`);
    assert.ok(r.dentCapMm < r.h0Mm[0], `${r.id}: a dent never reaches bone`);
    assert.deepEqual(r.dentCapSrc && [r.dentCapSrc.doc, r.dentCapSrc.sec], ['BODY_LIFE_SPEC', '2.4'], `${r.id}: cap source`);
  }
  // SP §2.5 via BODY_LIFE §2.8: his hand on his hip sinks 5–12 mm; that fits under the hip's cap
  assert.ok(T.softRegions.find((r) => r.id === 'hip_L').dentCapMm >= 12);
});

test('soft regions: §2.2’s tissue depths, a dent cap that never reaches bone, and each collision check’s own list', (t) => {
  const ids = T.softRegions.map((r) => r.id);
  assert.deepEqual(ids.slice().sort(), ['belly', 'calf_L', 'calf_R', 'cheek_L', 'cheek_R', 'chest_L', 'chest_R', 'genital', 'hip_L', 'hip_R', 'seat_L', 'seat_R', 'thigh_L', 'thigh_R', 'uarm_L', 'uarm_R']);
  for (const r of T.softRegions) {
    if (r.h0Mm === null) { assert.equal(r.dentCapMm, 0, `${r.id}: no depth, no dent`); continue; }
    assert.ok(r.h0Mm[0] < r.h0Mm[1], `${r.id}: thin end below thick end`);
    if (haveDocs()) { const row = rowOf(r.src.doc, r.src.sec, r.src.row); assert.ok(row, `${r.id}: §2.2 row`); for (const v of r.h0Mm) assert.ok(row.nums.includes(v), `${r.id}: ${v} mm in "${row.line.slice(0, 80)}"`); }
  }
  const soft = Object.fromEntries(T.checks.filter((c) => c.soft).map((c) => [c.id, c.soft.regions]));
  assert.deepEqual(Object.keys(soft), ['armHip_L', 'armHip_R', 'thighs'], 'hand-to-body, arm-to-torso and thigh-to-thigh (§2.8)');
  for (const [id, list] of Object.entries(soft)) {
    for (const r of list) {
      assert.ok(ids.includes(r), `${id}: ${r}`);
      const side = id.match(/_([LR])$/);
      if (side && /_[LR]$/.test(r)) assert.ok(r.endsWith(side[1]), `${id}: only its own side (${r})`);
    }
  }
  assert.ok(!soft.armHip_L.includes('genital') && !soft.thighs.includes('genital'), 'no check sinks into the genital region');
  if (!haveDocs()) t.diagnostic('specs not found: §2.2 rows not read');
});

test('compiling: R0’s table as it was unless body life is asked for; body-life rows after R0’s, R0 indices unmoved', () => {
  const a = compileLimits(T), b = compileLimits(T, { bodyLife: true });
  assert.equal(a.N, R0.channels.length);
  assert.equal(b.N, R0.channels.length + LIFE.length);
  for (let i = 0; i < a.N; i++) assert.equal(b.ids[i], a.ids[i]);
  assert.equal(b.groups.length, a.groups.length, 'no body-life row joins a group: nothing links them to a limit or a check');
  assert.throws(() => compileLimits(R0, { bodyLife: true }), /no body-life rows/);
  assert.equal(b.minorRest.reduce((s, x) => s + x, 0), 5);
  // a bad minor row, a soft list naming no region, and a row in the aging group are refused
  const bad = structuredClone(T); bad.bodyLife.channels.find((c) => c.id === 'tumesce').rest = 0.5;
  assert.throws(() => compileLimits(bad, { bodyLife: true }), /minimum/);
  const bad2 = structuredClone(T); bad2.checks[0].soft.regions.push('elbow');
  assert.throws(() => compileLimits(bad2), /not a soft region/);
  const bad3 = structuredClone(T); bad3.bodyLife.channels.find((c) => c.id === 'condFat').group = 'aging';
  assert.throws(() => compileLimits(bad3, { bodyLife: true }), /aging/);
  // a governor made the R0 way has R0's channels only
  assert.equal(createGovernor(T).N, R0.channels.length);
  assert.equal(createGovernor(T, { bodyLife: true }).index('tumesce'), R0.channels.length + LIFE.findIndex((c) => c.id === 'tumesce'));
  assert.equal(createGovernor(T).index('tumesce'), -1);
});

test('capability vs habit and the house defaults are untouched: dominantHand unset, not hypermobile, no habit field', () => {
  assert.equal(T.meta.dominantHand, null);
  assert.equal(T.meta.build.hypermobile, false);
  const text = JSON.stringify(T.bodyLife) + JSON.stringify(T.softRegions) + JSON.stringify(T.bones);
  assert.doesNotMatch(text, /"(habit|likelihood|preference|narrow)\w*"\s*:/i, 'no habit field narrows or sets a body-life row');
  assert.ok(docText('BODY_LIFE_SPEC') === null || /New rows go to R0/.test(docText('BODY_LIFE_SPEC')));
});
