#!/usr/bin/env python3
"""validate_rig2.py: check a rig2.json against rig2.schema.json and the rules of SCHEMA.md §3.

validate_rig2.mjs applies the same checks with the same codes and paths (tests/test_parity.py runs both on the
same files and compares).

    python3 validate_rig2.py RIG2.json [--files DIR]      (DIR holds the page PNGs; default: the json's folder)
    python3 validate_rig2.py RIG2.json --no-files         (structure and cross-references only)
    --limits LIMITS.json   R0's limits table: every channel a rig names must be one of its channels or derived
                           quantities, and its level bones must be body bones. Default: the first that exists of
                           $RIG2_LIMITS, ../app/js/rig2/limits.json, ../_work/canon/rig2_core/js/rig2/limits.json.
                           --no-limits checks channel names for form only.

Prints one JSON object {ok, findings:[{code, path, msg}]}; exit 1 when there is any finding."""
import hashlib
import json
import os
import re
import sys

import skeleton
import formula

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, 'rig2.schema.json')
GUTTER = 2
OVERLAP_MIN_PX = 6
WSUM_TOL = 1e-3
EDGE_TOL = 0.5
CHANNEL_RE = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$')
LIMITS_CANDIDATES = [os.path.join(HERE, '..', 'app', 'js', 'rig2', 'limits.json'),
                     os.path.join(HERE, '..', '_work', 'canon', 'rig2_core', 'js', 'rig2', 'limits.json')]
FINAL_FACE_KEYS = ['landmarks', 'lidSplines', 'lipColumns', 'tmj', 'depthMap', 'labiomentalFold', 'outerIrisVerticals', 'eyes']


# ------------------------------------------------------------------------------------------- structure (schema)
def _jtype(x):
    if x is None:
        return 'null'
    if isinstance(x, bool):
        return 'boolean'
    if isinstance(x, (int, float)):
        return 'number'
    if isinstance(x, str):
        return 'string'
    if isinstance(x, list):
        return 'array'
    if isinstance(x, dict):
        return 'object'
    return 'unknown'


def _is_type(x, t):
    jt = _jtype(x)
    if t == 'integer':
        return jt == 'number' and (isinstance(x, int) or float(x).is_integer())
    return jt == t


def _jeq(a, b):
    ta, tb = _jtype(a), _jtype(b)
    if ta != tb:
        return False
    if ta == 'array':
        return len(a) == len(b) and all(_jeq(x, y) for x, y in zip(a, b))
    if ta == 'object':
        return set(a) == set(b) and all(_jeq(a[k], b[k]) for k in a)
    return a == b


def _join(path, key):
    if isinstance(key, int):
        return '%s[%d]' % (path, key)
    return key if not path else path + '.' + key


def _resolve(root, ref):
    node = root
    for part in ref.lstrip('#/').split('/'):
        node = node[part]
    return node


def schema_check(x, s, path, root, out):
    if '$ref' in s:
        schema_check(x, _resolve(root, s['$ref']), path, root, out)
        return
    if 'oneOf' in s:
        n = 0
        for sub in s['oneOf']:
            e = []
            schema_check(x, sub, path, root, e)
            n += not e
        if n != 1:
            out.append(('E_SHAPE', path, 'matches %d of the allowed forms, not 1' % n))
        return
    if 'const' in s and not _jeq(x, s['const']):
        out.append(('E_SHAPE', path, 'must be %s' % json.dumps(s['const'])))
        return
    if 'enum' in s and not any(_jeq(x, e) for e in s['enum']):
        out.append(('E_SHAPE', path, 'must be one of %s' % json.dumps(s['enum'])))
        return
    if 'type' in s:
        ts = s['type'] if isinstance(s['type'], list) else [s['type']]
        if not any(_is_type(x, t) for t in ts):
            out.append(('E_SHAPE', path, 'must be %s' % '/'.join(ts)))
            return
    jt = _jtype(x)
    if jt == 'number':
        if 'minimum' in s and x < s['minimum']:
            out.append(('E_SHAPE', path, 'below %s' % s['minimum']))
        if 'maximum' in s and x > s['maximum']:
            out.append(('E_SHAPE', path, 'above %s' % s['maximum']))
        if 'exclusiveMinimum' in s and x <= s['exclusiveMinimum']:
            out.append(('E_SHAPE', path, 'must be above %s' % s['exclusiveMinimum']))
    elif jt == 'string':
        if 'pattern' in s and not re.search(s['pattern'], x):
            out.append(('E_SHAPE', path, 'does not match %s' % s['pattern']))
    elif jt == 'array':
        if 'minItems' in s and len(x) < s['minItems']:
            out.append(('E_SHAPE', path, 'fewer than %d items' % s['minItems']))
        if 'maxItems' in s and len(x) > s['maxItems']:
            out.append(('E_SHAPE', path, 'more than %d items' % s['maxItems']))
        if 'items' in s:
            for i, v in enumerate(x):
                schema_check(v, s['items'], _join(path, i), root, out)
    elif jt == 'object':
        for k in s.get('required', []):
            if k not in x:
                out.append(('E_SHAPE', _join(path, k), 'missing'))
        props = s.get('properties', {})
        if 'minProperties' in s and len(x) < s['minProperties']:
            out.append(('E_SHAPE', path, 'fewer than %d keys' % s['minProperties']))
        for k in sorted(x):
            v = x[k]
            if 'propertyNames' in s:
                schema_check(k, s['propertyNames'], _join(path, k), root, out)
            if k in props:
                schema_check(v, props[k], _join(path, k), root, out)
            elif s.get('additionalProperties') is False:
                out.append(('E_SHAPE', _join(path, k), 'unknown key'))
            elif isinstance(s.get('additionalProperties'), dict):
                schema_check(v, s['additionalProperties'], _join(path, k), root, out)


