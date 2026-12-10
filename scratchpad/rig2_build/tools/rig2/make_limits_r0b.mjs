// R0b: the body-life additions to his limits table (rig2/life/BODY_LIFE_SPEC.md §5.1, §5.2, §5.5, §2.2, §2.8, §2.15,
// §8.4's R0 row; DECISIONS FG), and the machine-readable drives and 2D carry fields the canon tools asked for
// (DECISIONS FI, W0b open points 1-2). make_limits.mjs calls addR0b() on the R0 table it has built.
//
// Additions only: no R0 channel, derived quantity, limit, check, level split, clothes item, bone or key is renamed,
// removed or changed in value. The canon tools read R0's names from snapshot 98398ed, and a test checks that every
// one of them is still here with its value. What R0b adds:
//   - top level `bones`: the 53 body bones of ARTICULATION_SPEC §2.14, with their parents;
//   - `drives` {bone, axis, signFront} on every body channel row (which bone it turns, about which axis, which way +
//     goes in the front view), and `carry2dRange` [lo, hi] in degrees beside every `carry2d` text;
//   - top level `softRegions`: BODY_LIFE §2.2's soft regions with their tissue depth, and the deepest dent the
//     collision checks may allow there (`dentCapMm`);
//   - `soft` on the collision checks (armHip_L/R, thighs): the soft regions each may sink into through softDepth();
//   - top level `bodyLife`: the visible-reaction channels (sweat, flush, goosebumps, nipples, his genital state, skin
//     warmth, tension, shiver, tremor) and the body-condition channels (condFat, condMuscle, per region and whole). The
//     governor takes them only when asked (createGovernor(table, { bodyLife: true })), so a governor made the R0 way
//     is exactly R0's;
//   - meta: flag MINOR, the drives vocabulary, the softDepth rule, the body-life rules.
// Plain data only: no clock, no randomness.

const SIDES = ['L', 'R'];
const other = (s) => (s === 'L' ? 'R' : 'L');
const DAY = 86400; // seconds in a day: per-day rate caps become per-second speed caps

const BL = 'BODY_LIFE_SPEC'; // rig2/life/BODY_LIFE_SPEC.md
const ART = 'ARTICULATION_SPEC'; // rig2/ARTICULATION_SPEC.md
const AGING = 'AGING_SPEC'; // rig2/AGING_SPEC.md

// ---------------------------------------------------------------------------------------------- the 53 body bones
// ARTICULATION_SPEC §2.14: pelvis 1 + spine 2 + neck 2 + 20 per arm × 2 + 4 per leg × 2 = 53. Paired bones carry _L/_R.
export function bodyBones() {
  const bones = [
    { id: 'pelvis', parent: null }, { id: 'lumbar', parent: 'pelvis' }, { id: 'chest', parent: 'lumbar' },
    { id: 'neckLow', parent: 'chest' }, { id: 'head', parent: 'neckLow' },
  ];
  for (const s of SIDES) {
    const b = (id, parent) => bones.push({ id: `${id}_${s}`, parent: parent === 'chest' ? 'chest' : `${parent}_${s}`, side: s });
    b('clav', 'chest'); b('upperArm', 'clav'); b('forearm', 'upperArm'); b('hand', 'forearm'); b('palmArch', 'hand');
    for (const f of ['index', 'middle', 'ring', 'little']) {
      // ring and little ride the palm arch (§2.14: "hand (or palmArch for ring and little)")
      b(`${f}1`, f === 'ring' || f === 'little' ? 'palmArch' : 'hand'); b(`${f}2`, `${f}1`); b(`${f}3`, `${f}2`);
    }
    b('thumb1', 'hand'); b('thumb2', 'thumb1'); b('thumb3', 'thumb2');
  }
  for (const s of SIDES) {
    bones.push({ id: `thigh_${s}`, parent: 'pelvis', side: s });
    bones.push({ id: `shin_${s}`, parent: `thigh_${s}`, side: s });
    bones.push({ id: `foot_${s}`, parent: `shin_${s}`, side: s });
    bones.push({ id: `toes_${s}`, parent: `foot_${s}`, side: s });
  }
  return bones;
}

