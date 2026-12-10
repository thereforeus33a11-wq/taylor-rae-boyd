// validate_rig2.mjs: the same checks as validate_rig2.py, with the same codes and paths (SCHEMA.md §3).
//
// In the app:   import { validate } from './validate_rig2.mjs'; validate(rig, schema, limits)  -> [{code, path, msg}]
//               (limits = R0's parsed limits.json: channel names must be its channels or derived; null = form only)
//               (structure and cross-references; page md5s are checked by the loader as today)
// From Node:    node validate_rig2.mjs RIG2.json [--files DIR | --no-files]
//               [--limits LIMITS.json | --no-limits]  (default: $RIG2_LIMITS, ../app/js/rig2/limits.json,
//               ../_work/canon/rig2_core/js/rig2/limits.json, the first that exists)
//               prints {ok, findings}; exit 1 on any finding. File checks need node:zlib and node:crypto.
import { BODY } from './skeleton.mjs';
import { check as formulaCheck, channels as formulaChannels, RESERVED } from './formula.mjs';

const GUTTER = 2;
const OVERLAP_MIN_PX = 6;
const WSUM_TOL = 1e-3;
const EDGE_TOL = 0.5;
const CHANNEL_RE = /^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$/;
const FINAL_FACE_KEYS = ['landmarks', 'lidSplines', 'lipColumns', 'tmj', 'depthMap', 'labiomentalFold', 'outerIrisVerticals', 'eyes'];

