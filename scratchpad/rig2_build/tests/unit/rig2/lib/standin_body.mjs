// A stand-in body for the governor's check hooks (R0 tests only). The real collision, balance and feet functions
// belong to the skeleton (R2); these are small planar models with his proportions, so the tests can prove that the
// governor never lets a check fail, whatever the targets. Millimetres, x toward his left, y up, the shoulder line at 0.

const RAD = Math.PI / 180;
export const GEOM = {
  shoulderHalf: 172, upperArm: 225, forearm: 260, hand: 115, trunk: 550, // shoulders about 345 mm apart; hand with nails
  hipCentreDrop: 80, hipAx: 240, hipAy: 260, // hips and thighs about 480 mm across at the widest
  hipJointHalf: 120, legLen: 850, bootHalf: 52, marginMm: 15, footTolMm: 0.5 / 1.5,
};

export function standinChecks(g) {
  const I = (id) => g.index(id);
  const ix = {
    s: I('pelvisShift'), ts: I('trunkSide'),
    L: { abd: I('shoulderAbd_L'), flex: I('shoulderFlex_L'), elb: I('elbowFlex_L'), hip: I('hipAbd_L'), hipFlex: I('hipFlex_L') },
    R: { abd: I('shoulderAbd_R'), flex: I('shoulderFlex_R'), elb: I('elbowFlex_R'), hip: I('hipAbd_R'), hipFlex: I('hipFlex_R') },
  };
  const G = GEOM;
  const pelvis = (V) => [V[ix.s], -G.trunk];
  const shoulderCentre = (V) => { const [px, py] = pelvis(V), t = V[ix.ts] * RAD; return [px + G.trunk * Math.sin(t), py + G.trunk * Math.cos(t)]; };
  const footX = (V, side) => side === 'L'
    ? V[ix.s] + G.hipJointHalf + G.legLen * Math.sin(V[ix.L.hip] * RAD)
    : V[ix.s] - G.hipJointHalf - G.legLen * Math.sin(V[ix.R.hip] * RAD);
  // arm points in the picture plane, or null when the arm is well forward or back (z-order lets the hand pass)
  const pts = new Float64Array(10);
  const armPoints = (V, side) => {
    const k = ix[side], sd = side === 'L' ? 1 : -1;
    const flex = V[k.flex];
    if (flex > 30 || flex < -20) return null;
    const [cx, cy] = shoulderCentre(V), t = V[ix.ts] * RAD;
    const sx = cx + sd * G.shoulderHalf * Math.cos(t), sy = cy - sd * G.shoulderHalf * Math.sin(t);
    const a = V[k.abd] * RAD, b = (V[k.abd] - 0.5 * V[k.elb]) * RAD;
    const ex = sx + G.upperArm * sd * Math.sin(a), ey = sy - G.upperArm * Math.cos(a);
    const dx = sd * Math.sin(b), dy = -Math.cos(b);
    const marks = [0, 0.5, 1, 1 + (0.5 * G.hand) / G.forearm, 1 + G.hand / G.forearm];
    for (let q = 0; q < 5; q++) { pts[2 * q] = ex + marks[q] * G.forearm * dx; pts[2 * q + 1] = ey + marks[q] * G.forearm * dy; }
    return pts;
  };
  const armHip = (side) => (V) => {
    const p = armPoints(V, side);
    if (!p) return 100;
    const cx = V[ix.s], cy = -G.trunk - G.hipCentreDrop;
    let m = Infinity;
    for (let q = 0; q < 5; q++) {
      const u = (p[2 * q] - cx) / G.hipAx, v = (p[2 * q + 1] - cy) / G.hipAy;
      m = Math.min(m, (Math.sqrt(u * u + v * v) - 1) * G.hipAx);
    }
    return m;
  };
  const balance = (V) => {
    const [px, py] = pelvis(V), t = V[ix.ts] * RAD;
    let mx = 0.543 * (px + 300 * Math.sin(t)), mass = 0.543;
    for (const side of ['L', 'R']) {
      const p = armPoints(V, side);
      const [cx] = shoulderCentre(V);
      mx += 0.05 * (p ? p[0] : cx + (side === 'L' ? 1 : -1) * G.shoulderHalf); mass += 0.05;
      const hipX = px + (side === 'L' ? 1 : -1) * G.hipJointHalf;
      mx += 0.1785 * 0.5 * (hipX + footX(V, side)); mass += 0.1785;
    }
    const com = mx / mass, fl = footX(V, 'L'), fr = footX(V, 'R');
    return Math.min(com - (fr - G.bootHalf), fl + G.bootHalf - com) - G.marginMm;
  };
  const feetPlanted = (V) => G.footTolMm - Math.max(Math.abs(footX(V, 'L') - G.hipJointHalf), Math.abs(footX(V, 'R') + G.hipJointHalf));
  const thighs = (V) => (Math.abs(V[ix.L.hipFlex] - V[ix.R.hipFlex]) >= 10 ? 100 : V[ix.L.hip] + V[ix.R.hip] + 6);
  return { armHip_L: armHip('L'), armHip_R: armHip('R'), balance, feetPlanted, thighs };
}

// hip abduction that keeps both feet planted for a pelvis shift (the leg solver's job in R2)
export function plantedHips(shift) {
  const a = Math.asin(Math.max(-1, Math.min(1, shift / GEOM.legLen))) / RAD;
  return { hipAbd_L: -a, hipAbd_R: a };
}

export function attachStandins(g) {
  const fns = standinChecks(g);
  for (const [id, fn] of Object.entries(fns)) g.attachCheck(id, fn);
  return fns;
}