// ---------------------------------------------------------------------------------------------- drives
// How each body channel moves a bone, read in the front view at anatomical zero (standing, arms down, palms forward;
// his left is image right). axis: 'x' his left-right axis, 'y' his up-down axis (the long axis of a limb at zero),
// 'z' the front-back axis (toward the viewer), 'tx' a slide along his left-right axis. signFront: what the viewer sees
// the bone do when the channel goes +.
export const DRIVES_VOCABULARY = {
  frame: 'front view at anatomical zero (standing, arms down, palms forward, feet forward); his left is image right; the R2 projection maps this onto the art pose',
  axes: {
    x: 'his left-right axis through the bone’s pivot: flexion and extension',
    y: 'his up-down axis through the pivot (the long axis of a limb at zero): twist, turn, rotation in and out, palm turning',
    z: 'the front-back axis through the pivot, toward the viewer: a turn in the picture plane (abduction, side-bend, tilt)',
    tx: 'a slide along his left-right axis (no turn)',
  },
  signs: {
    cw: 'the bone turns clockwise in the picture, as the viewer sees it (axis z)',
    ccw: 'the bone turns counterclockwise in the picture (axis z)',
    toward: 'the far end of the bone (from its pivot) comes toward the viewer (axis x, or y for a bone lying across the picture)',
    away: 'the far end of the bone goes away from the viewer (axis x)',
    imageUp: 'the far end of a bone that points at the viewer moves up the picture (axis x: the foot, the toes)',
    imageDown: 'the far end of a bone that points at the viewer moves down the picture (axis x)',
    imageLeft: 'the bone’s front face turns toward image left (axis y), or the bone slides to image left (axis tx)',
    imageRight: 'the bone’s front face turns toward image right (axis y), or the bone slides to image right (axis tx)',
  },
  pairs: 'his right side mirrors his left: cw and ccw swap, imageLeft and imageRight swap; toward, away, imageUp and imageDown stay',
  split: 'a channel the levels table shares between two bones (neck, trunk) names the first of them as `bone` and both in `bones`; R2 gives each its share by levelAngles()',
  pelvis: 'for pelvis drop the far end is his left hip (image right)',
};
const AXIS_SIGNS = { x: ['toward', 'away', 'imageUp', 'imageDown'], y: ['imageLeft', 'imageRight', 'toward', 'away'], z: ['cw', 'ccw'], tx: ['imageLeft', 'imageRight'] };
export const mirrorSign = (s) => ({ cw: 'ccw', ccw: 'cw', imageLeft: 'imageRight', imageRight: 'imageLeft' }[s] || s);
export const axisSigns = AXIS_SIGNS;

// [channel base, bone base, axis, his left side's sign] for the sided body channels
const SIDED = [
  ['clavElev', 'clav', 'z', 'ccw'], // the outer end of his left clavicle (image right) rises
  ['clavProt', 'clav', 'y', 'toward'], // the outer end comes forward
  ['shoulderAbd', 'upperArm', 'z', 'ccw'], // his left arm swings out to image right
  ['shoulderFlex', 'upperArm', 'x', 'toward'],
  ['shoulderRot', 'upperArm', 'y', 'imageRight'], // outward: the front of his left arm turns to his left
  ['elbowFlex', 'forearm', 'x', 'toward'], // palms forward: the forearm comes up toward the viewer
  ['forearmSup', 'forearm', 'y', 'imageRight'], // palm up (supination) turns his left palm outward, to his left
  ['wristFlex', 'hand', 'x', 'toward'],
  ['wristDev', 'hand', 'z', 'cw'], // little-finger side: his left hand swings in toward his body (image left)
  ['palmCup', 'palmArch', 'x', 'toward'],
  ['thumbCMCAbd', 'thumb1', 'x', 'toward'], // away from the palm, which faces the viewer
  ['thumbCMCFlex', 'thumb1', 'z', 'cw'], // across the palm, toward his body
  ['thumbMP', 'thumb2', 'z', 'cw'],
  ['thumbIP', 'thumb3', 'z', 'cw'],
  ['hipFlex', 'thigh', 'x', 'toward'],
  ['hipAbd', 'thigh', 'z', 'ccw'],
  ['hipRot', 'thigh', 'y', 'imageRight'],
  ['kneeFlex', 'shin', 'x', 'away'], // the shin swings back
  ['anklePlantar', 'foot', 'x', 'imageDown'], // pointing: the toes go down
  ['ankleInv', 'foot', 'z', 'cw'], // sole in: the inner edge of his left foot (image left) lifts
  ['toe', 'toes', 'x', 'imageUp'],
];
const UNSIDED = {
  neckPitch: ['head', 'x', 'toward'], // chin down: the top of the head comes forward
  neckRoll: ['head', 'z', 'cw'], // toward his left shoulder: the top of the head goes to image right
  neckYaw: ['head', 'y', 'imageRight'], // turned to his left
  trunkFlex: ['lumbar', 'x', 'toward'],
  trunkSide: ['lumbar', 'z', 'cw'],
  trunkTwist: ['lumbar', 'y', 'imageRight'],
  pelvisDrop: ['pelvis', 'z', 'cw'], // his left side (image right) drops
  pelvisTurn: ['pelvis', 'y', 'imageRight'],
  pelvisShift: ['pelvis', 'tx', 'imageRight'], // toward his left foot
};