// ------------------------------------------------------------------------------------------- structure (schema)
function jtype(x) {
  if (x === null) return 'null';
  if (typeof x === 'boolean') return 'boolean';
  if (typeof x === 'number') return 'number';
  if (typeof x === 'string') return 'string';
  if (Array.isArray(x)) return 'array';
  if (typeof x === 'object') return 'object';
  return 'unknown';
}
function isType(x, t) {
  const jt = jtype(x);
  if (t === 'integer') return jt === 'number' && Number.isInteger(x);
  return jt === t;
}
function jeq(a, b) {
  const ta = jtype(a), tb = jtype(b);
  if (ta !== tb) return false;
  if (ta === 'array') return a.length === b.length && a.every((x, i) => jeq(x, b[i]));
  if (ta === 'object') {
    const ka = Object.keys(a), kb = Object.keys(b);
    return ka.length === kb.length && ka.every((k) => k in b && jeq(a[k], b[k]));
  }
  return a === b;
}
const has = (o, k) => o !== null && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k);
const join = (path, key) => (typeof key === 'number' ? `${path}[${key}]` : path ? `${path}.${key}` : key);
const sortedKeys = (o) => Object.keys(o).sort(cmp);
function cmp(a, b) { return a < b ? -1 : a > b ? 1 : 0; }
function resolve(root, ref) {
  let node = root;
  for (const part of ref.replace(/^[#/]+/, '').split('/')) node = node[part];
  return node;
}

export function schemaCheck(x, s, path, root, out) {
  if (has(s, '$ref')) { schemaCheck(x, resolve(root, s.$ref), path, root, out); return; }
  if (has(s, 'oneOf')) {
    let n = 0;
    for (const sub of s.oneOf) { const e = []; schemaCheck(x, sub, path, root, e); if (!e.length) n++; }
    if (n !== 1) out.push(['E_SHAPE', path, has(s, 'x-message') ? s['x-message'] : `matches ${n} of the allowed forms, not 1`]);
    return;
  }
  if (has(s, 'const') && !jeq(x, s.const)) { out.push(['E_SHAPE', path, 'must be ' + JSON.stringify(s.const)]); return; }
  if (has(s, 'enum') && !s.enum.some((e) => jeq(x, e))) { out.push(['E_SHAPE', path, 'must be one of ' + JSON.stringify(s.enum)]); return; }
  if (has(s, 'type')) {
    const ts = Array.isArray(s.type) ? s.type : [s.type];
    if (!ts.some((t) => isType(x, t))) { out.push(['E_SHAPE', path, 'must be ' + ts.join('/')]); return; }
  }
  const jt = jtype(x);
  if (jt === 'number' && !Number.isFinite(x)) { out.push(['E_SHAPE', path, 'not a finite number']); return; }
  if (jt === 'number') {
    if (has(s, 'minimum') && x < s.minimum) out.push(['E_SHAPE', path, 'below ' + s.minimum]);
    if (has(s, 'maximum') && x > s.maximum) out.push(['E_SHAPE', path, 'above ' + s.maximum]);
    if (has(s, 'exclusiveMinimum') && x <= s.exclusiveMinimum) out.push(['E_SHAPE', path, 'must be above ' + s.exclusiveMinimum]);
  } else if (jt === 'string') {
    if (has(s, 'pattern') && !new RegExp(s.pattern, 'u').test(x)) out.push(['E_SHAPE', path, 'does not match ' + s.pattern]);
  } else if (jt === 'array') {
    if (has(s, 'minItems') && x.length < s.minItems) out.push(['E_SHAPE', path, `fewer than ${s.minItems} items`]);
    if (has(s, 'maxItems') && x.length > s.maxItems) { out.push(['E_SHAPE', path, `more than ${s.maxItems} items`]); return; }
    if (has(s, 'items')) x.forEach((v, i) => schemaCheck(v, s.items, join(path, i), root, out));
  } else if (jt === 'object') {
    for (const k of s.required || []) if (!has(x, k)) out.push(['E_SHAPE', join(path, k), 'missing']);
    const props = s.properties || {};
    if (has(s, 'minProperties') && Object.keys(x).length < s.minProperties) out.push(['E_SHAPE', path, `fewer than ${s.minProperties} keys`]);
    for (const k of sortedKeys(x)) {
      const v = x[k];
      if (has(s, 'propertyNames')) schemaCheck(k, s.propertyNames, join(path, k), root, out);
      if (has(props, k)) schemaCheck(v, props[k], join(path, k), root, out);
      else if (s.additionalProperties === false) out.push(['E_SHAPE', join(path, k), 'unknown key']);
      else if (s.additionalProperties && typeof s.additionalProperties === 'object') schemaCheck(v, s.additionalProperties, join(path, k), root, out);
    }
  }
}

// ------------------------------------------------------------------------------------------- rules
const rectIn = (r, w, h) => r[0] + r[2] <= w && r[1] + r[3] <= h && r[2] > 0 && r[3] > 0;
const grownHit = (a, b, g) => !(a[0] + a[2] + g <= b[0] - g || b[0] + b[2] + g <= a[0] - g ||
  a[1] + a[3] + g <= b[1] - g || b[1] + b[3] + g <= a[1] - g);
const adjacent = (a, b, parents) => parents.get(a) === b || parents.get(b) === a;

export function limitNames(limits) {
  if (!limits) return [null, null];
  const ch = new Set([...(limits.channels || []).map((c) => c.id), ...(limits.derived || []).map((d) => d.id)]);
  const lb = [...new Set((limits.levels || []).flatMap((lv) => lv.bones || []))].sort(cmp);
  return [ch, lb];
}
const loadWorn = (ld) => (jtype(ld) === 'object' && has(ld, 'worn') ? ld.worn : null);
const loadView = (ld) => (jtype(ld) === 'object' && has(ld, 'view') ? ld.view : 'front');

// the face-block point list a spline name binds to (lidUpper_R -> lidSplines.R.upper, lipUpperOuter ->
// lipColumns.upperOuter), or null
export function splinePoints(face, name) {
  if (face === null || face === undefined) return null;
  const m = /^lid(Upper|Lower)_([LR])$/.exec(name);
  if (m) {
    const ls = has(face, 'lidSplines') ? face.lidSplines : {};
    const eye = has(ls, m[2]) ? ls[m[2]] : undefined;
    const key = m[1].toLowerCase();
    const pts = jtype(eye) === 'object' && has(eye, key) ? eye[key] : undefined;
    return Array.isArray(pts) && pts.length ? pts : null;
  }
  if (name.startsWith('lip') && name.length > 3) {
    const key = name[3].toLowerCase() + name.slice(4);
    const lc = has(face, 'lipColumns') ? face.lipColumns : {};
    const pts = has(lc, key) ? lc[key] : undefined;
    return Array.isArray(pts) && pts.length ? pts : null;
  }
  return null;
}

function cycles(graph) {
  const out = new Set();
  for (const start of graph.keys()) {
    const stack = [...graph.get(start)];
    const seen = new Set();
    while (stack.length) {
      const cur = stack.pop();
      if (cur === start) { out.add(start); break; }
      if (seen.has(cur) || !graph.has(cur)) continue;
      seen.add(cur);
      stack.push(...graph.get(cur));
    }
  }
  return out;
}

export function rules(rig, limits = null) {
  const out = [];
  const E = (code, path, msg) => out.push([code, path, msg]);
  const bones = rig.bones, pages = rig.pages, pieces = rig.pieces;
  const garments = rig.garments || [], variants = rig.variants || [], maps = rig.maps || [], vsw = rig.viewSwitches || [];
  const views = rig.views, bases = rig.bases || {}, psize = rig.pageSize;
  const face = has(rig, 'face') ? rig.face : null;
  const allIds = new Map();

  const index = (coll, name) => {
    const m = new Map();
    coll.forEach((it, i) => {
      if (allIds.has(it.id)) E('E_DUP_ID', `${name}[${i}].id`, `repeats ${it.id} (${allIds.get(it.id)})`);
      else allIds.set(it.id, name);
      if (!m.has(it.id)) m.set(it.id, it);
    });
    return m;
  };
  const B = index(bones, 'bones'), P = index(pages, 'pages'), G = index(garments, 'garments');
  const PC = index(pieces, 'pieces'), V = index(variants, 'variants');
  index(maps, 'maps');
  index(vsw, 'viewSwitches');
  const [knownCh, levelBones] = limitNames(limits);
  const channelOk = (name, path, code) => {
    if (!CHANNEL_RE.test(name) || RESERVED.has(name)) E(code, path, 'bad channel name');
    else if (knownCh !== null && !knownCh.has(name)) E('E_CHANNEL', path, 'not a channel of limits.json: ' + name);
  };
  const exprOk = (s, path, condition = false) => {
    const err = formulaCheck(s);
    if (err) E('E_FORMULA', path, err);
    else if (condition && !formulaChannels(s).length) E('E_FORMULA', path, 'needs a channel (a constant condition never changes)');
    for (const ch of formulaChannels(s)) channelOk(ch, path, 'E_FORMULA');
  };
  const parents = new Map(), kinds = new Map();
  for (const b of bones) { parents.set(b.id, b.parent); kinds.set(b.id, b.kind); }

  // skeleton
  const bodyHave = new Set(bones.filter((b) => b.kind === 'body').map((b) => b.id));
  for (const name of Object.keys(BODY)) if (!bodyHave.has(name)) E('E_SKELETON', 'bones', `body bone ${name} missing`);
  if (levelBones !== null) for (const name of levelBones) if (!has(BODY, name)) E('E_SKELETON', 'bones', `limits.json levels name ${name}, not a spec bone`);
  const front = has(views, 'front') ? views.front : null;
  bones.forEach((b, i) => {
    const bp = `bones[${i}]`;
    if (front !== null) {
      const [W, H] = front.frame, [x, y] = b.pivot;
      if (!(-W <= x && x <= 2 * W && -H <= y && y <= 2 * H)) E('E_PIVOT', bp + '.pivot', 'more than a frame outside the front frame');
    }
    for (const vn of sortedKeys(b.pivots || {})) {
      if (!has(views, vn)) { E('E_VIEW', `${bp}.pivots.${vn}`, 'unknown view'); continue; }
      const [W, H] = views[vn].frame, [x, y] = b.pivots[vn];
      if (!(-W <= x && x <= 2 * W && -H <= y && y <= 2 * H)) E('E_PIVOT', `${bp}.pivots.${vn}`, `more than a frame outside the ${vn} frame`);
    }
    for (const key of ['drive', 'axis', 'scale']) if (has(b, key) && b.kind !== 'deformer') E('E_DEFORMER', `${bp}.${key}`, `only deformer bones have ${key}`);
    if (b.kind === 'deformer') {
      if (has(b, 'drive')) exprOk(b.drive, bp + '.drive');
      if (has(b, 'axis') && b.axis[0] === 0 && b.axis[1] === 0) E('E_DEFORMER', bp + '.axis', 'zero axis');
    }
    if (b.kind === 'body') {
      if (!has(BODY, b.id)) E('E_SKELETON', bp, `${b.id} is not one of the 53 body bones`);
      else if (b.parent !== BODY[b.id]) E('E_SKELETON', bp + '.parent', `${b.id} must hang from ${BODY[b.id]}`);
      return;
    }
    const par = b.parent;
    if (par === null) { E('E_BONE_PARENT', bp + '.parent', 'only pelvis is a root'); return; }
    if (!B.has(par)) { E('E_BONE_PARENT', bp + '.parent', 'unknown parent ' + par); return; }
    const seen = new Set([b.id]);
    let cur = par, ok = false;
    while (cur !== null && B.has(cur)) {
      if (kinds.get(cur) === 'body') { ok = true; break; }
      if (seen.has(cur)) break;
      seen.add(cur);
      cur = parents.get(cur);
    }
    if (!ok && (cur === null || seen.has(cur))) E('E_BONE_PARENT', bp + '.parent', 'chain does not reach a body bone');
  });

  // views
  const usedViews = new Set(pieces.map((p) => p.view));
  for (const vn of sortedKeys(views)) {
    if (!has(bases, views[vn].base)) E('E_VIEW', `views.${vn}.base`, 'unknown base ' + views[vn].base);
    for (const ch of sortedKeys(views[vn].pArt || {})) channelOk(ch, `views.${vn}.pArt`, 'E_VIEW');
    if (!usedViews.has(vn)) E('E_VIEW', `views.${vn}`, 'no piece is drawn in this view');
  }

  // pages
  let facePages = 0;
  pages.forEach((pg, i) => {
    if (has(pg, 'view') && !has(views, pg.view)) E('E_VIEW', `pages[${i}].view`, 'unknown view');
    if (has(pg, 'garment') && !G.has(pg.garment)) E('E_GARMENT', `pages[${i}].garment`, 'unknown garment');
    const ld = pg.load;
    const ldObj = jtype(ld) === 'object';
    if (pg.kind === 'outfit') {
      if (!(loadWorn(ld) !== null && loadWorn(ld) === pg.garment)) E('E_PAGE_LOAD', `pages[${i}].load`, 'an outfit page loads only while its garment is worn');
    } else if (ldObj && has(ld, 'worn')) E('E_PAGE_LOAD', `pages[${i}].load`, 'only outfit pages load by garment');
    if (has(pg, 'view') && pg.view !== loadView(ld)) E('E_PAGE_LOAD', `pages[${i}].load`, `the page is for view ${pg.view} but loads for ${loadView(ld)}`);
    if (ldObj && has(ld, 'view') && !has(views, ld.view)) E('E_VIEW', `pages[${i}].load`, 'unknown view');
    if (pg.kind === 'face') { facePages++; if (facePages > 1) E('E_FACE_PAGE', `pages[${i}]`, 'the face has one page'); }
  });

  // garments
  garments.forEach((g, i) => {
    for (const pid of g.pages) {
      if (!P.has(pid)) E('E_PAGE_REF', `garments[${i}].pages`, 'unknown page ' + pid);
      else if (loadWorn(P.get(pid).load) !== g.id) E('E_PAGE_LOAD', `garments[${i}].pages`, `page ${pid} is not loaded by this garment`);
    }
    for (const key of ['offNeeds', 'wornWith']) for (const gid of g[key] || []) if (!G.has(gid)) E('E_GARMENT', `garments[${i}].${key}`, 'unknown garment ' + gid);
  });
  for (const key of ['offNeeds', 'wornWith']) {
    const graph = new Map();
    for (const g of garments) {
      if (!graph.has(g.id)) graph.set(g.id, []);
      graph.get(g.id).push(...(g[key] || []).filter((x) => G.has(x)));
    }
    const cyc = cycles(graph);
    garments.forEach((g, i) => { if (cyc.has(g.id) && G.get(g.id) === g) E('E_GARMENT', `garments[${i}].${key}`, `${g.id} is in a ${key} cycle`); });
  }
  pages.forEach((pg, i) => {
    const ld = pg.load;
    if (jtype(ld) === 'object' && has(ld, 'worn') && G.has(ld.worn) && !G.get(ld.worn).pages.includes(pg.id)) E('E_PAGE_LOAD', `pages[${i}].load`, `garment ${ld.worn} does not list this page`);
  });

  // face stencils
  if (face !== null) {
    const st = face.stencils || {};
    for (const sn of sortedKeys(st)) for (const part of ['upper', 'lower']) {
      if (splinePoints(face, st[sn][part]) === null) E('E_FACE', `face.stencils.${sn}.${part}`, 'no face spline ' + st[sn][part]);
    }
    if (has(face, 'depthMap') && !PC.has(face.depthMap)) E('E_MAP', 'face.depthMap', 'unknown piece');
  }

  // pieces
  const zmap = new Map();
  const zkey = (v, z) => JSON.stringify([v, z]);
  const byPage = new Map();
  const links = []; // valid pin and rides links: [piece index, kind, target id]
  pieces.forEach((p, i) => {
    const pp = `pieces[${i}]`;
    const vw = has(views, p.view) ? views[p.view] : null;
    if (vw === null) E('E_VIEW', pp + '.view', 'unknown view');
    else {
      const k = zkey(p.view, p.z);
      if (zmap.has(k)) E('E_Z_DUP', pp + '.z', `z ${p.z} already used by ${zmap.get(k)}`);
      else zmap.set(k, p.id);
    }
    if (!B.has(p.bone)) E('E_BONE_REF', pp + '.bone', 'unknown bone');
    const r = p.rect, fr = p.frameRect, ts = p.texScale;
    const pg = P.get(p.page);
    if (pg === undefined) E('E_PAGE_REF', pp + '.page', 'unknown page');
    else {
      if (!rectIn(r, psize, psize)) E('E_RECT', pp + '.rect', 'leaves the page');
      if (!byPage.has(p.page)) byPage.set(p.page, []);
      byPage.get(p.page).push(i);
      if (p.kind === 'outfit') {
        if (!(has(p, 'garment') && p.garment !== null && loadWorn(pg.load) === p.garment)) E('E_PAGE_LOAD', pp + '.page', 'an outfit piece goes on a page loaded by its garment');
      } else if (pg.kind === 'outfit') E('E_PAGE_LOAD', pp + '.page', 'only outfit pieces go on outfit pages');
      if (loadView(pg.load) !== p.view) E('E_PAGE_LOAD', pp + '.page', `the piece is in view ${p.view}, its page loads for ${loadView(pg.load)}`);
      if ((ts === 2) !== (pg.kind === 'face')) E('E_FACE_PAGE', pp + '.page', 'texScale 2 pieces and only they go on the face page');
    }
    if (vw !== null && !rectIn(fr, vw.frame[0], vw.frame[1])) E('E_RECT', pp + '.frameRect', 'leaves the view frame');
    if (r[2] !== fr[2] * ts || r[3] !== fr[3] * ts) E('E_RECT', pp + '.rect', 'size is not frameRect size x texScale');
    if (p.kind === 'outfit') {
      const g = has(p, 'garment') ? G.get(p.garment) : undefined;
      if (g === undefined) E('E_GARMENT', pp + '.garment', 'an outfit piece needs a known garment');
      else if (has(p, 'state') && !(g.states || []).includes(p.state)) E('E_GARMENT', pp + '.state', 'the garment has no state ' + p.state);
    } else if (has(p, 'garment')) E('E_GARMENT', pp + '.garment', 'only outfit pieces have a garment');
    if (['hidden', 'map', 'variant'].includes(p.kind) && p.restVisible !== false) E('E_HIDDEN', pp + '.restVisible', `${p.kind} pieces are transparent at rest`);
    if (has(p, 'variant') && !V.has(p.variant)) E('E_VARIANT', pp + '.variant', 'unknown variant');
    // mesh
    const m = p.mesh, v = m.v, uv = m.uv, tri = m.tri;
    const nv = Math.floor(v.length / 2);
    const meshOk = v.length % 2 === 0 && uv.length === v.length;
    if (!meshOk) E('E_MESH', pp + '.mesh', 'v and uv must be pairs of the same count');
    else {
      if (tri.length % 3) E('E_MESH', pp + '.mesh.tri', 'not a multiple of 3');
      else if (tri.some((t) => t >= nv)) E('E_MESH', pp + '.mesh.tri', 'index out of range');
      else {
        const seenT = new Set();
        for (let k = 0; k < tri.length; k += 3) {
          const a = tri[k], b = tri[k + 1], c = tri[k + 2];
          const cr = (v[2 * b] - v[2 * a]) * (v[2 * c + 1] - v[2 * a + 1]) - (v[2 * c] - v[2 * a]) * (v[2 * b + 1] - v[2 * a + 1]);
          if (!(cr > 1e-9)) { E('E_MESH', pp + '.mesh.tri', `triangle ${k / 3} has zero area or the wrong winding`); break; }
          const key = [a, b, c].sort((x, y) => x - y).join(',');
          if (seenT.has(key)) { E('E_MESH', pp + '.mesh.tri', `triangle ${k / 3} repeats`); break; }
          seenT.add(key);
        }
      }
      if ((m.type === 'strip' || m.type === 'lattice') && !(has(m, 'cols') && has(m, 'rows') && m.cols * m.rows === nv)) E('E_MESH', pp + '.mesh', `${m.type} needs cols x rows = vertex count`);
      for (let k = 0; k < nv; k++) {
        const x = v[2 * k], y = v[2 * k + 1];
        if (x < fr[0] - EDGE_TOL || x > fr[0] + fr[2] + EDGE_TOL || y < fr[1] - EDGE_TOL || y > fr[1] + fr[3] + EDGE_TOL) { E('E_MESH', pp + '.mesh.v', `vertex ${k} outside frameRect`); break; }
      }
      for (let k = 0; k < nv; k++) {
        const x = uv[2 * k], y = uv[2 * k + 1];
        if (x < r[0] - EDGE_TOL || x > r[0] + r[2] + EDGE_TOL || y < r[1] - EDGE_TOL || y > r[1] + r[3] + EDGE_TOL) { E('E_UV', pp + '.mesh.uv', `uv ${k} outside rect`); break; }
      }
    }
    // skin
    const sk = p.skin;
    for (const bn of sk.bones) if (!B.has(bn)) E('E_BONE_REF', pp + '.skin.bones', 'unknown bone ' + bn);
    if (!sk.bones.includes(p.bone)) E('E_SKIN', pp + '.skin.bones', "the piece's own bone is not in skin.bones");
    if (meshOk) {
      const j = sk.j, w = sk.w, nb = sk.bones.length;
      if (j.length !== 2 * nv || w.length !== 2 * nv) E('E_SKIN', pp + '.skin', 'j and w need 2 entries per vertex');
      else {
        let bad = null, jointBad = null;
        for (let k = 0; k < nv; k++) {
          const j0 = j[2 * k], j1 = j[2 * k + 1], w0 = w[2 * k], w1 = w[2 * k + 1];
          if (j0 < 0 || j0 >= nb || j1 < -1 || j1 >= nb) bad = `vertex ${k}: bone index out of range`;
          else if (j1 === -1 && w1 !== 0) bad = `vertex ${k}: weight on an unused slot`;
          else if (Math.abs(w0 + w1 - 1) > WSUM_TOL) bad = `vertex ${k}: weights sum to ${w0 + w1}`;
          else if (j1 >= 0 && w1 > 0 && jointBad === null) {
            const a = sk.bones[j0], b = sk.bones[j1];
            if (!adjacent(a, b, parents)) jointBad = `vertex ${k}: ${a} and ${b} are not parent and child`;
          }
          if (bad) break;
        }
        if (bad) E('E_SKIN', pp + '.skin', bad);
        if (jointBad) E('E_SKIN_JOINT', pp + '.skin.j', jointBad);
      }
    }
    // overlaps
    (p.overlaps || []).forEach((ov, k) => {
      if (!B.has(ov.joint)) E('E_BONE_REF', `${pp}.overlaps[${k}].joint`, 'unknown bone');
      const mn = has(ov, 'minPx') ? ov.minPx : OVERLAP_MIN_PX;
      if (ov.pastPx < mn) E('E_OVERLAP', `${pp}.overlaps[${k}]`, `painted ${ov.pastPx} px past the joint, needs ${mn}`);
    });
    // base
    const bs = has(bases, p.base.name) ? bases[p.base.name] : undefined;
    if (bs === undefined) E('E_BASE', pp + '.base', 'unknown base ' + p.base.name);
    else if (bs.md5 !== p.base.md5) E('E_BASE_STALE', pp + '.base', 'cut from an older ' + p.base.name);
    // R5 fields
    if (has(p, 'clip')) {
      if (face === null || !has(face.stencils || {}, p.clip.stencil)) E('E_FACE', pp + '.clip', 'no face stencil ' + p.clip.stencil);
    }
    if (has(p, 'spline')) {
      if (splinePoints(face, p.spline) === null) E('E_FACE', pp + '.spline', 'no face spline ' + p.spline);
      else if (m.type !== 'strip') E('E_FACE', pp + '.spline', 'a spline-bound piece needs a strip mesh');
    }
    if (has(p, 'pin')) {
      const pn = p.pin;
      const tgt = PC.get(pn.piece);
      if (has(pn, 'vertex') === has(pn, 'u')) E('E_PIN', pp + '.pin', 'a pin has a vertex or a u, not both or neither');
      else if (tgt === undefined || pn.piece === p.id) E('E_PIN', pp + '.pin', 'pinned to an unknown piece or to itself');
      else if (has(pn, 'vertex') && pn.vertex >= Math.floor(tgt.mesh.v.length / 2)) E('E_PIN', pp + '.pin', `vertex ${pn.vertex} is not in ${pn.piece}`);
      else if (has(pn, 'u') && tgt.mesh.type !== 'strip') E('E_PIN', pp + '.pin', 'u pins need a strip piece');
      else links.push([i, 'pin', pn.piece]);
    }
    if (has(p, 'rides')) {
      const tgt = PC.get(p.rides);
      if (p.rides === p.id) E('E_MAP', pp + '.rides', 'a piece cannot ride itself');
      else if (p.kind !== 'map') E('E_MAP', pp + '.rides', 'only map pieces ride a lattice');
      else if (tgt === undefined || tgt.mesh.type !== 'lattice') E('E_MAP', pp + '.rides', `${p.rides} is not a lattice piece`);
      else links.push([i, 'rides', p.rides]);
    }
  });

  // cycles through pin and rides links together: each piece on one is reported at the link it starts
  const adj = new Map();
  for (const [i, , tgt] of links) {
    const me = pieces[i].id;
    if (!adj.has(me)) adj.set(me, []);
    adj.get(me).push(tgt);
  }
  for (const [i, kind, tgt] of links) {
    const me = pieces[i].id;
    const stack = [tgt], seen = new Set();
    let found = false;
    while (stack.length) {
      const cur = stack.pop();
      if (cur === me) { found = true; break; }
      if (seen.has(cur)) continue;
      seen.add(cur);
      stack.push(...(adj.get(cur) || []));
    }
    if (found) {
      if (kind === 'pin') E('E_PIN', `pieces[${i}].pin`, 'pin/rides cycle back to ' + me);
      else E('E_MAP', `pieces[${i}].rides`, 'pin/rides cycle back to ' + me);
    }
  }

  // z switches
  const zsw = new Map();
  pieces.forEach((p, i) => {
    (p.zSwitch || []).forEach((sw, k) => {
      const sp = `pieces[${i}].zSwitch[${k}]`;
      const hv = ['channel', 'at', 'hysteresis'].map((x) => has(sw, x));
      if (!(has(sw, 'when') || hv.every(Boolean))) E('E_Z_SWITCH', sp, 'needs when, or channel, at and hysteresis');
      else if (hv.some(Boolean) && !hv.every(Boolean)) E('E_Z_SWITCH', sp, 'channel, at and hysteresis go together');
      if (has(sw, 'channel')) channelOk(sw.channel, sp + '.channel', 'E_Z_SWITCH');
      if (has(sw, 'when')) exprOk(sw.when, sp + '.when', true);
      if (sw.z === p.z || zmap.has(zkey(p.view, sw.z))) E('E_Z_SWITCH', sp, `switch z ${sw.z} is a base z`);
      const zk = zkey(p.view, sw.z);
      if (zsw.has(zk) && zsw.get(zk) !== i) E('E_Z_SWITCH', sp, `switch z ${sw.z} is also ${pieces[zsw.get(zk)].id}'s switch z`);
      else if (!zsw.has(zk)) zsw.set(zk, i);
    });
  });

  // rect overlaps per page
  for (const pid of [...byPage.keys()].sort(cmp)) {
    const idx = byPage.get(pid);
    for (let a = 0; a < idx.length; a++) {
      for (let b = a + 1; b < idx.length; b++) {
        const pa = pieces[idx[a]], pb = pieces[idx[b]];
        if (jeq(pa.rect, pb.rect) && pa.md5 === pb.md5) continue;
        if (grownHit(pa.rect, pb.rect, GUTTER)) E('E_RECT_OVERLAP', `pieces[${idx[b]}].rect`, `too close to ${pa.id} on ${pid}`);
      }
    }
  }

  // variants, maps, view switches
  variants.forEach((vr, i) => {
    channelOk(vr.channel, `variants[${i}].channel`, 'E_VARIANT');
    if (Array.isArray(vr.at) && !(vr.at[0] < vr.at[1])) E('E_VARIANT', `variants[${i}].at`, 'band needs lo < hi');
    for (const key of ['pieces', 'replaces']) for (const pid of vr[key] || []) if (!PC.has(pid)) E('E_VARIANT', `variants[${i}].${key}`, 'unknown piece ' + pid);
    const own = new Set(vr.pieces);
    if ((vr.replaces || []).some((x) => own.has(x))) E('E_VARIANT', `variants[${i}].replaces`, 'a variant replaces one of its own pieces');
  });
  maps.forEach((mp, i) => {
    if (!PC.has(mp.piece)) E('E_MAP', `maps[${i}].piece`, 'unknown piece');
    else if (PC.get(mp.piece).kind !== 'map') E('E_MAP', `maps[${i}].piece`, `${mp.piece} is not a map piece`);
    exprOk(mp.drive, `maps[${i}].drive`);
  });
  vsw.forEach((sw, i) => {
    const sp = `viewSwitches[${i}]`;
    const src = has(sw, 'from') ? sw.from : 'front';
    if (!has(views, sw.view)) E('E_VIEW', sp + '.view', 'unknown view');
    if (!has(views, src)) E('E_VIEW', sp + '.from', 'unknown view');
    if (sw.view === src) E('E_VIEW', sp + '.view', 'switches to its own view');
    channelOk(sw.channel, sp + '.channel', 'E_VIEW');
    if (has(sw, 'when')) exprOk(sw.when, sp + '.when', true);
  });

  // final stage
  if (rig.stage === 'final') {
    if (face === null) E('E_FINAL', 'face', 'the face block is required');
    else {
      for (const k of FINAL_FACE_KEYS) if (!has(face, k)) E('E_FINAL', 'face.' + k, 'required in a final rig');
      if (has(face, 'eyes')) for (const s of ['R', 'L']) if (!has(face.eyes, s)) E('E_FINAL', 'face.eyes', `eye ${s} missing`);
    }
    for (const vn of sortedKeys(views)) {
      const pa = views[vn].pArt;
      if (!pa || !Object.keys(pa).length) E('E_FINAL', `views.${vn}.pArt`, 'required in a final rig');
    }
    bones.forEach((b, i) => { if (b.kind === 'body' && !Object.keys(b.rest).length) E('E_FINAL', `bones[${i}].rest`, 'rest angles required in a final rig'); });
  }
  return out;
}

// ------------------------------------------------------------------------------------------- files (Node only)
const PNG_SIG = [137, 80, 78, 71, 13, 10, 26, 10];

// [w, h, depth, colour type, interlace] from a PNG's IHDR, or null if buf is not a PNG
export function pngHeader(buf) {
  if (buf.length < 33) return null;
  for (let i = 0; i < 8; i++) if (buf[i] !== PNG_SIG[i]) return null;
  if (buf.toString('latin1', 12, 16) !== 'IHDR') return null;
  return [buf.readUInt32BE(16), buf.readUInt32BE(20), buf[24], buf[25], buf[28]];
}

// decode an 8-bit RGBA non-interlaced PNG (the header is checked first by the caller); throws on anything broken
export async function decodePng(buf) {
  const zlib = await import('node:zlib');
  const hd = pngHeader(buf);
  if (!hd || hd[2] !== 8 || hd[3] !== 6 || hd[4] !== 0) throw new Error('not an 8-bit RGBA non-interlaced PNG');
  const [w, h] = hd;
  let pos = 8;
  const idat = [];
  let ended = false;
  while (pos + 12 <= buf.length) {
    const len = buf.readUInt32BE(pos);
    if (pos + 12 + len > buf.length) throw new Error('truncated chunk');
    const type = buf.toString('latin1', pos + 4, pos + 8);
    const data = buf.subarray(pos + 8, pos + 8 + len);
    if (typeof zlib.crc32 === 'function' && (zlib.crc32(buf.subarray(pos + 4, pos + 8 + len)) >>> 0) !== buf.readUInt32BE(pos + 8 + len)) throw new Error('bad CRC in ' + type);
    if (type === 'IDAT') idat.push(data);
    else if (type === 'IEND') { ended = true; break; }
    pos += 12 + len;
  }
  if (!ended || !idat.length) throw new Error('no image data');
  const bpp = 4, stride = w * bpp;
  const raw = zlib.inflateSync(Buffer.concat(idat));
  if (raw.length < h * (stride + 1)) throw new Error('short image data');
  const out = Buffer.alloc(h * stride);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)];
    if (f > 4) throw new Error('bad filter');
    const src = y * (stride + 1) + 1, dst = y * stride, prev = dst - stride;
    for (let x = 0; x < stride; x++) {
      const rx = raw[src + x];
      const a = x >= bpp ? out[dst + x - bpp] : 0;
      const b = y > 0 ? out[prev + x] : 0;
      const c = x >= bpp && y > 0 ? out[prev + x - bpp] : 0;
      let v;
      if (f === 0) v = rx;
      else if (f === 1) v = rx + a;
      else if (f === 2) v = rx + b;
      else if (f === 3) v = rx + ((a + b) >> 1);
      else {
        const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
        v = rx + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c);
      }
      out[dst + x] = v & 255;
    }
  }
  return { w, h, rgba: out };
}