# ------------------------------------------------------------------------------------------- rules
def _rect_in(r, w, h):
    return r[0] + r[2] <= w and r[1] + r[3] <= h and r[2] > 0 and r[3] > 0


def _grown_hit(a, b, g):
    return not (a[0] + a[2] + g <= b[0] - g or b[0] + b[2] + g <= a[0] - g or
                a[1] + a[3] + g <= b[1] - g or b[1] + b[3] + g <= a[1] - g)


def find_limits():
    """Path of R0's limits.json if one is present (env RIG2_LIMITS first), else None."""
    for p in [os.environ.get('RIG2_LIMITS')] + LIMITS_CANDIDATES:
        if p and os.path.exists(p):
            return p
    return None


def limit_names(limits):
    """(channel ids incl. derived, level bones) from a parsed limits.json, or (None, None)."""
    if limits is None:
        return None, None
    ch = {c['id'] for c in limits.get('channels', [])} | {d['id'] for d in limits.get('derived', [])}
    lb = sorted({b for lv in limits.get('levels', []) for b in lv.get('bones', [])})
    return ch, lb


def _load_worn(ld):
    return ld.get('worn') if isinstance(ld, dict) else None


def _load_view(ld):
    """The view a page is for: its load's view, else front."""
    return ld['view'] if isinstance(ld, dict) and 'view' in ld else 'front'