// a body channel moves one of the 53 bones: every degree channel but the eyes, and the pelvis shift (as R0's checks)
export const isBodyChannel = (c) => (c.unit === 'deg' && !c.id.startsWith('eye')) || c.id === 'pelvisShift';

function drivesFor(c, levels) {
  const lv = levels.find((l) => l.channel === c.id);
  if (UNSIDED[c.id]) {
    const [bone, axis, signFront] = UNSIDED[c.id];
    const d = { bone, axis, signFront };
    if (lv) { d.bones = lv.bones.slice(); d.split = 'levels'; }
    return d;
  }
  const s = c.side;
  const base = c.id.slice(0, -2);
  const finger = base.match(/^finger(MCP|PIP|DIP)_(index|middle|ring|little)$/);
  if (finger) return { bone: `${finger[2]}${{ MCP: 1, PIP: 2, DIP: 3 }[finger[1]]}_${s}`, axis: 'x', signFront: 'toward' };
  if (base === 'fingerSpread') {
    return { bone: `index1_${s}`, axis: 'z', signFront: s === 'L' ? 'ccw' : 'cw', bones: [`index1_${s}`, `ring1_${s}`, `little1_${s}`],
      note: 'the index turns toward the thumb (the sign given); the ring and little fingers turn the other way; the middle finger stays' };
  }
  const row = SIDED.find((r) => r[0] === base);
  if (!row) throw new Error(`R0b: no drives for body channel ${c.id}`);
  const [, bone, axis, signL] = row;
  return { bone: `${bone}_${s}`, axis, signFront: s === 'L' ? signL : mirrorSign(signL) };
}

// carry2d text → [lo, hi] degrees. Where the text names only the forward end, the other end is what §4.5 says the
// front cut carries in full (the row named), which is the channel's own limit.
const CARRY = {
  trunkFlex: { range: [-15, 20], from: 'the text: back about 15°, forward about 20°' },
  trunkTwist: { range: [-20, 20], from: 'the text: about ±15–20°, the far end taken' },
  shoulderFlex: { range: [-55, 60], from: 'forward: the text, 55–60° (the far end); back: §4.5 Back (extension) row, "full", the 55° cap' },
  hipFlex: { range: [-20, 50], from: 'forward: the text, 45–50° (the far end); back: §4.5 hip Back (extension) row, "full", the 20° cap' },
  kneeFlex: { range: [-4, 45], from: 'bend: the text, about 45°; straight: §4.5 Knee straight row, −4°' },
};