export async function tileMd5s(rgba, w, h, tile = 32) {
  const { createHash } = await import('node:crypto');
  const out = [];
  for (let ty = 0; ty < h; ty += tile) {
    for (let tx = 0; tx < w; tx += tile) {
      const tw = Math.min(tile, w - tx), th = Math.min(tile, h - ty);
      const sub = Buffer.alloc(tw * th * 4);
      for (let y = 0; y < th; y++) {
        const s = ((ty + y) * w + tx) * 4;
        rgba.copy(sub, y * tw * 4, s, s + tw * 4);
      }
      let any = false;
      for (let k = 0; k < sub.length; k++) if (sub[k]) { any = true; break; }
      out.push(any ? createHash('md5').update(sub).digest('hex') : null);
    }
  }
  return out;
}

export async function files(rig, root) {
  const fs = await import('node:fs');
  const path = await import('node:path');
  const { createHash } = await import('node:crypto');
  const md5 = (b) => createHash('md5').update(b).digest('hex');
  const out = [];
  const E = (code, p, msg) => out.push([code, p, msg]);
  const realRoot = fs.realpathSync(root);
  const inside = (p) => {
    let rp;
    try { rp = fs.realpathSync(p); } catch { return false; }
    return rp === realRoot || rp.startsWith(realRoot + path.sep);
  };
  const lexists = (p) => { try { fs.lstatSync(p); return true; } catch { return false; } };
  const size = rig.pageSize;
  const bases = rig.bases || {};
  for (const name of sortedKeys(bases)) {
    const fp = path.join(root, bases[name].file);
    if (lexists(fp) && !inside(fp)) E('E_FILE', `bases.${name}.file`, 'outside the rig folder');
  }
  const dec = new Map();
  for (let i = 0; i < rig.pages.length; i++) {
    const pg = rig.pages[i];
    const fp = path.join(root, pg.file);
    const fpath = `pages[${i}].file`;
    if (!fs.existsSync(fp)) { E('E_FILE', fpath, 'missing'); continue; }
    if (!inside(fp)) { E('E_FILE', fpath, 'outside the rig folder'); continue; }
    const raw = fs.readFileSync(fp);
    if (md5(raw) !== pg.md5) E('E_FILE', `pages[${i}].md5`, 'file md5 differs');
    const hd = pngHeader(raw);
    if (hd === null) { E('E_FILE', fpath, 'not a PNG'); continue; }
    if (!(hd[0] === size && hd[1] === size && hd[2] === 8 && hd[3] === 6 && hd[4] === 0)) { E('E_FILE', fpath, `not a ${size}^2 8-bit RGBA non-interlaced PNG`); continue; }
    let im;
    try { im = await decodePng(raw); } catch { E('E_FILE', fpath, 'not a PNG'); continue; }
    dec.set(pg.id, im.rgba);
    if (has(pg, 'rgbaMd5') && md5(im.rgba) !== pg.rgbaMd5) E('E_FILE', `pages[${i}].rgbaMd5`, 'decoded bytes differ');
    const got = await tileMd5s(im.rgba, im.w, im.h, rig.tile);
    let nbad = 0;
    for (let k = 0; k < Math.min(got.length, pg.tiles.md5.length); k++) if (got[k] !== pg.tiles.md5[k]) nbad++;
    if (nbad) E('E_TILE', `pages[${i}].tiles`, `${nbad} tiles differ`);
  }
  rig.pieces.forEach((p, i) => {
    const a = dec.get(p.page);
    if (!a) return;
    const [x, y, w, h] = p.rect;
    const W = size;
    const sub = Buffer.alloc(w * h * 4);
    for (let r = 0; r < h; r++) a.copy(sub, r * w * 4, ((y + r) * W + x) * 4, ((y + r) * W + x + w) * 4);
    if (md5(sub) !== p.md5) E('E_PIECE_MD5', `pieces[${i}].md5`, 'rect bytes differ');
  });
  return out;
}