def rules(rig, limits=None):
    out = []
    E = lambda code, path, msg: out.append((code, path, msg))
    bones = rig['bones']
    pages = rig['pages']
    pieces = rig['pieces']
    garments = rig.get('garments', [])
    variants = rig.get('variants', [])
    maps = rig.get('maps', [])
    views = rig['views']
    bases = rig.get('bases', {})
    psize = rig['pageSize']

    def index(coll, name):
        m = {}
        for i, it in enumerate(coll):
            if it['id'] in m:
                E('E_DUP_ID', '%s[%d].id' % (name, i), 'repeats %s' % it['id'])
            else:
                m[it['id']] = it
        return m

    B = index(bones, 'bones')
    P = index(pages, 'pages')
    G = index(garments, 'garments')
    PC = index(pieces, 'pieces')
    V = index(variants, 'variants')
    index(maps, 'maps')
    known_ch, level_bones = limit_names(limits)

    def channel_ok(name, path, code):
        if not CHANNEL_RE.match(name):
            E(code, path, 'bad channel name')
        elif known_ch is not None and name not in known_ch:
            E('E_CHANNEL', path, 'not a channel of limits.json: %s' % name)

    parents = {b['id']: b['parent'] for b in bones}
    kinds = {b['id']: b['kind'] for b in bones}

    # skeleton
    body_have = {b['id'] for b in bones if b['kind'] == 'body'}
    for name in skeleton.BODY:
        if name not in body_have:
            E('E_SKELETON', 'bones', 'body bone %s missing' % name)
    if level_bones is not None:
        for name in level_bones:
            if name not in skeleton.BODY:
                E('E_SKELETON', 'bones', 'limits.json levels name %s, not a spec bone' % name)
    for i, b in enumerate(bones):
        if b['kind'] == 'body':
            if b['id'] not in skeleton.BODY:
                E('E_SKELETON', 'bones[%d]' % i, '%s is not one of the 53 body bones' % b['id'])
            elif b['parent'] != skeleton.BODY[b['id']]:
                E('E_SKELETON', 'bones[%d].parent' % i, '%s must hang from %s' % (b['id'], skeleton.BODY[b['id']]))
            continue
        par = b['parent']
        if par is None:
            E('E_BONE_PARENT', 'bones[%d].parent' % i, 'only pelvis is a root')
            continue
        if par not in B:
            E('E_BONE_PARENT', 'bones[%d].parent' % i, 'unknown parent %s' % par)
            continue
        seen = {b['id']}
        cur = par
        ok = False
        while cur is not None and cur in B:
            if kinds[cur] == 'body':
                ok = True
                break
            if cur in seen:
                break
            seen.add(cur)
            cur = parents[cur]
        if not ok and (cur is None or cur in seen):
            E('E_BONE_PARENT', 'bones[%d].parent' % i, 'chain does not reach a body bone')

    # views
    for vn in sorted(views):
        if views[vn]['base'] not in bases:
            E('E_VIEW', 'views.%s.base' % vn, 'unknown base %s' % views[vn]['base'])
        for ch in sorted(views[vn].get('pArt', {})):
            channel_ok(ch, 'views.%s.pArt' % vn, 'E_VIEW')

    # pages
    face_pages = 0
    for i, pg in enumerate(pages):
        if 'view' in pg and pg['view'] not in views:
            E('E_VIEW', 'pages[%d].view' % i, 'unknown view')
        if 'garment' in pg and pg['garment'] not in G:
            E('E_GARMENT', 'pages[%d].garment' % i, 'unknown garment')
        ld = pg['load']
        if pg['kind'] == 'outfit':
            if not (_load_worn(ld) is not None and _load_worn(ld) == pg.get('garment')):
                E('E_PAGE_LOAD', 'pages[%d].load' % i, 'an outfit page loads only while its garment is worn')
        elif isinstance(ld, dict) and 'worn' in ld:
            E('E_PAGE_LOAD', 'pages[%d].load' % i, 'only outfit pages load by garment')
        if 'view' in pg and pg['view'] != _load_view(ld):
            E('E_PAGE_LOAD', 'pages[%d].load' % i, 'the page is for view %s but loads for %s' % (pg['view'], _load_view(ld)))
        if isinstance(ld, dict) and 'view' in ld and ld['view'] not in views:
            E('E_VIEW', 'pages[%d].load' % i, 'unknown view')
        if pg['kind'] == 'face':
            face_pages += 1
            if face_pages > 1:
                E('E_FACE_PAGE', 'pages[%d]' % i, 'the face has one page')

    # garments
    for i, g in enumerate(garments):
        for pid in g['pages']:
            if pid not in P:
                E('E_PAGE_REF', 'garments[%d].pages' % i, 'unknown page %s' % pid)
            elif _load_worn(P[pid]['load']) != g['id']:
                E('E_PAGE_LOAD', 'garments[%d].pages' % i, 'page %s is not loaded by this garment' % pid)
        for key in ('offNeeds', 'wornWith'):
            for gid in g.get(key, []):
                if gid not in G:
                    E('E_GARMENT', 'garments[%d].%s' % (i, key), 'unknown garment %s' % gid)
    for i, pg in enumerate(pages):
        ld = pg['load']
        if isinstance(ld, dict) and 'worn' in ld and ld['worn'] in G and pg['id'] not in G[ld['worn']]['pages']:
            E('E_PAGE_LOAD', 'pages[%d].load' % i, 'garment %s does not list this page' % ld['worn'])

    # pieces
    zmap = {}
    by_page = {}
    for i, p in enumerate(pieces):
        pp = 'pieces[%d]' % i
        vw = views.get(p['view'])
        if vw is None:
            E('E_VIEW', pp + '.view', 'unknown view')
        else:
            zkey = (p['view'], p['z'])
            if zkey in zmap:
                E('E_Z_DUP', pp + '.z', 'z %d already used by %s' % (p['z'], zmap[zkey]))
            else:
                zmap[zkey] = p['id']
        if p['bone'] not in B:
            E('E_BONE_REF', pp + '.bone', 'unknown bone')
        r, fr, ts = p['rect'], p['frameRect'], p['texScale']
        pg = P.get(p['page'])
        if pg is None:
            E('E_PAGE_REF', pp + '.page', 'unknown page')
        else:
            if not _rect_in(r, psize, psize):
                E('E_RECT', pp + '.rect', 'leaves the page')
            by_page.setdefault(p['page'], []).append(i)
            if p['kind'] == 'outfit':
                if p.get('garment') is None or _load_worn(pg['load']) != p.get('garment'):
                    E('E_PAGE_LOAD', pp + '.page', 'an outfit piece goes on a page loaded by its garment')
            elif pg['kind'] == 'outfit':
                E('E_PAGE_LOAD', pp + '.page', 'only outfit pieces go on outfit pages')
            if _load_view(pg['load']) != p['view']:
                E('E_PAGE_LOAD', pp + '.page', 'the piece is in view %s, its page loads for %s' % (p['view'], _load_view(pg['load'])))
            if (ts == 2) != (pg['kind'] == 'face'):
                E('E_FACE_PAGE', pp + '.page', 'texScale 2 pieces and only they go on the face page')
        if vw is not None and not _rect_in(fr, vw['frame'][0], vw['frame'][1]):
            E('E_RECT', pp + '.frameRect', 'leaves the view frame')
        if r[2] != fr[2] * ts or r[3] != fr[3] * ts:
            E('E_RECT', pp + '.rect', 'size is not frameRect size x texScale')
        if p['kind'] == 'outfit':
            g = G.get(p.get('garment'))
            if g is None:
                E('E_GARMENT', pp + '.garment', 'an outfit piece needs a known garment')
            elif 'state' in p and p['state'] not in g.get('states', []):
                E('E_GARMENT', pp + '.state', 'the garment has no state %s' % p['state'])
        elif 'garment' in p:
            E('E_GARMENT', pp + '.garment', 'only outfit pieces have a garment')
        if p['kind'] in ('hidden', 'map', 'variant') and p.get('restVisible') is not False:
            E('E_HIDDEN', pp + '.restVisible', '%s pieces are transparent at rest' % p['kind'])
        if 'variant' in p and p['variant'] not in V:
            E('E_VARIANT', pp + '.variant', 'unknown variant')
        # mesh
        m = p['mesh']
        v, uv, tri = m['v'], m['uv'], m['tri']
        nv = len(v) // 2
        mesh_ok = len(v) % 2 == 0 and len(uv) == len(v)
        if not mesh_ok:
            E('E_MESH', pp + '.mesh', 'v and uv must be pairs of the same count')
        else:
            if len(tri) % 3:
                E('E_MESH', pp + '.mesh.tri', 'not a multiple of 3')
            elif any(t >= nv for t in tri):
                E('E_MESH', pp + '.mesh.tri', 'index out of range')
            else:
                for k in range(0, len(tri), 3):
                    a, b, c = tri[k], tri[k + 1], tri[k + 2]
                    cr = (v[2 * b] - v[2 * a]) * (v[2 * c + 1] - v[2 * a + 1]) - (v[2 * c] - v[2 * a]) * (v[2 * b + 1] - v[2 * a + 1])
                    if not cr > 1e-9:
                        E('E_MESH', pp + '.mesh.tri', 'triangle %d has zero area or the wrong winding' % (k // 3))
                        break
            if m['type'] in ('strip', 'lattice') and not ('cols' in m and 'rows' in m and m['cols'] * m['rows'] == nv):
                E('E_MESH', pp + '.mesh', '%s needs cols x rows = vertex count' % m['type'])
            for k in range(nv):
                x, y = v[2 * k], v[2 * k + 1]
                if x < fr[0] - EDGE_TOL or x > fr[0] + fr[2] + EDGE_TOL or y < fr[1] - EDGE_TOL or y > fr[1] + fr[3] + EDGE_TOL:
                    E('E_MESH', pp + '.mesh.v', 'vertex %d outside frameRect' % k)
                    break
            for k in range(nv):
                x, y = uv[2 * k], uv[2 * k + 1]
                if x < r[0] - EDGE_TOL or x > r[0] + r[2] + EDGE_TOL or y < r[1] - EDGE_TOL or y > r[1] + r[3] + EDGE_TOL:
                    E('E_UV', pp + '.mesh.uv', 'uv %d outside rect' % k)
                    break
        # skin
        sk = p['skin']
        for bn in sk['bones']:
            if bn not in B:
                E('E_BONE_REF', pp + '.skin.bones', 'unknown bone %s' % bn)
        if p['bone'] not in sk['bones']:
            E('E_SKIN', pp + '.skin.bones', 'the piece\'s own bone is not in skin.bones')
        if mesh_ok:
            j, w = sk['j'], sk['w']
            nb = len(sk['bones'])
            if len(j) != 2 * nv or len(w) != 2 * nv:
                E('E_SKIN', pp + '.skin', 'j and w need 2 entries per vertex')
            else:
                bad = None
                joint_bad = None
                for k in range(nv):
                    j0, j1, w0, w1 = j[2 * k], j[2 * k + 1], w[2 * k], w[2 * k + 1]
                    if j0 < 0 or j0 >= nb or j1 < -1 or j1 >= nb:
                        bad = 'vertex %d: bone index out of range' % k
                    elif j1 == -1 and w1 != 0:
                        bad = 'vertex %d: weight on an unused slot' % k
                    elif abs(w0 + w1 - 1) > WSUM_TOL:
                        bad = 'vertex %d: weights sum to %s' % (k, w0 + w1)
                    elif j1 >= 0 and w1 > 0 and joint_bad is None:
                        a, b = sk['bones'][j0], sk['bones'][j1]
                        if not skeleton.adjacent(a, b, parents):
                            joint_bad = 'vertex %d: %s and %s are not parent and child' % (k, a, b)
                    if bad:
                        break
                if bad:
                    E('E_SKIN', pp + '.skin', bad)
                if joint_bad:
                    E('E_SKIN_JOINT', pp + '.skin.j', joint_bad)
        # overlaps
        for k, ov in enumerate(p.get('overlaps', [])):
            if ov['joint'] not in B:
                E('E_BONE_REF', '%s.overlaps[%d].joint' % (pp, k), 'unknown bone')
            mn = ov.get('minPx', OVERLAP_MIN_PX)
            if ov['pastPx'] < mn:
                E('E_OVERLAP', '%s.overlaps[%d]' % (pp, k), 'painted %s px past the joint, needs %s' % (ov['pastPx'], mn))
        # base
        bs = bases.get(p['base']['name'])
        if bs is None:
            E('E_BASE', pp + '.base', 'unknown base %s' % p['base']['name'])
        elif bs['md5'] != p['base']['md5']:
            E('E_BASE_STALE', pp + '.base', 'cut from an older %s' % p['base']['name'])

    # z switches (after every base z is known)
    for i, p in enumerate(pieces):
        for k, sw in enumerate(p.get('zSwitch', [])):
            sp = 'pieces[%d].zSwitch[%d]' % (i, k)
            channel_ok(sw['channel'], sp + '.channel', 'E_Z_SWITCH')
            if sw['z'] == p['z'] or (p['view'], sw['z']) in zmap:
                E('E_Z_SWITCH', sp, 'switch z %d is a base z' % sw['z'])

    # rect overlaps per page
    for pid in sorted(by_page):
        idx = by_page[pid]
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                pa, pb = pieces[idx[a]], pieces[idx[b]]
                if pa['rect'] == pb['rect'] and pa['md5'] == pb['md5']:
                    continue               # the same pixels shared by two pieces
                if _grown_hit(pa['rect'], pb['rect'], GUTTER):
                    E('E_RECT_OVERLAP', 'pieces[%d].rect' % idx[b], 'too close to %s on %s' % (pa['id'], pid))

    # variants, maps
    for i, vr in enumerate(variants):
        channel_ok(vr['channel'], 'variants[%d].channel' % i, 'E_VARIANT')
        if isinstance(vr['at'], list) and not vr['at'][0] < vr['at'][1]:
            E('E_VARIANT', 'variants[%d].at' % i, 'band needs lo < hi')
        for key in ('pieces', 'replaces'):
            for pid in vr.get(key, []):
                if pid not in PC:
                    E('E_VARIANT', 'variants[%d].%s' % (i, key), 'unknown piece %s' % pid)
    for i, mp in enumerate(maps):
        if mp['piece'] not in PC:
            E('E_MAP', 'maps[%d].piece' % i, 'unknown piece')
        err = formula.check(mp['drive'])
        if err:
            E('E_FORMULA', 'maps[%d].drive' % i, err)
        for ch in formula.channels(mp['drive']):
            channel_ok(ch, 'maps[%d].drive' % i, 'E_FORMULA')
    face = rig.get('face')
    if face is not None and 'depthMap' in face and face['depthMap'] not in PC:
        E('E_MAP', 'face.depthMap', 'unknown piece')

    # final stage
    if rig['stage'] == 'final':
        if face is None:
            E('E_FINAL', 'face', 'the face block is required')
        else:
            for k in FINAL_FACE_KEYS:
                if k not in face:
                    E('E_FINAL', 'face.' + k, 'required in a final rig')
            if 'eyes' in face:
                for s in ('R', 'L'):
                    if s not in face['eyes']:
                        E('E_FINAL', 'face.eyes', 'eye %s missing' % s)
        for vn in sorted(views):
            if not views[vn].get('pArt'):
                E('E_FINAL', 'views.%s.pArt' % vn, 'required in a final rig')
        for i, b in enumerate(bones):
            if b['kind'] == 'body' and not b['rest']:
                E('E_FINAL', 'bones[%d].rest' % i, 'rest angles required in a final rig')
    return out


# ------------------------------------------------------------------------------------------- files
def _md5(b):
    return hashlib.md5(b).hexdigest()


def tile_md5s(rgba, tile=32):
    """rgba: (H, W, 4) uint8 numpy array. Row-major list of md5 per tile, None for an all-zero tile."""
    h, w = rgba.shape[:2]
    out = []
    for ty in range(0, h, tile):
        for tx in range(0, w, tile):
            t = rgba[ty:ty + tile, tx:tx + tile]
            out.append(None if not t.any() else _md5(t.tobytes()))
    return out


def files(rig, root):
    import numpy as np
    from PIL import Image
    out = []
    E = lambda code, path, msg: out.append((code, path, msg))
    dec = {}
    for i, pg in enumerate(rig['pages']):
        fp = os.path.join(root, pg['file'])
        if not os.path.exists(fp):
            E('E_FILE', 'pages[%d].file' % i, 'missing')
            continue
        with open(fp, 'rb') as f:
            raw = f.read()
        if _md5(raw) != pg['md5']:
            E('E_FILE', 'pages[%d].md5' % i, 'file md5 differs')
        im = Image.open(fp)
        if im.mode != 'RGBA' or im.size != (rig['pageSize'], rig['pageSize']):
            E('E_FILE', 'pages[%d].file' % i, 'not a %d^2 RGBA PNG' % rig['pageSize'])
            continue
        a = np.asarray(im, dtype=np.uint8)
        dec[pg['id']] = a
        if 'rgbaMd5' in pg and _md5(a.tobytes()) != pg['rgbaMd5']:
            E('E_FILE', 'pages[%d].rgbaMd5' % i, 'decoded bytes differ')
        got = tile_md5s(a, rig['tile'])
        nbad = sum(1 for x, y in zip(got, pg['tiles']['md5']) if x != y)
        if nbad:
            E('E_TILE', 'pages[%d].tiles' % i, '%d tiles differ' % nbad)
    for i, p in enumerate(rig['pieces']):
        a = dec.get(p['page'])
        if a is None:
            continue
        x, y, w, h = p['rect']
        if _md5(np.ascontiguousarray(a[y:y + h, x:x + w]).tobytes()) != p['md5']:
            E('E_PIECE_MD5', 'pieces[%d].md5' % i, 'rect bytes differ')
    return out


def load_limits(path):
    if path is None:
        return None
    with open(path) as f:
        return json.load(f)


def validate(rig, schema=None, root=None, limits=None):
    """[{code, path, msg}] sorted by path then code; empty = pass. limits: parsed limits.json or None."""
    if schema is None:
        with open(SCHEMA_PATH) as f:
            schema = json.load(f)
    out = []
    schema_check(rig, schema, '', schema, out)
    if not out:
        out = rules(rig, limits)
        if root is not None:
            out += files(rig, root)
    out.sort(key=lambda t: (t[1], t[0], t[2]))
    return [dict(code=c, path=p, msg=m) for c, p, m in out]


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('rig')
    ap.add_argument('--files', default=None)
    ap.add_argument('--no-files', action='store_true')
    ap.add_argument('--limits', default=None)
    ap.add_argument('--no-limits', action='store_true')
    o = ap.parse_args(argv)
    with open(o.rig) as f:
        rig = json.load(f)
    root = None if o.no_files else (o.files or os.path.dirname(os.path.abspath(o.rig)))
    lim = None if o.no_limits else load_limits(o.limits or find_limits())
    f = validate(rig, root=root, limits=lim)
    print(json.dumps({'ok': not f, 'findings': f}))
    return 1 if f else 0


if __name__ == '__main__':
    sys.exit(main())