// ---------------------------------------------------------------------------------------------- soft regions (§2.2)
// h0Mm: tissue depth [thin, thick] from the §2.2 row; dentCapMm: the deepest dent a collision check may allow there,
// 0.6 × the thin end of the tissue. §2.4's hard cap is "dent ≤ 0.6 h" (just under the 64% seated compression), and the
// governor does not know where in the region the contact lands, so it takes the thinnest h there: no dent it allows
// can pass 0.6 h anywhere in the region, and a bone never meets a bone (§2.8: ART §2.17's collision limits stay).
// §2.5's "hand on his hip sinks 5–12 mm" fits under the hip's 15. Where §2.2's 3 N dent column asks for more than this
// (belly 18–25, seat 25–30), that is over thicker tissue; R9's flesh keeps the per-vertex 0.6 h itself.
const DENT_CAP = 0.6; // BODY_LIFE §2.4: "Hard cap: dent ≤ 0.6 h"
const dentCap = (h0) => (h0 ? Math.round(DENT_CAP * h0[0] * 1000) / 1000 : 0);
const SOFT = [
  { id: 'belly', bones: ['lumbar', 'chest'], h0Mm: [25, 40], row: '| `belly` |' },
  ...SIDES.map((s) => ({ id: `chest_${s}`, bones: ['chest'], h0Mm: [10, 20], row: '| `chest_L`, `chest_R` |' })),
  ...SIDES.map((s) => ({ id: `hip_${s}`, bones: ['pelvis'], h0Mm: [25, 40], row: '| `hip_L`, `hip_R` |' })),
  ...SIDES.map((s) => ({ id: `thigh_${s}`, bones: [`thigh_${s}`], h0Mm: [20, 50], row: '| `thigh_L`, `thigh_R` |', note: 'front and outer 20–40 mm, inner 30–50 mm' })),
  ...SIDES.map((s) => ({ id: `uarm_${s}`, bones: [`upperArm_${s}`], h0Mm: [15, 25], row: '| `uarm_L`, `uarm_R` |' })),
  ...SIDES.map((s) => ({ id: `calf_${s}`, bones: [`shin_${s}`], h0Mm: [10, 20], row: '| `calf_L`, `calf_R` |' })),
  ...SIDES.map((s) => ({ id: `cheek_${s}`, bones: ['head'], h0Mm: [10, 15], row: '| `cheek_L`, `cheek_R` |' })),
  { id: 'genital', bones: ['pelvis'], h0Mm: null, row: '| `genital` |', note: 'no tissue depth in §2.2 (—): no collision check sinks into it (cap 0) until R9 tunes it' },
  ...SIDES.map((s) => ({ id: `seat_${s}`, bones: ['pelvis', `thigh_${s}`], h0Mm: [40, 60], row: '| `seat_L`, `seat_R`', note: 'back and seated views only' })),
];