const finish = (out) => out
  .sort((a, b) => cmp(a[1], b[1]) || cmp(a[0], b[0]) || cmp(a[2], b[2]))
  .map(([code, path, msg]) => ({ code, path, msg }));

// Structure and cross-references only (synchronous; what the app runs at load).
export function validate(rig, schema, limits = null) {
  const out = [];
  schemaCheck(rig, schema, '', schema, out);
  return finish(out.length ? out : rules(rig, limits));
}

// Plus the page files under root (Node).
export async function validateWithFiles(rig, schema, root, limits = null) {
  const out = [];
  schemaCheck(rig, schema, '', schema, out);
  if (out.length) return finish(out);
  return finish([...rules(rig, limits), ...(root !== null ? await files(rig, root) : [])]);
}

// Read a rig2.json text strictly: anything JSON.parse refuses (NaN, Infinity, ...) is one E_SHAPE at ''.
export function parseRig(text) {
  try { return { rig: JSON.parse(text), findings: null }; } catch (e) {
    return { rig: null, findings: [{ code: 'E_SHAPE', path: '', msg: 'not JSON (' + String(e.message).slice(0, 80) + ')' }] };
  }
}

export async function validatePath(p, schema, root, limits = null) {
  const fs = await import('node:fs');
  let text;
  try { text = new TextDecoder('utf-8', { fatal: true }).decode(fs.readFileSync(p)); } catch (e) {
    return [{ code: 'E_SHAPE', path: '', msg: 'not JSON (' + String(e.message).slice(0, 80) + ')' }];
  }
  const { rig, findings } = parseRig(text);
  if (findings) return findings;
  return validateWithFiles(rig, schema, root, limits);
}

