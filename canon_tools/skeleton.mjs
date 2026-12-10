// skeleton.mjs: the 53 body bones of ARTICULATION_SPEC §2.14 (same list as skeleton.py).
// _R = his right (image left in the front view), _L = his left (image right).
const TRUNK = [['pelvis', null], ['lumbar', 'pelvis'], ['chest', 'lumbar'], ['neckLow', 'chest'], ['head', 'neckLow']];
const ARM = [['clav', 'chest'], ['upperArm', 'clav'], ['forearm', 'upperArm'], ['hand', 'forearm'], ['palmArch', 'hand']];
for (const [f, root] of [['index', 'hand'], ['middle', 'hand'], ['ring', 'palmArch'], ['little', 'palmArch'], ['thumb', 'hand']]) {
  ARM.push([f + '1', root], [f + '2', f + '1'], [f + '3', f + '2']);
}
const LEG = [['thigh', 'pelvis'], ['shin', 'thigh'], ['foot', 'shin'], ['toes', 'foot']];
const SIDED = new Set([...ARM, ...LEG].map(([n]) => n));
const side = (n, s) => (n !== null && SIDED.has(n) ? n + '_' + s : n);

export function bodyBones() {
  const out = TRUNK.map((x) => x.slice());
  for (const s of ['R', 'L']) {
    for (const [n, p] of ARM) out.push([side(n, s), side(p, s)]);
    for (const [n, p] of LEG) out.push([side(n, s), side(p, s)]);
  }
  return out;
}
export const BODY = Object.fromEntries(bodyBones());
export const BREATH = ['breathBelly', 'breathRibs', 'breathChest', 'breathClav'];
if (Object.keys(BODY).length !== 53) throw new Error('skeleton: ' + Object.keys(BODY).length + ' body bones, not 53');