// ---------------------------------------------------------------------------------------------- body-life channels
function lifeChannels() {
  const out = [];
  // a 0–1 layer with rise and fall times (0 → 1 and 1 → 0 no faster than these), like ART §2.13's layers
  const layer = (o) => {
    const c = { id: o.id, group: o.group, unit: 'layer', min: 0, max: 1, rest: 0, art: 0, comfort: [0, 1], vUp: 1 / o.riseS, vDown: 1 / o.fallS,
      uni: o.side ? 'free' : 'one', draw: o.draw || 'R', name: o.name, src: o.src, conf: 'E' };
    if (o.side) { c.pair = `${o.id.slice(0, -2)}_${other(o.side)}`; c.side = o.side; }
    if (o.minor) c.minor = o.minor;
    if (o.speedNote) c.speedNote = o.speedNote;
    if (o.note) c.note = o.note;
    if (o.params) c.params = o.params;
    out.push(c);
  };
  const r52 = (row, nums) => ({ doc: BL, sec: '5.2', row, nums });

  // sweat sheen per zone (§5.2): rise 30 s, fall 180 s
  for (const z of ['chest', 'belly', 'back', 'neck', 'armpits', 'upperLip', 'forehead']) {
    layer({ id: `sweatBody_${z}`, group: 'sweatBody', riseS: 30, fallS: 180, name: `body sweat sheen: ${z}`,
      src: [r52('| **Body sweat sheen**', { riseS: 30, fallS: 180 })],
      note: 'specular gloss from the zone’s sheen mask. The torso starts before the face (onset about 45 s against 126 s): that order is the driver’s (R20). ART’s face `sweat` layer stays as it is; drops past 0.7 are R20’s sprites, at most 1 per zone per 20 s' });
  }
  layer({ id: 'flushBody', group: 'flushBody', riseS: 15, fallS: 120, name: 'body flush amount (upper belly → chest → neck → face)',
    src: [r52('| **Body flush**', { riseS: 15, fallS: 120 })], note: 'extends ART’s face flush; his painted flush is the floor, never removed' });
  layer({ id: 'flushBodySpread', group: 'flushBody', riseS: 15, fallS: 120, name: 'body flush spread (0 upper belly only, 1 up to the face)',
    src: [r52('| **Body flush**', { riseS: 15, fallS: 120 })], note: 'the spread has no caps of its own in §5.2; it takes the flush row’s (E)' });
  layer({ id: 'pilo', group: 'skin', riseS: 3, fallS: 10, name: 'goosebumps (arms, forearms, thighs, nape, chest)',
    src: [r52('| **Goosebumps**', { riseS: 3, fallS: 10 })], note: 'held while the cold lasts (the driver holds the target); body hair stands where the art has it' });
  for (const s of SIDES) {
    layer({ id: `nipple_${s}`, group: 'nipple', side: s, riseS: 8, fallS: 120, draw: 'V', minor: 'rest', name: 'nipple erect (blends the relaxed and erect shape states)',
      src: [r52('| **Nipples**', { riseS: 8, fallS: 120 })],
      note: 'driven by cold, goosebumps, touch and arousal; under MINOR held at rest and cannot rise (BODY_LIFE §1.5, read strictly: a minor’s touch never gets a visible response here)' });
  }
  layer({ id: 'tumesce', group: 'genital', riseS: 20, fallS: 120, draw: 'V', minor: 'rest', name: 'tumescence (flaccid, partial, full painted states)',
    src: [{ doc: BL, sec: '5.5', row: '| `tumesce` 0–1', nums: { riseS: 20, halfFallS: 60 } }],
    speedNote: 'fall cap: 1 → 0.5 within about 60 s after climax, so the cap allows half the range in 60 s; the slow second stage (0.5 → 0 over 5–15 min) is the driver’s curve, inside the cap',
    note: 'only with the adult owner; under MINOR held at rest and cannot rise (§1.5), and what is drawn shows rest at once (R5)' });
  layer({ id: 'scrotTight', group: 'genital', riseS: 1, fallS: 60, draw: 'R', minor: 'rest', name: 'scrotum tight and lifted',
    src: [{ doc: BL, sec: '5.5', row: '| `scrotTight` 0–1', nums: { riseS: 1, fallS: 60 } }],
    speedNote: 'rise: the cremaster lift takes under 1 s, so the cap allows the whole range in 1 s; the slow dartos tightening (20–40 s) is the driver’s curve inside it. Fall: 60–120 s, the fast end',
    note: 'under MINOR held at rest and cannot rise (§1.5)' });
  layer({ id: 'coldShrink', group: 'genital', riseS: 60, fallS: 120, draw: 'R', minor: 'rest', name: 'cold shrink of the flaccid rest shape',
    src: [{ doc: BL, sec: '5.5', row: '| cold shrink (rest-shape part)', nums: { riseS: 60, fallS: 120 } }],
    note: 'not named in §5.1’s list, but §5.5 gives it its own caps, so it is a channel; under MINOR held at rest (§1.5)' });
  layer({ id: 'tintWarm', group: 'skin', riseS: 60, fallS: 120, name: 'skin warmth tint, warm side (pinker): 1 = +3% skin, +5% lips and nail beds',
    src: [r52('| **Skin warmth tint**', { riseS: 60, fallS: 120 })],
    note: '§5.1 names one `tint`; it is two rows because a governor cap is per direction (up or down), and both warming and cooling have a 60 s onset and a 120 s return. Drawn tint = tintWarm − tintCold' });
  layer({ id: 'tintCold', group: 'skin', riseS: 60, fallS: 120, name: 'skin warmth tint, cold side (paler, slightly blue at lips and nail beds): 1 = −3% skin, −5% lips and nail beds',
    src: [r52('| **Skin warmth tint**', { riseS: 60, fallS: 120 })], note: 'see tintWarm' });
  // muscle tension you can see, per tone group (§2.5's groups; the face has its own AUs): it follows tone, so its caps
  // are tone's fastest: a brace reaches 0.8–1 in 60–100 ms (the whole range no faster than 60 ms), decay τ 0.5–1 s
  // (the fastest fall, from 1 at τ 0.5 s, is 2 a second)
  const tenseSrc = [r52('| **Muscle tension**', {}), { doc: BL, sec: '2.5', row: '| Startle, brace at a poke', nums: { riseMs: 60, tauS: 0.5 } }];
  for (const g of ['abs', 'pecs']) layer({ id: `tense_${g}`, group: 'tension', riseS: 0.06, fallS: 0.5, name: `visible tension: ${g}`, src: tenseSrc });
  for (const g of ['glutes', 'quads', 'hams', 'calves', 'arm']) {
    for (const s of SIDES) layer({ id: `tense_${g}_${s}`, group: 'tension', side: s, riseS: 0.06, fallS: 0.5, name: `visible tension: ${g}`, src: tenseSrc });
  }
  layer({ id: 'shiver', group: 'shake', riseS: 60, fallS: 30, name: 'shiver intensity (cold)',
    src: [r52('| **Shiver**', { riseS: 60, fallS: 30 })],
    params: { hz: [4, 8], burstHz: [0.1, 0.2], ampMm: { jaw: [0.3, 1], shoulders: [0.5, 1.5], hands: [0.5, 2] }, toneAdd: 0.2 },
    note: 'an additive bone-target layer through the governor (§5.3): 4–8 Hz rising with intensity, bursts at 0.1–0.2 Hz when the cold is strong; at 30 fps only the slow part is drawn' });
  for (const s of SIDES) {
    layer({ id: `tremor_arm_${s}`, group: 'shake', side: s, riseS: 10, fallS: 1, name: 'fatigue tremor of the held arm',
      src: [r52('| **Tremor**', {}), { doc: ART, sec: '5.13', row: 'After 10–60 s he lowers the arm', nums: { riseS: 10 } }],
      params: { hz: [8, 12], slowHz: [4, 6], ampMm: [0.05, 1], growth: [2, 14] },
      speedNote: 'rise: it builds over the discomfort timer, 10–60 s, so no faster than 10 s (E); fall: it stops within about a second of the arm coming down (E)',
      note: 'the discomfort timer covers arm poses only (hands above the shoulders, arms out past 60°), so one row per arm; 8–12 Hz with amplitude 2–14×, frequency fixed; a 4–6 Hz part joins on long holds' });
  }

  // body condition (§2.15): two-way, never forward only, never in group aging. Per-day rate caps, held by the governor
  // as speed caps (per day ÷ 86400). They are guards: never lower than what the health lane's rates need (AGING §15.5.5,
  // §15.5.6; request AGING15_R0 item 3), and never lower than the lead's interim caps (DECISIONS FG: ±0.6 kg and 0.02 a
  // week). fat is −1..+1 of the drawn range: +1 ≈ +12 kg, −1 ≈ −8 kg. One kg is 1/8 of a unit below canon and 1/12 above,
  // so a cap in kg becomes units at 1/8 (the larger), and no direction is ever cut below what it needs.
  const kgWeek = { up: Math.max(0.6, 0.5), down: Math.max(0.6, 0.75) };
  const fatDay = { up: kgWeek.up / 8 / 7, down: kgWeek.down / 8 / 7 };
  const muscleDay = { up: 0.02 / 7, down: 0.02 / 7 };
  const cond = (o) => {
    const c = { id: o.id, group: 'condition', unit: 'layer', min: o.min, max: 1, rest: o.rest, art: o.rest, comfort: [o.min, 1],
      vUp: o.day.up / DAY, vDown: o.day.down / DAY, uni: o.side ? 'free' : 'one', draw: 'R', name: o.name, src: o.src, conf: 'E',
      ratePerDay: { up: o.day.up, down: o.day.down }, measure: o.measure };
    if (o.side) { c.pair = `${o.id.slice(0, -2)}_${other(o.side)}`; c.side = o.side; }
    c.note = o.note;
    out.push(c);
  };
  const fatSrc = [
    { doc: BL, sec: '2.15', row: 'condition = { fat: -1..+1,', nums: { min: 1, max: 1 } },
    { doc: BL, sec: '2.15', row: '**Rate caps**', nums: { interimKgWeek: 0.6 } },
    { doc: AGING, sec: '15.5.5', row: 'never faster than **+0.5 kg a week**', nums: { gainKgWeek: 0.5 } },
    { doc: AGING, sec: '15.5.5', row: 'or **−0.75 kg a week** losing', nums: { lossKgWeek: 0.75 } },
  ];
  const fatNote = 'per-day caps: up = max(0.6, 0.5) kg a week, down = max(0.6, 0.75) kg a week, both ÷ 8 kg a unit ÷ 7 days. The health step (AGING §15.5.7) keeps the real pace and each region’s 0.1 px a day; these caps only stop a jump. At page load the governor’s start takes any legal value, so no catch-up waits on them';
  cond({ id: 'condFat', min: -1, rest: 0, day: fatDay, name: 'body fat, whole body, relative to canon (0 = the canon art)', src: fatSrc,
    measure: 'fat: −1..+1 of the drawn range (+1 ≈ +12 kg, −1 ≈ −8 kg); condition().fat', note: fatNote });
  // per region: BODY_LIFE §2.2's soft region ids, which AGING §15.5.9's depots use (genital has no depot)
  const depots = SOFT.map((r) => r.id).filter((id) => id !== 'genital');
  for (const id of depots) {
    const side = /_[LR]$/.test(id) ? id.slice(-1) : null;
    cond({ id: `condFat_${id}`, min: -1, rest: 0, side, day: { up: 2 * fatDay.up, down: 2 * fatDay.down }, name: `fat depot: ${id}`,
      src: [...fatSrc, { doc: AGING, sec: '15.5.7', row: 'no outline moves more than **0.1 px a day**', nums: { pxDay: 0.1 } }],
      measure: `depot −1..+1 of its own drawn range; condition().depots.${id}`,
      note: 'a depot can move on its own (the owner: only his thighs, or only his chest), so its cap is twice the whole-body cap (E: AGING §15.5.7’s 0.1 px a day per region against about 0.05 at the whole-body pace)' });
  }
  const muscleSrc = [
    { doc: BL, sec: '2.15', row: 'muscle: 0..1,', nums: { canon: 0.2 } },
    { doc: BL, sec: '2.15', row: '**Rate caps**', nums: { muscleWeek: 0.02 } },
    { doc: AGING, sec: '15.5.6', row: '| `muscle[group]`', nums: { gainPct: 1.5, lossPct: 3, hi: 0.6 } },
  ];
  const muscleNote = 'per-day caps 0.02 a week ÷ 7 both ways (DECISIONS FG). AGING §15.5.6’s own rates (gain 1.5%, loss and regain 3% of the current value a week, inside 0.05–0.6) need at most 0.018 a week, so this guard never cuts them';
  cond({ id: 'condMuscle', min: 0, rest: 0.2, day: muscleDay, name: 'muscle condition, whole body (canon 0.2: slim, soft, no visible muscle)', src: muscleSrc,
    measure: 'muscle 0..1; condition().muscle (fitness, never the momentary tone)', note: muscleNote });
  for (const g of ['pecs', 'arm_L', 'arm_R', 'abs', 'glute_L', 'glute_R', 'quad_L', 'quad_R', 'ham_L', 'ham_R', 'calf_L', 'calf_R']) {
    const side = /_[LR]$/.test(g) ? g.slice(-1) : null;
    cond({ id: `condMuscle_${g}`, min: 0, rest: 0.2, side, day: muscleDay, name: `muscle condition: ${g}`, src: muscleSrc,
      measure: `muscle 0..1; condition().muscleBy.${g} (AGING §15.5.9’s group names)`, note: muscleNote });
  }
  return out;
}