async function main(argv) {
  const fs = await import('node:fs');
  const path = await import('node:path');
  const url = await import('node:url');
  const here = path.dirname(url.fileURLToPath(import.meta.url));
  const args = argv.slice(2);
  const rigPath = args.find((a, k) => !a.startsWith('--') && args[k - 1] !== '--files' && args[k - 1] !== '--limits');
  const fi = args.indexOf('--files');
  const li = args.indexOf('--limits');
  let limPath = null;
  if (!args.includes('--no-limits')) {
    if (li >= 0) limPath = args[li + 1];
    else {
      const cands = [process.env.RIG2_LIMITS || null, path.join(here, '..', 'app', 'js', 'rig2', 'limits.json'),
        path.join(here, '..', '_work', 'canon', 'rig2_core', 'js', 'rig2', 'limits.json')];
      limPath = cands.find((p) => p && fs.existsSync(p)) || null;
    }
  }
  const limits = limPath ? JSON.parse(fs.readFileSync(limPath, 'utf8')) : null;
  const root = args.includes('--no-files') ? null : fi >= 0 ? args[fi + 1] : path.dirname(path.resolve(rigPath));
  const schema = JSON.parse(fs.readFileSync(path.join(here, 'rig2.schema.json'), 'utf8'));
  const f = await validatePath(rigPath, schema, root, limits);
  console.log(JSON.stringify({ ok: !f.length, findings: f }));
  return f.length ? 1 : 0;
}

if (typeof process !== 'undefined' && process.argv[1] && import.meta.url === (await import('node:url')).pathToFileURL(process.argv[1]).href) {
  process.exitCode = await main(process.argv);
}
