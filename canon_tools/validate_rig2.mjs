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
import { check as formulaCheck, channels as formulaChannels } from './formula.mjs';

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
    if (n !== 1) out.push(['E_SHAPE', path, `matches ${n} of the allowed forms, not 1`]);
    return;
  }
  if (has(s, 'const') && !jeq(x, s.const)) { out.push(['E_SHAPE', path, 'must be ' + JSON.stringify(s.const)]); return; }
  if (has(s, 'enum') && !s.enum.some((e) => jeq(x, e))) { out.push(['E_SHAPE', path, 'must be one of ' + JSON.stringify(s.enum)]); return; }
  if (has(s, 'type')) {
    const ts = Array.isArray(s.type) ? s.type : [s.type];
    if (!ts.some((t) => isType(x, t))) { out.push(['E_SHAPE', path, 'must be ' + ts.join('/')]); return; }
  }
  const jt = jtype(x);
  if (jt === 'number') {
    if (has(s, 'minimum') && x < s.minimum) out.push(['E_SHAPE', path, 'below ' + s.minimum]);
    if (has(s, 'maximum') && x > s.maximum) out.push(['E_SHAPE', path, 'above ' + s.maximum]);
    if (has(s, 'exclusiveMinimum') && x <= s.exclusiveMinimum) out.push(['E_SHAPE', path, 'must be above ' + s.exclusiveMinimum]);
  } else if (jt === 'string') {
    if (has(s, 'pattern') && !new RegExp(s.pattern, 'u').test(x)) out.push(['E_SHAPE', path, 'does not match ' + s.pattern]);
  } else if (jt === 'array') {
    if (has(s, 'minItems') && x.length < s.minItems) out.push(['E_SHAPE', path, `fewer than ${s.minItems} items`]);
    if (has(s, 'maxItems') && x.length > s.maxItems) out.push(['E_SHAPE', path, `more than ${s.maxItems} items`]);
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

export function rules(rig, limits = null) {
  const out = [];
  const E = (code, path, msg) => out.push([code, path, msg]);
  const [knownCh, levelBones] = limitNames(limits);
  const channelOk = (name, path, code) => {
    if (!CHANNEL_RE.test(name)) E(code, path, 'bad channel name');
    else if (knownCh !== null && !knownCh.has(name)) E('E_CHANNEL', path, 'not a channel of limits.json: ' + name);
  };
  const bones = rig.bones, pages = rig.pages, pieces = rig.pieces;
  const garments = rig.garments || [], variants = rig.variants || [], maps = rig.maps || [];
  const views = rig.views, bases = rig.bases || {}, psize = rig.pageSize;

  const index = (coll, name) => {
    const m = new Map();
    coll.forEach((it, i) => {
      if (m.has(it.id)) E('E_DUP_ID', `${name}[${i}].id`, 'repeats ' + it.id);
      else m.set(it.id, it);
    });
    return m;
  };
  const B = index(bones, 'bones'), P = index(pages, 'pages'), G = index(garments, 'garments');
  const PC = index(pieces, 'pieces'), V = index(variants, 'variants');
  index(maps, 'maps');
  const parents = new Map(), kinds = new Map();
  for (const b of bones) { if (!parents.has(b.id)) { parents.set(b.id, b.parent); kinds.set(b.id, b.kind); } }
  // Python's dict keeps the last duplicate; match it
  for (const b of bones) { parents.set(b.id, b.parent); kinds.set(b.id, b.kind); }

  // skeleton
  const bodyHave = new Set(bones.filter((b) => b.kind === 'body').map((b) => b.id));
  for (const name of Object.keys(BODY)) if (!bodyHave.has(name)) E('E_SKELETON', 'bones', `body bone ${name} missing`);
  if (levelBones !== null) for (const name of levelBones) if (!has(BODY, name)) E('E_SKELETON', 'bones', `limits.json levels name ${name}, not a spec bone`);
  bones.forEach((b, i) => {
    if (b.kind === 'body') {
      if (!has(BODY, b.id)) E('E_SKELETON', `bones[${i}]`, `${b.id} is not one of the 53 body bones`);
      else if (b.parent !== BODY[b.id]) E('E_SKELETON', `bones[${i}].parent`, `${b.id} must hang from ${BODY[b.id]}`);
      return;
    }
    const par = b.parent;
    if (par === null) { E('E_BONE_PARENT', `bones[${i}].parent`, 'only pelvis is a root'); return; }
    if (!B.has(par)) { E('E_BONE_PARENT', `bones[${i}].parent`, 'unknown parent ' + par); return; }
    const seen = new Set([b.id]);
    let cur = par, ok = false;
    while (cur !== null && B.has(cur)) {
      if (kinds.get(cur) === 'body') { ok = true; break; }
      if (seen.has(cur)) break;
      seen.add(cur);
      cur = parents.get(cur);
    }
    if (!ok && (cur === null || seen.has(cur))) E('E_BONE_PARENT', `bones[${i}].parent`, 'chain does not reach a body bone');
  });

  // views
  for (const vn of sortedKeys(views)) {
    if (!has(bases, views[vn].base)) E('E_VIEW', `views.${vn}.base`, 'unknown base ' + views[vn].base);
    for (const ch of sortedKeys(views[vn].pArt || {})) channelOk(ch, `views.${vn}.pArt`, 'E_VIEW');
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
  pages.forEach((pg, i) => {
    const ld = pg.load;
    if (jtype(ld) === 'object' && has(ld, 'worn') && G.has(ld.worn) && !G.get(ld.worn).pages.includes(pg.id)) E('E_PAGE_LOAD', `pages[${i}].load`, `garment ${ld.worn} does not list this page`);
  });

  // pieces
  const zmap = new Map();
  const zkey = (v, z) => JSON.stringify([v, z]);
  const byPage = new Map();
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
        for (let k = 0; k < tri.length; k += 3) {
          const a = tri[k], b = tri[k + 1], c = tri[k + 2];
          const cr = (v[2 * b] - v[2 * a]) * (v[2 * c + 1] - v[2 * a + 1]) - (v[2 * c] - v[2 * a]) * (v[2 * b + 1] - v[2 * a + 1]);
          if (!(cr > 1e-9)) { E('E_MESH', pp + '.mesh.tri', `triangle ${k / 3} has zero area or the wrong winding`); break; }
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
  });

  // z switches
  pieces.forEach((p, i) => {
    (p.zSwitch || []).forEach((sw, k) => {
      const sp = `pieces[${i}].zSwitch[${k}]`;
      channelOk(sw.channel, sp + '.channel', 'E_Z_SWITCH');
      if (sw.z === p.z || zmap.has(zkey(p.view, sw.z))) E('E_Z_SWITCH', sp, `switch z ${sw.z} is a base z`);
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

  // variants, maps
  variants.forEach((vr, i) => {
    channelOk(vr.channel, `variants[${i}].channel`, 'E_VARIANT');
    if (Array.isArray(vr.at) && !(vr.at[0] < vr.at[1])) E('E_VARIANT', `variants[${i}].at`, 'band needs lo < hi');
    for (const key of ['pieces', 'replaces']) for (const pid of vr[key] || []) if (!PC.has(pid)) E('E_VARIANT', `variants[${i}].${key}`, 'unknown piece ' + pid);
  });
  maps.forEach((mp, i) => {
    if (!PC.has(mp.piece)) E('E_MAP', `maps[${i}].piece`, 'unknown piece');
    const err = formulaCheck(mp.drive);
    if (err) E('E_FORMULA', `maps[${i}].drive`, err);
    for (const ch of formulaChannels(mp.drive)) channelOk(ch, `maps[${i}].drive`, 'E_FORMULA');
  });
  const face = has(rig, 'face') ? rig.face : null;
  if (face !== null && has(face, 'depthMap') && !PC.has(face.depthMap)) E('E_MAP', 'face.depthMap', 'unknown piece');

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
export async function decodePng(buf) {
  const zlib = await import('node:zlib');
  const sig = [137, 80, 78, 71, 13, 10, 26, 10];
  for (let i = 0; i < 8; i++) if (buf[i] !== sig[i]) throw new Error('not a PNG');
  let pos = 8, w = 0, h = 0, depth = 0, ctype = 0, interlace = 0;
  const idat = [];
  while (pos < buf.length) {
    const len = buf.readUInt32BE(pos);
    const type = buf.toString('latin1', pos + 4, pos + 8);
    const data = buf.subarray(pos + 8, pos + 8 + len);
    if (type === 'IHDR') { w = data.readUInt32BE(0); h = data.readUInt32BE(4); depth = data[8]; ctype = data[9]; interlace = data[12]; }
    else if (type === 'IDAT') idat.push(data);
    else if (type === 'IEND') break;
    pos += 12 + len;
  }
  if (depth !== 8 || ctype !== 6 || interlace !== 0) return { w, h, rgba: null };
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const bpp = 4, stride = w * bpp;
  const out = Buffer.alloc(h * stride);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)];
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
  const t = Buffer.alloc(tile * tile * 4);
  for (let ty = 0; ty < h; ty += tile) {
    for (let tx = 0; tx < w; tx += tile) {
      const tw = Math.min(tile, w - tx), th = Math.min(tile, h - ty);
      const sub = Buffer.alloc(tw * th * 4);
      let any = false;
      for (let y = 0; y < th; y++) {
        const s = ((ty + y) * w + tx) * 4;
        rgba.copy(sub, y * tw * 4, s, s + tw * 4);
      }
      for (let k = 0; k < sub.length; k++) if (sub[k]) { any = true; break; }
      out.push(any ? createHash('md5').update(sub).digest('hex') : null);
    }
  }
  void t;
  return out;
}

export async function files(rig, root) {
  const fs = await import('node:fs');
  const path = await import('node:path');
  const { createHash } = await import('node:crypto');
  const md5 = (b) => createHash('md5').update(b).digest('hex');
  const out = [];
  const E = (code, p, msg) => out.push([code, p, msg]);
  const dec = new Map();
  for (let i = 0; i < rig.pages.length; i++) {
    const pg = rig.pages[i];
    const fp = path.join(root, pg.file);
    if (!fs.existsSync(fp)) { E('E_FILE', `pages[${i}].file`, 'missing'); continue; }
    const raw = fs.readFileSync(fp);
    if (md5(raw) !== pg.md5) E('E_FILE', `pages[${i}].md5`, 'file md5 differs');
    const im = await decodePng(raw);
    if (!im.rgba || im.w !== rig.pageSize || im.h !== rig.pageSize) { E('E_FILE', `pages[${i}].file`, `not a ${rig.pageSize}^2 RGBA PNG`); continue; }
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
    const W = rig.pageSize;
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
    const cands = [li >= 0 ? args[li + 1] : null, process.env.RIG2_LIMITS || null,
      path.join(here, '..', 'app', 'js', 'rig2', 'limits.json'), path.join(here, '..', '_work', 'canon', 'rig2_core', 'js', 'rig2', 'limits.json')];
    limPath = li >= 0 ? args[li + 1] : cands.slice(1).find((p) => p && fs.existsSync(p)) || null;
  }
  const limits = limPath ? JSON.parse(fs.readFileSync(limPath, 'utf8')) : null;
  const root = args.includes('--no-files') ? null : fi >= 0 ? args[fi + 1] : path.dirname(path.resolve(rigPath));
  const rig = JSON.parse(fs.readFileSync(rigPath, 'utf8'));
  const schema = JSON.parse(fs.readFileSync(path.join(here, 'rig2.schema.json'), 'utf8'));
  const f = await validateWithFiles(rig, schema, root, limits);
  console.log(JSON.stringify({ ok: !f.length, findings: f }));
  return f.length ? 1 : 0;
}

if (typeof process !== 'undefined' && process.argv[1] && import.meta.url === (await import('node:url')).pathToFileURL(process.argv[1]).href) {
  process.exitCode = await main(process.argv);
}