// ---------------------------------------------------------------------------------------------- the additions
export function addR0b(t) {
  // drives on every body channel, carry2dRange beside every carry2d text (key order kept: the range sits right after it)
  t.channels = t.channels.map((c) => {
    if (!isBodyChannel(c) && !c.carry2d) return c;
    const o = {};
    for (const [k, v] of Object.entries(c)) {
      o[k] = v;
      if (k === 'carry2d') {
        const cr = CARRY[c.id.replace(/_[LR]$/, '')];
        if (!cr) throw new Error(`R0b: no carry2dRange for ${c.id}`);
        o.carry2dRange = cr.range.slice();
        o.carry2dFrom = cr.from;
      }
    }
    if (isBodyChannel(c)) o.drives = drivesFor(c, t.levels);
    return o;
  });

  // the soft regions each collision check may sink into (§2.8: hand-to-body, arm-to-torso, thigh-to-thigh)
  const softFor = {
    armHip_L: ['hip_L', 'thigh_L', 'belly', 'uarm_L'], armHip_R: ['hip_R', 'thigh_R', 'belly', 'uarm_R'], thighs: ['thigh_L', 'thigh_R'],
  };
  t.checks = t.checks.map((c) => (softFor[c.id] ? { ...c, soft: { regions: softFor[c.id],
    why: 'the stop distance is shortened by the allowed dent: softDepth(region, at) from the physics lane, 0 without it (BODY_LIFE §2.8)',
    src: { doc: BL, sec: '2.8', row: '**Sinking in.**' } } } : c));

  t.meta.flags = { ...t.meta.flags, MINOR: 32 };
  t.meta.flagNotes = { ...t.meta.flagNotes, MINOR: 'a minor is at the phone (BODY_LIFE §1.5): every row marked minor "rest" cannot rise (refused and logged "minor"); its driver brings it to rest, never faster than its fall cap' };
  t.meta.drivesVocabulary = DRIVES_VOCABULARY;
  t.meta.softDepth = 'A collision check named in `checks` with a `soft` list may shorten its stop distance by softDepth(region, at), an injected function (createGovernor option softDepth; R9’s flesh). The governor passes each check its own softDepth as the third argument: 0 for a region not in its list, and otherwise the injected value made finite and kept inside [0, dentCapMm] of that region. Without the option it is 0 everywhere, so nothing changes until the physics lane exists (BODY_LIFE §2.8, §8.4).';
  t.meta.bodyLife = 'The rows in `bodyLife.channels` are body state, never set by a face or a pose: each is driven by real things (device warmth, effort, body states, real contacts; BODY_LIFE §5.1). createGovernor(table, { bodyLife: true }) adds them after R0’s channels; R0’s indices do not move. Rows marked minor "rest" cannot rise under the MINOR flag (their drivers hold them at rest, §1.5). Condition rows are two-way with per-day rate caps (ratePerDay; vUp and vDown are those ÷ 86400).';

  t.bones = bodyBones();
  t.softRegions = SOFT.map((r) => ({ id: r.id, bones: r.bones, h0Mm: r.h0Mm, dentCapMm: dentCap(r.h0Mm),
    dentCapSrc: { doc: BL, sec: '2.4', row: '- Hard cap: dent ≤ 0.6 h', rule: '0.6 × the thin end of h0Mm' },
    src: { doc: BL, sec: '2.2', row: r.row }, ...(r.note ? { note: r.note } : {}) }));
  t.bodyLife = {
    what: 'his visible reactions and his body condition (BODY_LIFE_SPEC §5.1, §5.2, §5.5, §2.15): R0b, added on top of R0',
    channels: lifeChannels(),
    events: {
      sweatDrop: { what: 'a drop sprite where sweatBody passes 0.7 on the forehead, chest or back', minIntervalS: 20, perZone: true, src: { doc: BL, sec: '5.2', row: '| **Sweat drops**' } },
      climax: { what: 'an event, not a channel: pelvic-floor contractions about 0.8 s apart, then tumesce follows its fall caps; never under MINOR', src: { doc: BL, sec: '5.5', row: '| `climax` (event)' } },
      fluid: { what: 'particles and a sheen mask, kept in the body record; not a channel', src: { doc: BL, sec: '5.5', row: '| `fluid`' } },
      blanch: { what: 'per contact, at once above 4.3 kPa: drawn from the contact record, not a channel', src: { doc: BL, sec: '5.2', row: '| **Blanch**' } },
      pressureRedness: { what: 'up to 16 marks in rest body mm, each on its own fade curve: drawn from the record, not a channel', src: { doc: BL, sec: '5.2', row: '| **Pressure redness**' } },
    },
  };
  return t;
}
