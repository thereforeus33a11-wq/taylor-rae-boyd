// Builds js/rig2/limits.json, the machine copy of his limits (ARTICULATION_SPEC §2, §3.2, with the lead decisions of
// §12 on top). Every record names the spec section and row it came from, and the numbers it took from that row, so
// tests/unit/rig2/table.test.mjs can read the row back and compare. Run: node tools/rig2/make_limits.mjs
// The table test also checks that this script reproduces the file byte for byte, so the two can never drift apart.
// Plain data only: no clock, no randomness.

import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { addR0b } from './make_limits_r0b.mjs'; // R0b: body-life rows, drives, carry2dRange, soft regions (additions only)

const SIDES = ['L', 'R'];
const other = (s) => (s === 'L' ? 'R' : 'L');

// face speed rule (§2.1, §2.19): the peak speed of a bell-shaped move that reaches 95% in T_min
const faceV = (range, tMin) => (1.9 * range) / tMin;

export function buildLimits() {
  const channels = [];
  const add = (c) => { channels.push(c); return c; };

  // ---------------------------------------------------------------- face action units, one per side
  // [name, AU label, region, T_min s, uni, src row, extra]
  const AUS = [
    ['AU1', 'browInnerUp', 'brows', 0.13, 'hard', { sec: '2.3', row: '| browInnerUp |', nums: { tMinMs: 130 } }],
    ['AU2', 'browOuterUp', 'brows', 0.13, 'yes', { sec: '2.3', row: '| browOuterUp |', nums: { tMinMs: 130 } }],
    ['AU4', 'browLower', 'brows', 0.15, 'au4', { sec: '2.3', row: '| browLower |', nums: { tMinMs: 150 } }],
    ['AU5', 'upper lid raiser', 'lids', 0.10, 'hard', { sec: '2.4', row: '| AU5 upper lid raiser |', nums: { tMinMs: 100 } }],
    ['AU7', 'lid tightener', 'lids', 0.12, 'yes', { sec: '2.4', row: '| AU7 lid tightener |', nums: { tMinMs: 120 } }],
    ['AU6', 'cheekRaise', 'lids', 0.20, 'yes', { sec: '2.4', row: '| AU6 cheek raiser |', nums: { tMinMs: 200 } }],
    ['droop', 'droop (AU41/42/43)', 'lids', 0.20, 'yes', { sec: '2.4', row: '| droop (AU41', nums: { tMinMs: 200 } }],
    ['AU46', 'wink', 'lids', 0.15, 'yes', { sec: '2.4', row: '| AU46 wink |', nums: { tUpMs: 150, tDownMs: 250 } }],
    ['AU9', 'noseWrinkle', 'nose', 0.20, 'hard', { sec: '2.7', row: '| noseWrinkle |', nums: { tMinMs: 200 } }],
    ['AU38', 'nostrilFlare', 'nose', 0.15, 'no', { sec: '2.7', row: '| nostrilFlare |', nums: { tMinMs: 150 } }],
    ['AU39', 'nostrilNarrow', 'nose', 0.15, 'no', { sec: '2.7', row: '| nostrilNarrow |', nums: { tMinMs: 150 } }],
    ['AU10', 'upperLipRaise', 'mouth', 0.13, 'yes', { sec: '2.8', row: '| upperLipRaise |', nums: { tMinMs: 130 } }],
    ['AU23', 'lipTighten', 'mouth', 0.12, 'no', { sec: '2.8', row: '| lipTighten |', nums: { tMinMs: 120 } }],
    ['AU24', 'lipPress', 'mouth', 0.10, 'no', { sec: '2.8', row: '| lipPress |', nums: { tMinMs: 100 } }],
    ['AU28', 'lipSuck', 'mouth', 0.15, 'yes', { sec: '2.8', row: '| lipSuck |', nums: { tMinMs: 150 } }],
    ['AU18', 'pucker', 'mouth', 0.12, 'no', { sec: '2.8', row: '| pucker |', nums: { tMinMs: 120 } }],
    ['AU22', 'funnel', 'mouth', 0.12, 'no', { sec: '2.8', row: '| funnel |', nums: { tMinMs: 120 } }],
    ['AU16', 'lowerLipDown', 'mouth', 0.13, 'yes', { sec: '2.8', row: '| lowerLipDown |', nums: { tMinMs: 130 } }],
    ['AU17', 'chinRaise', 'mouth', 0.15, 'no', { sec: '2.8', row: '| chinRaise |', nums: { tMinMs: 150 } }],
    ['AU25', 'lipsPart', 'mouth', 0.08, 'no', { sec: '2.8', row: '| lipsPart |', nums: { tMinMs: 80 } }],
    ['AU12', 'Lip corner puller', 'mouthCorner', 0.13, 'yes', { sec: '2.9', row: '| Lip corner puller |', nums: { tMinMs: 130 } }],
    ['AU13', 'Sharp puller', 'mouthCorner', 0.15, 'yes', { sec: '2.9', row: '| Sharp puller |', nums: { tMinMs: 150 } }],
    ['AU14', 'Dimpler', 'mouthCorner', 0.13, 'yes', { sec: '2.9', row: '| Dimpler |', nums: { tMinMs: 130 } }],
    ['AU15', 'Corner depressor', 'mouthCorner', 0.13, 'yes', { sec: '2.9', row: '| Corner depressor |', nums: { tMinMs: 130 } }],
    ['AU20', 'Lip stretcher', 'mouthCorner', 0.13, 'yes', { sec: '2.9', row: '| Lip stretcher |', nums: { tMinMs: 130 } }],
    ['AU34', 'puff', 'cheeks', 0.25, 'yes', { sec: '2.6', row: '| puff |', nums: { tMinMs: 250 } }],
    ['AU35', 'suck', 'cheeks', 0.25, 'no', { sec: '2.6', row: '| suck |', nums: { tMinMs: 250 } }],
  ];
  for (const [au, name, region, tMin, uni, src] of AUS) {
    for (const s of SIDES) {
      let vUp = faceV(1, tMin), vDown = vUp;
      let speedNote;
      if (au === 'AU5') { vDown = vUp / 1.3; speedNote = 'lid up is active, lid down passive and 1.3x slower (§2.19, Becker & Fuchs 1988)'; }
      if (au === 'droop') { vUp = vUp / 1.3; speedNote = 'more droop moves the lid down: passive, 1.3x slower (§2.19)'; }
      if (au === 'AU7') { vUp = vUp / 1.3; speedNote = 'more AU7 moves the upper lid down: passive, 1.3x slower (§2.19 upper lid row, which names AU7)'; }
      if (au === 'AU46') { vUp = faceV(1, 0.15); vDown = faceV(1, 0.25); speedNote = 'close 150 ms, open 250 ms (§2.4)'; }
      const c = add({
        id: `${au}_${s}`, group: `${region}_${s}`, unit: 'au', min: 0, max: 1, rest: 0, art: 0, comfort: [0, 1],
        tMin: au === 'AU46' ? undefined : tMin, vUp, vDown, uni, pair: `${au}_${other(s)}`, side: s, draw: 'R',
        name, src: [src], conf: 'E',
        note: 'FACS action unit, 0 to 1; 1.0 = his own maximum (E). Face Comfort is the whole range (§2.15).',
      });
      if (speedNote) c.speedNote = speedNote;
    }
  }

  // ---------------------------------------------------------------- face channels with one value for both sides
  add({ id: 'blink', group: 'lids', unit: 'au', min: 0, max: 1, rest: 0, art: 0, comfort: [0, 1], vUp: faceV(1, 0.07), vDown: faceV(1, 0.12),
    uni: 'one', draw: 'R', name: 'blink (both eyes)', src: [{ sec: '2.19', row: '| Blink |', nums: { tUpMs: 70, tDownMs: 120 } }], conf: 'V',
    speedNote: 'closing at its fastest 70 ms, opening at its fastest 120 ms; the blink generator shapes the profile inside these caps',
    note: 'the upper lid slides down to the closed line; never a fade (§5.11)' });
  add({ id: 'lipTuck', group: 'mouth', unit: 'au', min: 0, max: 1, rest: 0, art: 0, comfort: [0, 1], tMin: 0.08, vUp: faceV(1, 0.08), vDown: faceV(1, 0.08),
    uni: 'one', draw: 'R', name: 'lip tuck (f/v)', src: [{ sec: '2.8', row: '| lipTuck |', nums: { tMinMs: 80 } }], conf: 'E' });
  add({ id: 'AU21', group: 'neckFace', unit: 'au', min: 0, max: 1, rest: 0, art: 0, comfort: [0, 1], tMin: 0.2, vUp: faceV(1, 0.2), vDown: faceV(1, 0.2),
    uni: 'one', draw: 'R', name: 'neck cords', src: [{ sec: '2.13', row: '**AU21 neck cords**', nums: {} }], conf: 'E',
    note: 'no T_min in the spec; 200 ms taken as for AU6/AU9 (E)' });
  add({ id: 'jawGap', group: 'jaw', unit: 'mm', min: 0, max: 50, rest: 2, art: 2, comfort: [0, 50], vUp: 200, vDown: 250,
    uni: 'one', draw: 'R', name: 'incisor gap (AU26/27)',
    src: [{ sec: '2.10', row: '| jawGap G', nums: { max: 50, rest: 2, vUp: 200, vDown: 250 } }], conf: 'V',
    note: 'opening 200 mm/s, closing 250 mm/s. Speech <= 18 mm unless SHOUT is set (shouting, laughing or yawning), see constraints.' });
  add({ id: 'jawSide', group: 'jaw', unit: 'mm', min: -10, max: 10, rest: 0, art: 0, comfort: [-10, 10], vUp: 60, vDown: 60,
    uni: 'one', draw: 'R', name: 'jaw side (AU30)', src: [{ sec: '2.10', row: '| jawSide (AU30)', nums: { max: 10, vUp: 60 } }], conf: 'T' });
  add({ id: 'jawForward', group: 'jaw', unit: 'mm', min: 0, max: 8, rest: 0, art: 0, comfort: [0, 8], vUp: 60, vDown: 60,
    uni: 'one', draw: 'F', name: 'jaw forward (AU29)', src: [{ sec: '2.10', row: '| jawForward (AU29)', nums: { max: 8, vUp: 60 } }], conf: 'T',
    note: 'front view: a z-switch of the lower teeth' });
  add({ id: 'AU31', group: 'jaw', unit: 'au', min: 0, max: 1, rest: 0, art: 0, comfort: [0, 1], tMin: 0.1, vUp: faceV(1, 0.1), vDown: faceV(1, 0.1),
    uni: 'one', draw: 'R', name: 'jaw clench', src: [{ sec: '2.10', row: '| jawClench (AU31)', nums: { tMinMs: 100 } }], conf: 'E' });
  add({ id: 'tongueOut', group: 'tongue', unit: 'mm', min: -10, max: 30, rest: -10, art: -10, comfort: [-10, 30], tMin: 0.15,
    vUp: faceV(40, 0.15), vDown: faceV(40, 0.15), uni: 'one', draw: 'F', name: 'tongue tip past the upper incisor edge',
    src: [{ sec: '2.12', row: '| tongueOut p', nums: { min: 10, max: 30, rest: 10, tMinMs: 150 } }], conf: 'T' });
  add({ id: 'tongueTipUp', group: 'tongue', unit: 'au', min: 0, max: 1, rest: 0, art: 0, comfort: [0, 1], tMin: 0.06,
    vUp: faceV(1, 0.06), vDown: faceV(1, 0.06), uni: 'one', draw: 'R', name: 'tongue tip lift',
    src: [{ sec: '2.12', row: '| tongueTipUp e', nums: { tMinMs: 60 } }], conf: 'T' });
  add({ id: 'tongueSide', group: 'tongue', unit: 'mm', min: -10, max: 10, rest: 0, art: 0, comfort: [-10, 10], tMin: 0.15,
    vUp: faceV(20, 0.15), vDown: faceV(20, 0.15), uni: 'one', draw: 'R', name: 'tongue to one side (AU19)',
    src: [{ sec: '2.12', row: '| tongueSide s', nums: { max: 10, tMinMs: 150 } }], conf: 'E' });

  // ---------------------------------------------------------------- eyes (each eye on its own, so vergence is real)
  for (const s of SIDES) {
    // + yaw = toward his left. His left eye turns toward the nose (his right) by 5.2 deg in the art; his right eye toward his left.
    add({ id: `eyeYaw_${s}`, group: 'eyes', unit: 'deg', min: -45, max: 45, rest: 0, art: s === 'L' ? -5.2 : 5.2, comfort: [-45, 45],
      pref: [-20, 20], vUp: 500, vDown: 500, uni: 'yes', pair: `eyeYaw_${other(s)}`, side: s, draw: 'R', name: 'eye turn (+ = his left)',
      src: [{ sec: '2.5', row: '| yaw θ', nums: { max: 45, min: 45, art: 5.2 } }, { sec: '2.19', row: '| Eyes |', nums: { vUp: 500 } }], conf: 'V',
      note: 'pref is the ±15–20° planner preference (past it the head joins, §5.12); it is never a governor clamp (§2.15)' });
    add({ id: `eyePitch_${s}`, group: 'eyes', unit: 'deg', min: -47, max: 28, rest: 0, art: 0, comfort: [-47, 28],
      pref: [-25, 15], vUp: 500, vDown: 500, uni: 'yoked', pair: `eyePitch_${other(s)}`, side: s, draw: 'R', name: 'eye pitch (+ = up)',
      src: [{ sec: '2.5', row: '| pitch φ', nums: { max: 28, min: 47, prefHi: 15, prefLo: 25 } }, { sec: '2.19', row: '| Eyes |', nums: { vUp: 500 } }], conf: 'V',
      note: 'yoked: the two eyes pitch together within 1° (constraint eyePitchTogether); signed degrees, so no AU-style asymmetry rule' });
  }

  // ---------------------------------------------------------------- physiology layers (state, never set by a face)
  const layer = (id, rise, fall, row, nums, conf, note) => add({ id, group: 'physiology', unit: 'layer', min: 0, max: 1, rest: 0, art: 0,
    comfort: [0, 1], vUp: 1 / rise, vDown: 1 / fall, uni: 'one', draw: 'R', name: row, src: [{ sec: '2.13', row: `| ${row} |`, nums }], conf,
    note: note || 'speed cap = 1 / (0 to 1 time); state-driven, never gated by EFFORT' });
  layer('flush', 8, 90, 'Flush amount', { riseS: 8, fallS: 90 }, 'T', 'his painted flush is the floor, never removed (0 = the painted flush)');
  layer('flushSpread', 15, 120, 'Flush spread', { riseS: 15, fallS: 120 }, 'T');
  layer('tears', 2, 20, 'Wet eyes / tears', { riseS: 2, fallS: 20 }, 'T');
  layer('sweat', 20, 120, 'Sweat sheen', { riseS: 20, fallS: 120 }, 'T');
  layer('saliva', 15, 0.4, 'Saliva', { riseS: 15, fallS: 0.4 }, 'E');
  add({ id: 'pupil', group: 'physiology', unit: 'mm', min: 2, max: 8, rest: 4, art: 4, comfort: [2, 8], vUp: 2.5, vDown: 7, uni: 'one', draw: 'R',
    name: 'pupil diameter', src: [{ sec: '2.13', row: '| Pupil diameter', nums: { min: 2, max: 8, vUp: 2.5, vDown: 7 } }, { sec: '2.5', row: '| pupil diameter p', nums: { rest: 4 } }],
    conf: 'V', note: 'round only, never a slit or a dot; dilate 2.5 mm/s (vUp), constrict 7 mm/s (vDown); the 200–250 ms latency belongs to the generator' });

  // ---------------------------------------------------------------- body joints (degrees from anatomical zero)
  const body = (o) => add({ unit: 'deg', uni: 'body', rest: 0, art: 0, ...o });
  const R215 = (row, nums) => ({ sec: '2.15', row, nums });

  body({ id: 'neckPitch', group: 'neck', min: -75, max: 60, comfort: [-30, 25], min2d: -20, max2d: 20, vUp: 780, vDown: 780, draw: 'P', drawAlso: 'F',
    name: 'neck + head pitch (+ = chin down)', conf: 'T',
    drawing: 'drawing limit, not a human one: the front painting carries head pitch to ±20° until pitched-head art exists (§12.1); the human cap stays for a 3D body',
    src: [R215('chin down (flexion)', { max: 60, comfortHi: 25, vUp: 780 }), R215('Neck + head chin up', { min: 75, comfortLo: 30 })],
    note: 'whole neck; the skeleton shares it between head (upper) and neckLow (lower) by the split in levels: 10/50 down, 15/60 up' });
  body({ id: 'neckRoll', group: 'neck', min: -40, max: 40, comfort: [-15, 15], art: -5, vUp: 780, vDown: 780, draw: 'R',
    name: 'neck + head tilt (+ = toward his left shoulder)', conf: 'T',
    src: [R215('Neck + head tilt', { max: 40, min: 40, comfortHi: 15, art: 5 })],
    note: 'art: the head is rolled about 5° toward his right shoulder (eye-axis slope −0.087)' });
  body({ id: 'neckYaw', group: 'neck', min: -75, max: 75, comfort: [-35, 35], min2d: -25, max2d: 25, art: -10, vUp: 780, vDown: 780, draw: 'P',
    name: 'neck + head turn (+ = turned to his left)', conf: 'T',
    drawing: 'drawing limit, not a human one: the front painting carries head turn to ±25° until the three-quarter face rigs exist (§12.1); the human cap stays for a 3D body',
    src: [R215('Neck + head turn', { max: 75, min: 75, comfortHi: 35 })],
    note: 'art turn about 8–12° toward his right (E), taken as −10' });
  body({ id: 'trunkFlex', group: 'trunk', min: -30, max: 70, comfort: [-15, 30], vUp: 150, vDown: 150, draw: 'F', name: 'trunk bend (+ = forward)', conf: 'V',
    src: [R215('**Trunk** bend forward', { max: 70, comfortHi: 30, vUp: 150 }), R215('Trunk arch back', { min: 30, comfortLo: 15 })],
    carry2d: 'forward about 20°, back about 15° (§4.5); beyond is side art (X)' });
  body({ id: 'trunkSide', group: 'trunk', min: -30, max: 30, comfort: [-10, 10], vUp: 150, vDown: 150, draw: 'R', name: 'trunk side-bend (+ = to his left)', conf: 'V',
    src: [R215('Trunk side-bend', { max: 30, min: 30, comfortHi: 10 })] });
  body({ id: 'trunkTwist', group: 'trunk', min: -40, max: 40, comfort: [-20, 20], vUp: 150, vDown: 150, draw: 'P', name: 'trunk twist (+ = to his left)', conf: 'V',
    src: [R215('Trunk twist', { max: 40, min: 40, comfortHi: 20 })], carry2d: 'about ±15–20° by parallax, then a three-quarter torso (V)' });
  body({ id: 'pelvisDrop', group: 'stance', min: -10, max: 10, comfort: [-8, 8], vUp: 150, vDown: 150, draw: 'R', name: 'pelvis drop (+ = his left side drops)', conf: 'E',
    src: [R215('**Pelvis** drop', { max: 10, comfortHi: 8 })], speedNote: 'moves with the trunk: the trunk cap 150°/s (E)' });
  body({ id: 'pelvisTurn', group: 'stance', min: -10, max: 10, comfort: [-5, 5], vUp: 150, vDown: 150, draw: 'P', name: 'pelvis turn (+ = to his left)', conf: 'E',
    src: [R215('Pelvis turn', { max: 10, comfortHi: 5 })], speedNote: 'moves with the trunk: the trunk cap 150°/s (E)' });
  body({ id: 'pelvisShift', group: 'stance', unit: 'mm', min: -110, max: 110, comfort: [-110, 110], vUp: 300, vDown: 300, draw: 'R',
    name: 'pelvis side shift (+ = toward his left foot)', conf: 'E', src: [R215('Pelvis position', {})],
    note: 'range E: hips over either foot (feet about 180 mm apart) plus a little; the balance check is the real limit. Cap E: a 60 mm weight shift needs about 225 mm/s at 0.5 s' });

  for (const s of SIDES) {
    const arm = `arm${s}`, hand = `hand${s}`;
    body({ id: `clavElev_${s}`, group: arm, side: s, pair: `clavElev_${other(s)}`, min: -5, max: 40, comfort: [-5, 15], vUp: 300, vDown: 300, draw: 'R',
      name: 'clavicle shrug (+ = up)', conf: 'T', src: [R215('**Clavicle** shrug up', { max: 40, comfortHi: 15, vUp: 300 }), R215('Clavicle down', { min: 5 })],
      note: 'comfort down to −5: the down row has no comfort band, so its whole range is comfortable (the slump pose uses it)' });
    body({ id: `clavProt_${s}`, group: arm, side: s, pair: `clavProt_${other(s)}`, min: -25, max: 25, comfort: [-10, 10], vUp: 300, vDown: 300, draw: 'F',
      name: 'clavicle roll (+ = forward)', conf: 'T', src: [R215('Clavicle roll forward', { max: 25, min: 25, comfortHi: 10 })] });
    body({ id: `shoulderAbd_${s}`, group: arm, side: s, pair: `shoulderAbd_${other(s)}`, min: -40, max: 175, comfort: [-40, 120], art: 34, vUp: 700, vDown: 700, draw: 'R',
      name: 'shoulder out to the side (+) / across (−)', conf: 'V',
      src: [R215('**Shoulder** out to the side', { max: 175, comfortHi: 120, art: 34, vUp: 700 }), R215('Shoulder across', { min: 40 })] });
    body({ id: `shoulderFlex_${s}`, group: arm, side: s, pair: `shoulderFlex_${other(s)}`, min: -55, max: 175, comfort: [-30, 120], vUp: 700, vDown: 700, draw: 'F',
      name: 'shoulder forward (+) / back (−)', conf: 'V',
      src: [R215('Shoulder forward (flexion)', { max: 175, comfortHi: 120 }), R215('Shoulder back (extension)', { min: 55, comfortLo: 30 })],
      carry2d: 'to about 55–60° by foreshortening, then the arm-toward-viewer pieces (V)' });
    body({ id: `shoulderRot_${s}`, group: arm, side: s, pair: `shoulderRot_${other(s)}`, min: -70, max: 90, comfort: [-60, 60], vUp: 700, vDown: 700, draw: 'V',
      name: 'shoulder rotation (+ = outward)', conf: 'T', src: [R215('Shoulder rotation in / out', { min: 70, max: 90, comfortHi: 60 })],
      note: 'art value measured by the canon pass; 0 until then' });
    body({ id: `elbowFlex_${s}`, group: arm, side: s, pair: `elbowFlex_${other(s)}`, min: -5, max: 145, comfort: [0, 140], art: 12, vUp: 900, vDown: 900, draw: 'R', drawAlso: 'F',
      name: 'elbow bend', conf: 'V', src: [R215('**Elbow** bend', { max: 145, min: 5, comfortHi: 140, vUp: 900 })], note: 'art 10–15° (E), taken as 12' });
    body({ id: `forearmSup_${s}`, group: arm, side: s, pair: `forearmSup_${other(s)}`, min: -80, max: 85, comfort: [-80, 85], art: -75, vUp: 900, vDown: 900, draw: 'V',
      name: 'forearm palm up (+) / palm down (−)', conf: 'T', src: [R215('Forearm palm down / up', { min: 80, max: 85, comfortLo: 80, comfortHi: 85, art: 75 })],
      speedNote: 'as the elbow (E)' });
    body({ id: `wristFlex_${s}`, group: arm, side: s, pair: `wristFlex_${other(s)}`, min: -75, max: 80, comfort: [-40, 40], art: 5, vUp: 1000, vDown: 1000, draw: 'F',
      name: 'wrist bend (+ = toward the palm)', conf: 'V', src: [R215('**Wrist** bend toward palm', { max: 80, min: 75, comfortHi: 40, vUp: 1000 })],
      note: 'art: slight flexion (E 5°)' });
    body({ id: `wristDev_${s}`, group: arm, side: s, pair: `wristDev_${other(s)}`, min: -20, max: 30, comfort: [-10, 15], art: 10, vUp: 1000, vDown: 1000, draw: 'R',
      name: 'wrist side bend (+ = little-finger side)', conf: 'V', src: [R215('Wrist thumb-side', { min: 20, max: 30, comfortLo: 10, comfortHi: 15 })],
      note: 'art: ulnar drift (E 10°)' });
    const cascade = { index: [10, 10], middle: [17, 15], ring: [23, 20], little: [30, 30] };
    for (const f of ['index', 'middle', 'ring', 'little']) {
      const [mcpArt, pipArt] = cascade[f];
      body({ id: `fingerMCP_${f}_${s}`, group: hand, side: s, pair: `fingerMCP_${f}_${other(s)}`, min: -30, max: 90, comfort: [-30, 61], art: mcpArt, vUp: 1000, vDown: 1000,
        draw: 'F', name: `${f} knuckle bend`, conf: 'V', src: [R215('**Finger** knuckle', { max: 90, min: 30, comfortHi: 61, vUp: 1000 })],
        note: 'art: the rest cascade, index about 10° to little about 30° (E)' });
      body({ id: `fingerPIP_${f}_${s}`, group: hand, side: s, pair: `fingerPIP_${f}_${other(s)}`, min: 0, max: 105, comfort: [0, 60], art: pipArt, vUp: 1000, vDown: 1000,
        draw: 'F', name: `${f} middle joint`, conf: 'V', src: [R215('Finger middle joint', { max: 105, comfortHi: 60 })] });
      body({ id: `fingerDIP_${f}_${s}`, group: hand, side: s, pair: `fingerDIP_${f}_${other(s)}`, min: 0, max: 80, comfort: [0, 40], art: (pipArt * 2) / 3, vUp: 1000, vDown: 1000,
        draw: 'F', name: `${f} tip joint`, conf: 'V', src: [R215('Finger tip joint', { max: 80 })],
        note: 'comfort 40 = 2/3 of the PIP comfort 60, so the DIP = 2/3 PIP tie (test D4, within 0.5°) never meets the comfort gate; Hume gives about 39' });
    }
    body({ id: `fingerSpread_${s}`, group: hand, side: s, pair: `fingerSpread_${other(s)}`, min: 0, max: 25, comfort: [0, 25], art: 5, vUp: 1000, vDown: 1000, draw: 'R',
      name: 'spread between neighbouring fingers', conf: 'T', src: [R215('Finger spread', { max: 25 })], speedNote: 'as the fingers (E)' });
    body({ id: `palmCup_${s}`, group: hand, side: s, pair: `palmCup_${other(s)}`, min: 0, max: 30, comfort: [0, 30], vUp: 1000, vDown: 1000, draw: 'F',
      name: 'palm cupping (5th palm bone flex)', conf: 'E', src: [{ sec: '4.5', row: '| Palm cupping', nums: { max: 30 } }], speedNote: 'as the fingers (E)' });
    body({ id: `thumbCMCAbd_${s}`, group: hand, side: s, pair: `thumbCMCAbd_${other(s)}`, min: 0, max: 65, comfort: [0, 65], vUp: 1000, vDown: 1000, draw: 'F',
      name: 'thumb base away from the palm', conf: 'V', src: [R215('**Thumb** base', { max: 65 })], note: 'art as drawn: the canon pass measures it' });
    body({ id: `thumbCMCFlex_${s}`, group: hand, side: s, pair: `thumbCMCFlex_${other(s)}`, min: 0, max: 40, comfort: [0, 40], vUp: 1000, vDown: 1000, draw: 'F',
      name: 'thumb base bend', conf: 'V', src: [R215('**Thumb** base', { max: 40 })] });
    body({ id: `thumbMP_${s}`, group: hand, side: s, pair: `thumbMP_${other(s)}`, min: 0, max: 55, comfort: [0, 21], vUp: 1000, vDown: 1000, draw: 'F',
      name: 'thumb MP bend', conf: 'V', src: [R215('Thumb MP', { max: 55, comfortHi: 21 })], note: 'comfort stays at Hume’s value (§12.6)' });
    body({ id: `thumbIP_${s}`, group: hand, side: s, pair: `thumbIP_${other(s)}`, min: -15, max: 80, comfort: [-15, 18], vUp: 1000, vDown: 1000, draw: 'F',
      name: 'thumb tip bend (+) / back (−)', conf: 'V', src: [R215('Thumb MP', { max: 80, min: 15, comfortHi: 18 })], note: 'comfort stays at Hume’s value (§12.6)' });

    const leg = 'stance';
    body({ id: `hipFlex_${s}`, group: leg, side: s, pair: `hipFlex_${other(s)}`, min: -20, max: 130, maxActive: 120, comfort: [-10, 90], vUp: 500, vDown: 500, draw: 'F',
      name: 'hip forward (+) / back (−)', conf: 'V',
      src: [R215('**Hip** forward', { max: 130, maxActive: 120, comfortHi: 90, vUp: 500 }), R215('Hip back', { min: 20, comfortLo: 10 })],
      note: '§12.6: 120° is the cap he reaches himself (active); 130° is the hard limit under outside force (PASSIVE flag)',
      carry2d: 'about 45–50° (a knee lift); sitting is X' });
    body({ id: `hipAbd_${s}`, group: leg, side: s, pair: `hipAbd_${other(s)}`, min: -30, max: 45, comfort: [-30, 20], vUp: 500, vDown: 500, draw: 'R',
      name: 'hip out (+) / across (−)', conf: 'T', src: [R215('Hip out / across', { max: 45, min: 30, comfortHi: 20 })] });
    body({ id: `hipRot_${s}`, group: leg, side: s, pair: `hipRot_${other(s)}`, min: -40, max: 50, comfort: [-40, 50], vUp: 500, vDown: 500, draw: 'V',
      name: 'hip rotation (+ = outward)', conf: 'T', src: [R215('Hip rotation in / out', { min: 40, max: 50 })] });
    body({ id: `kneeFlex_${s}`, group: leg, side: s, pair: `kneeFlex_${other(s)}`, min: -4, max: 135, comfort: [0, 20], art: 3, vUp: 600, vDown: 600, draw: 'F',
      name: 'knee bend', conf: 'V', src: [R215('**Knee** bend', { max: 135, min: 4, comfortHi: 20, vUp: 600 })],
      note: 'art 0–5° (E), taken as 3', carry2d: 'about 45° standing; squat and kneel are X' });
    body({ id: `anklePlantar_${s}`, group: leg, side: s, pair: `anklePlantar_${other(s)}`, min: -20, max: 50, comfort: [-10, 30], vUp: 400, vDown: 400, draw: 'F',
      name: 'ankle point (+) / toes up (−)', conf: 'V', src: [R215('**Ankle** toes up', { min: 20, max: 50, comfortLo: 10, comfortHi: 30, vUp: 400 })] });
    body({ id: `ankleInv_${s}`, group: leg, side: s, pair: `ankleInv_${other(s)}`, min: -15, max: 30, comfort: [-15, 30], vUp: 400, vDown: 400, draw: 'R',
      name: 'sole in (+) / out (−)', conf: 'T', src: [R215('Ankle sole in', { max: 30, min: 15 })] });
    body({ id: `toe_${s}`, group: leg, side: s, pair: `toe_${other(s)}`, min: -40, max: 70, comfort: [-40, 40], vUp: 400, vDown: 400, draw: 'F',
      name: 'big toe up (+) / down (−), bare feet only', conf: 'T', src: [R215('**Big toe**', { max: 70, min: 40, comfortHi: 40 })], speedNote: 'as the ankle (E)' });
  }
  for (const c of channels) if (c.uni === 'body' && c.side) c.uni = 'free';
  for (const c of channels) if (c.uni === 'body') c.uni = 'one';
  for (const c of channels) if (c.tMin === undefined) delete c.tMin;

  // ---------------------------------------------------------------- derived quantities (§12.4): the governor checks these values themselves
  const derived = [];
  const D = (o) => { derived.push(o); return o; };
  const HW = { L: 40, R: 36.7 }; // half mouth width at rest per side, px (pucker 0.3 of it = 12 / 11 px, §2.8)
  for (const s of SIDES) {
    D({ id: `irisV_${s}`, unit: 'D', op: 'sinDeg', of: `eyePitch_${s}`, k: -1.03, formula: 'iris vertical move = −1.03·sin(pitch), + = down; also the current iris top T_iris', src: { sec: '2.4', row: 'T_iris = −1.03·sin φ' } });
    D({ id: `browMax_${s}`, unit: 'au', op: 'max', of: [`AU1_${s}`, `AU2_${s}`], formula: 'max(AU1, AU2)', src: { sec: '2.4', row: '| Brow push |' } });
    D({ id: `smileLidPush_${s}`, unit: 'au', op: 'hinge', of: `AU12_${s}`, at: 0.5, k: 1, formula: 'max(0, AU12 − 0.5)', src: { sec: '2.6', row: '| Passive lift from a strong smile |' } });
    D({ id: `lidUopen_${s}`, unit: 'D', op: 'linear', c: 0.32,
      terms: { [`AU5_${s}`]: -0.41, [`AU7_${s}`]: 0.10, [`AU6_${s}`]: 0.04, [`AU4_${s}`]: 0.06, [`browMax_${s}`]: -0.03, [`irisV_${s}`]: 0.9 },
      formula: 'U before closing = U0 0.32 − 0.41·AU5 + 0.10·AU7 + 0.04·AU6 + 0.06·AU4 − 0.03·max(AU1,AU2) + 0.9·irisV', src: { sec: '2.4', row: '| AU5 upper lid raiser |' } });
    D({ id: `lidLopen_${s}`, unit: 'D', op: 'linear', c: 1.0,
      terms: { [`AU7_${s}`]: -0.22, [`AU6_${s}`]: -0.26, [`irisV_${s}`]: 0.25, [`smileLidPush_${s}`]: -0.2 },
      formula: 'L before the blink = L0 1.0 − 0.22·AU7 − 0.26·AU6 + 0.25·irisV − 0.10·2·max(0, AU12 − 0.5)', src: { sec: '2.4', row: '| AU7 lid tightener |' } });
    D({ id: `lidClosedLine_${s}`, unit: 'D', op: 'linear', c: -0.06, terms: { [`lidLopen_${s}`]: 1 }, formula: 'L_c = L − 0.06D', src: { sec: '2.4', row: 'Closed line, L_c' } });
    D({ id: `lidShut_${s}`, unit: 'au', op: 'orProd', of: [`droop_${s}`, `AU46_${s}`], formula: '1 − (1 − droop)(1 − AU46)', src: { sec: '2.4', row: '| droop (AU41' } });
    D({ id: `lidUshut_${s}`, unit: 'D', op: 'lerp', a: `lidUopen_${s}`, b: `lidClosedLine_${s}`, t: `lidShut_${s}`, formula: 'lerp(U, L_c, droop and wink)', src: { sec: '2.4', row: '| droop (AU41' } });
    D({ id: `lidU_${s}`, unit: 'D', op: 'lerp', a: `lidUshut_${s}`, b: `lidClosedLine_${s}`, t: 'blink', formula: 'upper lid margin U = lerp(…, L_c, blink)', src: { sec: '2.4', row: '| blink b |' } });
    D({ id: `lidL_${s}`, unit: 'D', op: 'linear', c: 0, terms: { [`lidLopen_${s}`]: 1, blink: -0.06 }, formula: 'lower lid margin L = L − 0.06D·blink', src: { sec: '2.4', row: '| blink b |' } });
    D({ id: `lidOpening_${s}`, unit: 'D', op: 'linear', c: 0, terms: { [`lidL_${s}`]: 1, [`lidU_${s}`]: -1 }, formula: 'L − U (the lids never cross)', src: { sec: '2.17', row: '| Lids |' } });
    D({ id: `lidWhiteAbove_${s}`, unit: 'D', op: 'linear', c: 0, terms: { [`lidU_${s}`]: 1, [`irisV_${s}`]: -1 }, formula: 'U − T_iris (≥ −0.12D: at most 4 px of white above the iris)', src: { sec: '2.17', row: '| Lids |' } });
    // the white that really shows above the iris: it ends at the iris top, or at the lower lid when the iris top is
    // hidden under it (closed lids, a squint in deep downgaze). So closed lids show no white, and a wide-open eye whose
    // iris has sunk under the lower lid shows all its opening as white, and that counts too.
    D({ id: `lidIrisTopSeen_${s}`, unit: 'D', op: 'min', of: [`irisV_${s}`, `lidL_${s}`], formula: 'min(T_iris, L): where the white above the iris ends', src: { sec: '2.17', row: '| Lids |' } });
    D({ id: `lidWhiteShown_${s}`, unit: 'D', op: 'linear', c: 0, terms: { [`lidU_${s}`]: 1, [`lidIrisTopSeen_${s}`]: -1 }, formula: 'U − min(T_iris, L) (≥ −0.12D: at most 4 px of white showing above the iris)', src: { sec: '2.17', row: '| Lids |' } });
    D({ id: `browMidUp_${s}`, unit: 'px', op: 'linear', c: 0, terms: { [`AU1_${s}`]: 6, [`AU2_${s}`]: 9, [`AU4_${s}`]: -7 }, formula: 'brow middle point up, px', src: { sec: '2.3', row: '| browInnerUp |' } });
    D({ id: `browInner_${s}`, unit: 'px', op: 'linear', c: 0, terms: { [`AU1_${s}`]: 13, [`AU2_${s}`]: 2, [`AU4_${s}`]: -10 }, formula: 'brow inner point up, px (−11 to +15)', src: { sec: '2.3', row: 'Inner point between' } });
    D({ id: `browLidGap_${s}`, unit: 'px', op: 'linear', c: 23, terms: { [`lidU_${s}`]: 34, [`browMidUp_${s}`]: 1 },
      formula: 'gap = (iris top y 322 + 34·U) − (brow lower edge y 299 − browMidUp) = 23 + 34·U + browMidUp; about 34 px at rest (30–35)', src: { sec: '2.3', row: 'Brow lower edge to upper-lid margin' } });
    D({ id: `cornerOutX_${s}`, unit: 'px', op: 'linear', c: 0,
      terms: { [`AU12_${s}`]: 16, [`AU13_${s}`]: 1, [`AU14_${s}`]: -3, [`AU15_${s}`]: 1, [`AU20_${s}`]: 10, [`AU18_${s}`]: -0.3 * HW[s], [`AU22_${s}`]: -0.2 * HW[s], [`AU24_${s}`]: -1 },
      formula: 'expression part of the corner move, out (head frame px)', src: { sec: '2.9', row: '| Lip corner puller |' } });
    D({ id: `cornerUpX_${s}`, unit: 'px', op: 'linear', c: 0,
      terms: { [`AU12_${s}`]: 14, [`AU13_${s}`]: 5, [`AU14_${s}`]: 1, [`AU15_${s}`]: -6, [`AU20_${s}`]: -1.5 },
      formula: 'expression part of the corner move, up (head frame px)', src: { sec: '2.9', row: '| Lip corner puller |' } });
    D({ id: `cornerVec_${s}`, unit: 'px', op: 'norm', of: [`cornerOutX_${s}`, `cornerUpX_${s}`], formula: 'length of the expression corner vector', src: { sec: '2.17', row: '| Corner expression vector |' } });
  }
  D({ id: 'jawPx', unit: 'px', op: 'linear', c: -3.2, terms: { jawGap: 1.6 }, formula: 'G_px = 1.6·(G − 2 mm rest gap)', src: { sec: '2.10', row: '| jawGap G' } });
  for (const s of SIDES) {
    D({ id: `cornerOut_${s}`, unit: 'px', op: 'linear', c: 0, terms: { [`cornerOutX_${s}`]: 1, jawPx: -0.06 }, formula: 'whole corner move out, with the jaw (−0.06·G_px)', src: { sec: '2.9', row: '| Jaw opening |' } });
    D({ id: `cornerUp_${s}`, unit: 'px', op: 'linear', c: 0, terms: { [`cornerUpX_${s}`]: 1, jawPx: -0.45 }, formula: 'whole corner move up, with the jaw (−0.45·G_px)', src: { sec: '2.9', row: '| Jaw opening |' } });
  }
  D({ id: 'mouthWidth', unit: 'px', op: 'linear', c: 78, terms: { cornerOut_L: 1, cornerOut_R: 1 }, formula: 'rest width 78 px + both corners out', src: { sec: '2.17', row: '| Mouth width |' } });
  D({ id: 'lipGapPx', unit: 'px', op: 'linear', c: 0, terms: { AU25_L: 6.5, AU25_R: 6.5 }, formula: 'lip gap without the jaw = 13 px·mean(AU25)', src: { sec: '2.17', row: '| Lip gap without the jaw |' } });
  D({ id: 'foldY', unit: 'px', op: 'linear', c: 458, terms: { jawPx: 0.95 }, formula: 'labiomental fold y = 458 + 0.95 × lower-lip drop (the lip rides the jaw 1.0×)', src: { sec: '2.12', row: 'The tip never goes below the labiomental fold' } });
  D({ id: 'tongueOutPos', unit: 'mm', op: 'hinge', of: 'tongueOut', at: 0, k: 1, formula: 'max(0, tongueOut)', src: { sec: '2.12', row: '| tongueOut p' } });
  D({ id: 'tongueTipY', unit: 'px', op: 'linear', c: 440, terms: { tongueOutPos: 1.6 }, formula: 'tip y = upper incisor edge y 440 (E) + 1.6·max(0, p): out past the teeth it hangs over the lower lip', src: { sec: '2.12', row: 'The tip never goes below the labiomental fold' } });
  D({ id: 'tongueFoldRoom', unit: 'px', op: 'linear', c: 0, terms: { foldY: 1, tongueTipY: -1 }, formula: 'fold y − tip y (≥ 0)', src: { sec: '2.17', row: '| Tongue tip |' } });
  D({ id: 'vergence', unit: 'deg', op: 'linear', c: 0, terms: { eyeYaw_R: 0.5, eyeYaw_L: -0.5 }, formula: 'per-eye vergence = (yaw_R − yaw_L)/2, + = in', src: { sec: '2.5', row: '| vergence (from yaw L−R)' } });
  D({ id: 'eyePitchApart', unit: 'deg', op: 'linear', c: 0, terms: { eyePitch_L: 1, eyePitch_R: -1 }, formula: 'pitch L − pitch R (the eyes move up and down together)', src: { sec: '2.5', row: '| pitch φ' } });
  for (const s of SIDES) {
    D({ id: `shoulderOut_${s}`, unit: 'deg', op: 'hinge', of: `shoulderRot_${s}`, at: 0, k: 55 / 30, formula: '(55/30)·max(0, outward rotation)', src: { sec: '2.16', row: '| Arm overhead needs outward rotation |' } });
    D({ id: `overheadRoom_${s}`, unit: 'deg', op: 'linear', c: 120, terms: { [`shoulderOut_${s}`]: 1, [`shoulderAbd_${s}`]: -1 },
      formula: '120 + (55/30)·max(0, rot) − abd ≥ 0: past 120° of abduction the arm needs outward rotation, 30° of it for the full 175°', src: { sec: '2.16', row: '| Arm overhead needs outward rotation |' } });
    D({ id: `straightLegRoom_${s}`, unit: 'deg', op: 'linear', c: 90, terms: { [`kneeFlex_${s}`]: 0.5, [`hipFlex_${s}`]: -1 },
      formula: '90 + 0.5·knee − hip flexion ≥ 0: 90° with the knee straight (§12.6), 120° once the knee bends 60°', src: { sec: '2.16', row: '| Straight-leg hip flexion |' } });
  }

  // ---------------------------------------------------------------- constraints (kinds of §3.2; each names the channel that yields)
  const constraints = [];
  const C = (o) => { constraints.push(o); return o; };
  for (const s of SIDES) {
    // AU5 gives way first; droop only when AU5 cannot (a narrowed range). With AU5 at 0 and the lids not crossed this
    // always holds (at least 0.06D of room), so it never needs gaze or blink to give way.
    C({ id: `lidWhite_${s}`, kind: 'nonlinear', of: `lidWhiteShown_${s}`, lo: -0.12, method: 'ordered', yield: [{ ch: `AU5_${s}`, dir: -1 }, { ch: `droop_${s}`, dir: 1 }],
      why: 'never more than 4 px of white showing above the iris, wherever the eye points (closed lids show none)', src: { sec: '2.17', row: '| Lids |', nums: { lo: 0.12 } } });
    // the least change of the four that gives way (squint, cheek, brow push, droop), each only as far as it must: a
    // laughing squint in downgaze keeps most of its squint and the lid settles shut on the lower lid
    C({ id: `lidsCross_${s}`, kind: 'nonlinear', of: `lidOpening_${s}`, lo: 0, method: 'project',
      yield: [{ ch: `AU7_${s}`, dir: -1 }, { ch: `AU6_${s}`, dir: -1 }, { ch: `AU4_${s}`, dir: -1 }, { ch: `droop_${s}`, dir: 1 }],
      why: 'the lids never cross (U ≤ L)', src: { sec: '2.17', row: '| Lids |', nums: {} } });
    C({ id: `lidLowerDrop_${s}`, kind: 'linear', of: `lidL_${s}`, hi: 1.2, method: 'ordered', yield: [{ ch: `AU7_${s}`, dir: 1 }],
      why: 'the lower lid drops at most 0.20D below L0', src: { sec: '2.17', row: '| Lids |', nums: { hi: 0.2 } } });
    C({ id: `browLid_${s}`, kind: 'nonlinear', of: `browLidGap_${s}`, lo: 12, method: 'ordered', yield: [{ ch: `AU5_${s}`, dir: -1 }, { ch: `AU4_${s}`, dir: -1 }],
      why: 'the brow never lands on the lashes (≥ 12 px)', src: { sec: '2.17', row: '| Brow to lid |', nums: { lo: 12 } } });
    C({ id: `browInner_${s}`, kind: 'linear', of: `browInner_${s}`, lo: -11, hi: 15, method: 'project', yield: [{ ch: `AU1_${s}` }, { ch: `AU4_${s}` }],
      why: 'inner brow point between −11 and +15 px', src: { sec: '2.3', row: 'Inner point between', nums: { lo: 11, hi: 15 } } });
    C({ id: `cornerVec_${s}`, kind: 'disc', of: `cornerVec_${s}`, hi: 26, method: 'scale',
      yield: [{ ch: `AU12_${s}` }, { ch: `AU13_${s}` }, { ch: `AU14_${s}` }, { ch: `AU15_${s}` }, { ch: `AU20_${s}` }],
      why: 'corner expression vector ≤ 26 px, scaled down along its own direction (§12.3 plain reading of Fishman: 82% of 20 mm visible)', src: { sec: '12', row: 'corner cap is about 26 px', nums: { hi: 26 } } });
    C({ id: `cornerIris_${s}`, kind: 'linear', of: `cornerOut_${s}`, hi: 28.5, method: 'project', yield: [{ ch: `AU12_${s}` }, { ch: `AU20_${s}` }],
      why: 'the corner stays inside the outer-iris vertical (28.5 px of room from the rest corner, head frame, §12.2)', src: { sec: '2.9', row: 'Rest has 28 px of room', nums: {} } });
  }
  C({ id: 'mouthWidth', kind: 'linear', of: 'mouthWidth', hi: 117, method: 'project', yield: [{ ch: 'AU12_L' }, { ch: 'AU12_R' }, { ch: 'AU20_L' }, { ch: 'AU20_R' }],
    why: 'mouth width ≤ 1.5 × his rest width 78 px = 117 px (§12.3)', src: { sec: '12', row: 'The width cap is 1.5× his rest mouth width', nums: {} } });
  C({ id: 'lipGap', kind: 'linear', of: 'lipGapPx', hi: 13, method: 'project', yield: [{ ch: 'AU25_L' }, { ch: 'AU25_R' }],
    why: 'lip gap without the jaw ≤ 13 px (8 mm)', src: { sec: '2.17', row: '| Lip gap without the jaw |', nums: { hi: 13 } } });
  C({ id: 'tongueFold', kind: 'linear', of: 'tongueFoldRoom', lo: 0, method: 'ordered', yield: [{ ch: 'tongueOut', dir: -1 }],
    why: 'the tongue tip never goes below the labiomental fold', src: { sec: '2.17', row: '| Tongue tip |', nums: {} } });
  C({ id: 'speechJaw', kind: 'linear', of: 'jawGap', hi: 18, method: 'ordered', yield: [{ ch: 'jawGap', dir: -1 }], when: { any: ['SPEECH'], none: ['SHOUT'] },
    why: 'speech jaw ≤ 18 mm unless shouting, laughing or yawning (SHOUT)', src: { sec: '2.17', row: '| Jaw gap |', nums: { hi: 18 } } });
  C({ id: 'vergence', kind: 'linear', of: 'vergence', lo: -1, hi: 26, method: 'project', yield: [{ ch: 'eyeYaw_L' }, { ch: 'eyeYaw_R' }],
    why: 'each eye in by up to 26°, out past parallel by at most 1°', src: { sec: '2.17', row: '| Eye angles |', nums: { lo: 1, hi: 26 } } });
  C({ id: 'eyePitchTogether', kind: 'linear', of: 'eyePitchApart', lo: -1, hi: 1, method: 'project', yield: [{ ch: 'eyePitch_L' }, { ch: 'eyePitch_R' }],
    why: 'the eyes move up and down together, within 1° (E: vertical fusion range)', src: { sec: '2.5', row: '| pitch φ', nums: {} } });
  for (const s of SIDES) {
    C({ id: `overhead_${s}`, kind: 'nonlinear', of: `overheadRoom_${s}`, lo: 0, method: 'ordered', yield: [{ ch: `shoulderAbd_${s}`, dir: -1 }],
      why: 'an arm overhead needs outward rotation, or it stops', src: { sec: '2.16', row: '| Arm overhead needs outward rotation |', nums: {} } });
    C({ id: `straightLeg_${s}`, kind: 'linear', of: `straightLegRoom_${s}`, lo: 0, method: 'ordered', yield: [{ ch: `hipFlex_${s}`, dir: -1 }],
      why: 'straight-leg hip flexion ≤ 90° (§12.6)', src: { sec: '12', row: 'Straight-leg raise: 90°', nums: {} } });
  }
  // asymmetry (§2.18): |L − R| ≤ k·max(L, R) + 0.02, as two half-planes (convex)
  const ASYM = { hard: [0.10, 0.30], no: [0.10, 0.30], au4: [0.40, 0.40] };
  const pairsDone = new Set();
  for (const c of channels) {
    if (!c.pair || !ASYM[c.uni] || c.side !== 'L' || pairsDone.has(c.id)) continue;
    pairsDone.add(c.id);
    const base = c.id.slice(0, -2);
    const [kN, kD] = ASYM[c.uni];
    const variants = c.uni === 'au4' ? [[kN, null]] : [[kN, { none: ['DELIBERATE'] }], [kD, { any: ['DELIBERATE'] }]];
    for (const [k, when] of variants) {
      const tag = when ? (when.any ? 'deliberate' : 'felt') : 'any';
      for (const [a, b] of [['L', 'R'], ['R', 'L']]) {
        const did = `asym_${base}_${tag}_${a}`;
        D({ id: did, unit: 'au', op: 'linear', c: 0, terms: { [`${base}_${a}`]: 1 - k, [`${base}_${b}`]: -1 }, formula: `(1 − ${k})·${a} − ${b}`, src: { sec: '2.18', row: c.uni === 'au4' ? '**AU4:**' : c.uni === 'hard' ? '**Hard** AUs' : '**No** AUs' } });
        const con = { id: did, kind: 'linear', of: did, hi: 0.02, method: 'project', yield: [{ ch: `${base}_L` }, { ch: `${base}_R` }],
          why: `${base} sides at most ${Math.round(k * 100)}% apart${when ? (when.any ? ' (deliberate face)' : ' (not deliberate)') : ''}`,
          src: { sec: '2.18', row: c.uni === 'au4' ? '**AU4:**' : c.uni === 'hard' ? '**Hard** AUs' : '**No** AUs', nums: {} } };
        if (when) con.when = when;
        C(con);
      }
    }
  }

  // ---------------------------------------------------------------- checks (not convex): the skeleton (R2) attaches the functions by id
  const bodyIds = channels.filter((c) => c.unit === 'deg' && !c.id.startsWith('eye') || c.id === 'pelvisShift').map((c) => c.id);
  const armIds = (s) => channels.filter((c) => c.group === `arm${s}` || c.group === `hand${s}`).map((c) => c.id);
  const checks = [
    { id: 'armHip_L', channels: [...armIds('L'), 'pelvisShift', 'pelvisDrop', 'pelvisTurn', 'trunkSide', 'trunkTwist', 'trunkFlex', 'hipAbd_L', 'hipFlex_L'],
      why: 'his left hand, forearm and nails never pass through his hip or thigh in the picture plane (z-order lets a forward or back hand pass)', params: { relaxedAbdDeg: [12, 18] },
      src: { sec: '2.17', row: '**Arms vs hips.**' } },
    { id: 'armHip_R', channels: [...armIds('R'), 'pelvisShift', 'pelvisDrop', 'pelvisTurn', 'trunkSide', 'trunkTwist', 'trunkFlex', 'hipAbd_R', 'hipFlex_R'],
      why: 'his right hand, forearm and nails never pass through his hip or thigh', params: { relaxedAbdDeg: [12, 18] }, src: { sec: '2.17', row: '**Arms vs hips.**' } },
    { id: 'thighs', channels: ['hipAbd_L', 'hipAbd_R', 'hipRot_L', 'hipRot_R', 'hipFlex_L', 'hipFlex_R', 'pelvisShift', 'pelvisDrop'],
      why: 'his thighs touch at rest; adduction past contact needs one thigh in front (z-order)', params: {}, src: { sec: '2.17', row: '**Thighs.**' } },
    { id: 'balance', channels: bodyIds, why: 'centre of mass at least 15 mm inside the base of support (15–20 mm)',
      params: { marginMm: 15, marginPreferMm: 20, bootWidthMm: [100, 110], feetApartMm: 180 }, src: { sec: '2.17', row: '**Body: balance.**' } },
    { id: 'feetPlanted', channels: ['pelvisShift', 'pelvisDrop', 'pelvisTurn', ...SIDES.flatMap((s) => [`hipFlex_${s}`, `hipAbd_${s}`, `hipRot_${s}`, `kneeFlex_${s}`, `anklePlantar_${s}`, `ankleInv_${s}`])],
      why: 'no planted foot moves more than 0.5 px unless a step is running', params: { tolerancePx: 0.5 }, src: { sec: '3.3', row: '**Where the feet are kept.**' } },
  ];

  // ---------------------------------------------------------------- clothes narrow real joints while worn (§2.15)
  const clothes = {
    skinTightJeans: { why: 'skin-tight jeans: hip flexion about 100°, knee bend about 120°', src: { sec: '2.15', row: '**Skin-tight jeans**' },
      ranges: Object.fromEntries(SIDES.flatMap((s) => [[`hipFlex_${s}`, [null, 100]], [`kneeFlex_${s}`, [null, 120]]])) },
    combatBoots: { why: 'combat boots laced to mid-calf: ankle range about 50% of bare; the toe break bends at most about 30°', src: { sec: '2.15', row: '**Combat boots' },
      ranges: Object.fromEntries(SIDES.flatMap((s) => [[`anklePlantar_${s}`, [-10, 25]], [`ankleInv_${s}`, [-7.5, 15]], [`toe_${s}`, [0, 30]]])) },
    baggyJeans: { why: 'baggy canon jeans: no limit', src: { sec: '2.15', row: '**Baggy canon jeans:**' }, ranges: {} },
    bandeau: { why: 'bandeau: no limit', src: { sec: '2.15', row: '**Bandeau:**' }, ranges: {} },
  };

  // ---------------------------------------------------------------- per-level split of the neck and trunk (§2.14 bones, §2.15 rows)
  // §2.15 gives each whole neck and trunk motion as a cap split between two bones (upper/lower neck, lumbar/chest); the
  // two caps add up to the whole cap. The governor limits the whole channel; the skeleton (R2) must give each bone its
  // share by this rule, so each bone stays inside its own cap (lumbar twist ≤ 5°, upper neck chin down ≤ 10° ...).
  // pos = the caps for + values of the channel, neg = for − values (magnitudes), in the order of bones.
  const levels = [
    { channel: 'neckPitch', bones: ['head', 'neckLow'], pos: [10, 50], neg: [15, 60], rule: 'proportional',
      what: '+ chin down: upper 10 / lower 50; − chin up: upper 15 / lower 60',
      src: [R215('chin down (flexion)', { posUpper: 10, posLower: 50 }), R215('Neck + head chin up', { negUpper: 15, negLower: 60 })] },
    { channel: 'neckRoll', bones: ['head', 'neckLow'], pos: [8, 32], neg: [8, 32], rule: 'proportional',
      what: 'tilt each side: upper 8 / lower 32 (the lower-neck share carries the 0.3° turn per degree, §2.16)',
      src: [R215('Neck + head tilt', { upper: 8, lower: 32 })] },
    { channel: 'neckYaw', bones: ['head', 'neckLow'], pos: [40, 35], neg: [40, 35], rule: 'proportional',
      what: 'turn each side: upper 40 / lower 35', src: [R215('Neck + head turn', { upper: 40, lower: 35 })] },
    { channel: 'trunkFlex', bones: ['lumbar', 'chest'], pos: [45, 25], neg: [20, 10], rule: 'proportional',
      what: '+ forward: lumbar 45 / chest 25; − arch back: lumbar 20 / chest 10',
      src: [R215('**Trunk** bend forward', { posLumbar: 45, posChest: 25 }), R215('Trunk arch back', { negLumbar: 20, negChest: 10 })] },
    { channel: 'trunkSide', bones: ['lumbar', 'chest'], pos: [15, 15], neg: [15, 15], rule: 'proportional',
      what: 'side-bend each side: lumbar 15 / chest 15', src: [R215('Trunk side-bend', { lumbar: 15, chest: 15 })] },
    { channel: 'trunkTwist', bones: ['lumbar', 'chest'], pos: [5, 35], neg: [5, 35], rule: 'proportional',
      what: 'twist each side: lumbar 5 / chest 35 (lumbar twist only about 5°)', src: [R215('Trunk twist', { lumbar: 5, chest: 35 })] },
  ];

  // ---------------------------------------------------------------- unit checks (§3.4 A4): face mm × 1.6 and eye values × D against their px
  const units = [
    { what: 'inner brow up', sec: '2.3', row: '| browInnerUp |', mm: 8, px: 13, scale: 'face' },
    { what: 'outer brow up', sec: '2.3', row: '| browOuterUp |', mm: 10, px: 16, scale: 'face' },
    { what: 'brow down', sec: '2.3', row: '| browLower |', mm: 6, px: 10, scale: 'face' },
    { what: 'brow inner ends in', sec: '2.3', row: '| browLower |', mm: 5, px: 8, scale: 'face' },
    { what: 'inner brow limit', sec: '2.3', row: 'Inner point between', mm: 9.4, px: 15, scale: 'face' },
    { what: 'brow to lid', sec: '2.3', row: 'Brow lower edge to upper-lid margin', mm: 7.5, px: 12, scale: 'face' },
    { what: 'cheek up', sec: '2.6', row: '| cheekRaise |', mm: 5, px: 8, scale: 'face' },
    { what: 'dimpler in', sec: '2.6', row: '| dimpler |', mm: 2, px: 3, scale: 'face' },
    { what: 'sharp corner up', sec: '2.6', row: '| sharp corner pull |', mm: 3, px: 5, scale: 'face' },
    { what: 'puff', sec: '2.6', row: '| puff |', mm: 6, px: 10, scale: 'face' },
    { what: 'suck', sec: '2.6', row: '| suck |', mm: 4, px: 6, scale: 'face' },
    { what: 'nostril wings up', sec: '2.7', row: '| noseWrinkle |', mm: 3, px: 5, scale: 'face' },
    { what: 'nose tip up', sec: '2.7', row: '| noseWrinkle |', mm: 1, px: 1.6, scale: 'face' },
    { what: 'upper lip up', sec: '2.8', row: '| upperLipRaise |', mm: 5, px: 8, scale: 'face' },
    { what: 'gum show cap', sec: '2.8', row: '| upperLipRaise |', mm: 2, px: 3, scale: 'face' },
    { what: 'lower lip down', sec: '2.8', row: '| lowerLipDown |', mm: 5, px: 8, scale: 'face' },
    { what: 'chin raise', sec: '2.8', row: '| chinRaise |', mm: 3, px: 5, scale: 'face' },
    { what: 'lips part', sec: '2.8', row: '| lipsPart |', mm: 8, px: 13, scale: 'face' },
    { what: 'corner down', sec: '2.9', row: '| Corner depressor |', mm: 4, px: 6, scale: 'face' },
    { what: 'corner out (stretcher)', sec: '2.9', row: '| Lip stretcher |', mm: 6, px: 10, scale: 'face' },
    { what: 'corner vector cap (§12.3: 82% of 20 mm)', sec: '12', row: 'corner cap is about 26 px', mm: 0.82 * 20, px: 26, scale: 'face' },
    { what: 'jaw gap', sec: '2.10', row: '| jawGap G', mm: 50, px: 80, scale: 'face' },
    { what: 'jaw side', sec: '2.10', row: '| jawSide (AU30)', mm: 10, px: 16, scale: 'face' },
    { what: 'masseter bulge', sec: '2.10', row: '| jawClench (AU31)', mm: 2, px: 3, scale: 'face' },
    { what: 'AU12 corner (70% of 20 mm visible) against |(16, 14)|', sec: '2.9', row: '| Lip corner puller |', mm: 14, px: Math.hypot(16, 14), scale: 'face',
      known: 'the spec’s own AU12 move (16, 14) is 21.3 px against 14 mm × 1.6 = 22.4 px: 1.1 px apart. Kept as written; the canon cut tunes AU12 to land on MB.' },
    { what: 'white above the iris at AU5 E', sec: '2.4', row: '| AU5 upper lid raiser |', D: 0.09, px: 3, scale: 'D' },
    { what: 'white above the iris limit', sec: '2.4', row: 'never more than 4 px of white', D: 0.12, px: 4, scale: 'D' },
    { what: 'lower lid drop limit', sec: '2.4', row: 'the lower lid drops at most about 7 px', D: 0.20, px: 7, scale: 'D' },
    { what: 'AU6 lower lid push', sec: '2.4', row: '| AU6 cheek raiser |', D: 0.26, px: 9, scale: 'D' },
    { what: 'eye opening at neutral', sec: '2.4', row: '| Opening at neutral |', D: 0.68, px: 23, scale: 'D' },
    { what: 'AU5 E is about 1 eye-mm', sec: '2.4', row: '| AU5 upper lid raiser |', eyeMm: 1, px: 3, scale: 'eyeMm' },
    { what: 'AU6 lower lid about 3 mm', sec: '2.4', row: '| AU6 cheek raiser |', eyeMm: 3, px: 9, scale: 'eyeMm' },
    { what: 'eye out 45° from the art', sec: '2.5', row: '| Out (abduction) 45°', fromDeg: -5.2, toDeg: 45, px: 27.9, scale: 'eyeDeg' },
    { what: 'eye in 45° from the art', sec: '2.5', row: '| In (adduction) 45°', fromDeg: 5.2, toDeg: 45, px: 21.6, scale: 'eyeDeg', note: 'in-turn: 35·(sin 45 − sin 5.2)' },
    { what: 'eye up 28°', sec: '2.5', row: '| Up 28°', fromDeg: 0, toDeg: 28, px: 16.4, scale: 'eyeDeg' },
    { what: 'eye down 47°', sec: '2.5', row: '| Down 47°', fromDeg: 0, toDeg: 47, px: 25.6, scale: 'eyeDeg' },
  ];

  const meta = {
    what: 'Taylor’s limits: every channel’s human range, comfort, speed caps, couplings the governor checks, and combined limits. Machine copy of ARTICULATION_SPEC §2 with §12 on top.',
    version: 1,
    made: '2026-12-10',
    build: { age: 22, hypermobile: false, note: 'slim, flexible man of 22: young-adult (20–30) values where sources split; not hypermobile until the owner says otherwise (§12.6)' },
    dominantHand: null,
    dominantHandNote: 'unset by default: both hands equal (§12.10). Limits are the same for both sides whatever is set; handedness is a habit (how often), never a range.',
    capabilityVsHabit: 'Capability is this table and never shrinks. Habit sets only likelihood, intensity, speed and masking; it never edits this file (§5.5).',
    forwardOnly: 'An aging amount (group aging; AGING_SPEC §6.1) is a row marked forwardOnly, with vDown 0 and vUp > 0. limits.js refuses every decrease of it (gate, projection, speed step, reset) and logs it as "forward only"; its Comfort is its whole range and it has no active or drawing cap. A row with vDown 0 that is not marked forwardOnly is refused at load. The aging rows themselves come later as an AG2 request (§12.13). Aging is a body change, not a habit (§12.14).',
    signs: {
      sides: 'L = his left (image right), R = his right (image left)',
      eyeYaw: '+ = toward his left', eyePitch: '+ = up', neckPitch: '+ = chin down', neckRoll: '+ = toward his left shoulder', neckYaw: '+ = turned to his left',
      shoulderRot: '+ = outward', forearmSup: '+ = palm up, − = palm down', wristFlex: '+ = toward the palm', wristDev: '+ = little-finger side',
      hipRot: '+ = outward', anklePlantar: '+ = pointing', ankleInv: '+ = sole in', toe: '+ = up', pelvisShift: '+ = toward his left foot (mm)',
    },
    scales: { facePxPerMm: 1.6, bodyPxPerMm: 1.5, irisD: 34, eyePxPerEyeMm: 34 / 11.7, eyeRadiusPx: 35, rightEyeFore: 0.85 },
    faceFrame: 'corner, iris and lid limits are measured in the head frame, after the head’s roll and turn (§12.2)',
    fishman: {
      checked: '2026-12-10, by web search (search summaries only; the journal page and two catalogue pages could not be opened from this session)',
      paper: 'Fishman, Kiss, Zuker, Fialkov & Whyne (2022), “Measuring 3D facial displacement of increasing smile expressions”, J. Plast. Reconstr. Aesthet. Surg. (doi 10.1016/j.bjps.2022.08.024, per the search summary); 100 subjects from the Binghamton BU-3DFE database, neutral and four smile levels, rigid registration, displacement vectors as distance, azimuth and elevation',
      found: 'commissure 9.2, 11.4, 13.5, 16.0 mm over levels 1–4; azimuth about 44 ± 21°, elevation about 37 ± 15° across levels; cheek azimuth outward 1–13°, elevation upward 51–59° “from the face”',
      axisDefinitions: 'not found: no search result states the reference axes or planes of azimuth and elevation; the Methods section was not reachable',
      used: 'the plain reading (§12.3): elevation above the horizontal plane, azimuth in that plane measured from straight ahead. Visible share in front view = sqrt((cos 37·sin 44)² + sin² 37) = 0.819, about 82%. Corner cap = 0.82 × 20 mm × 1.6 px/mm = 26.2 px, taken as 26 px. Width cap = 1.5 × 78 = 117 px. Whichever is tighter binds.',
      visibleShare: Math.sqrt((Math.cos((37 * Math.PI) / 180) * Math.sin((44 * Math.PI) / 180)) ** 2 + Math.sin((37 * Math.PI) / 180) ** 2),
    },
    drawingLimits: [
      { what: 'head turn ±25°', channel: 'neckYaw', why: 'front art only; three-quarter face rigs come after the front cut (§12.1)' },
      { what: 'head pitch ±20°', channel: 'neckPitch', why: 'front art only (§12.1)' },
      { what: 'dozing on his feet stands in for sleep', channel: null, why: 'temporary drawing limit until seated and lying views are painted (§12.8)' },
    ],
    artPicks: {
      note: 'P_art depends on the owner’s eye and mouth pick (§2.2, §9.1); these channel values sit on top of each record’s art value',
      E1: {}, E2: { droop_L: 0.15, droop_R: 0.15 },
      MA: { AU15_R: 0.25, note: 'plus a fixed resting offset of the right corner (−0.3 out, −5.7 up px): face shape, not a channel' },
      MB: { AU12_L: 0.45, AU14_L: 0.5 },
    },
    fixed: ['iris size is never scaled (§2.5, ANATOMY §1.6)', 'pupils are round only: never slit, never dots (§2.5)'],
    softEnd: { lastFraction: 0.15, where: 'body joints', note: 'the soft end-feel (§2.15 step 2) is shaped by the motion curves (R2), not by the governor; see notes/R0.md' },
    flags: { EFFORT: 1, DELIBERATE: 2, SPEECH: 4, SHOUT: 8, PASSIVE: 16 },
    flagNotes: {
      EFFORT: 'may pass Comfort (deliberate faces and poses, felt strength ≥ 0.6, reflexes, stretches, reaches, laughs, yawns, crying)',
      DELIBERATE: 'Hard and No AUs may be up to 30% apart instead of 10% (§2.18; §3.3)',
      SPEECH: 'the jaw is speaking: ≤ 18 mm unless SHOUT', SHOUT: 'shouting, laughing or yawning: the speech jaw cap is off',
      PASSIVE: 'an outside force moves the joint: the hard limit (hip flexion 130°) instead of the active cap (120°)',
    },
    levelRule: 'proportional: each bone takes the whole channel × (its cap ÷ the sum of the two caps) on that side. The two caps add up to the whole cap, so each bone reaches its own cap exactly when the whole channel reaches its cap and never passes it, and both reach their soft end (the last 15%) together. A "yes" nod that is mostly the upper neck (ANATOMY §4.1) would need another rule; the spec gives none, so this is the plain reading (E) and a lead decision if R2 wants more. limits.js levelAngles() is the one place the split is computed.',
    eps: 1e-9,
    epsNote: 'rounding allowance on a limit that held at the last frame; it never accumulates',
  };

  // R0b adds to this table and never renames, removes or changes what R0 wrote (tools/rig2/make_limits_r0b.mjs)
  return addR0b({ meta, channels, derived, constraints, checks, levels, clothes, units });
}

export function limitsText() { return JSON.stringify(buildLimits(), null, 1) + '\n'; }

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const out = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../js/rig2/limits.json');
  writeFileSync(out, limitsText());
  console.log('wrote', out);
}
