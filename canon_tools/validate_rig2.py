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
import math
import os
import re
import struct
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
            out.append(('E_SHAPE', path, s.get('x-message', 'matches %d of the allowed forms, not 1' % n)))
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
    if jt == 'number' and not math.isfinite(x):
        out.append(('E_SHAPE', path, 'not a finite number'))
        return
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
            return                      # too long to walk: refuse without reading every item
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


def spline_points(face, name):
    """The face-block point list a spline name binds to (lidUpper_R -> lidSplines.R.upper,
    lipUpperOuter -> lipColumns.upperOuter), or None."""
    if face is None:
        return None
    m = re.match(r'^lid(Upper|Lower)_([LR])$', name)
    if m:
        eye = face.get('lidSplines', {}).get(m.group(2))
        pts = eye.get(m.group(1).lower()) if isinstance(eye, dict) else None
        return pts if isinstance(pts, list) and pts else None
    if name.startswith('lip') and len(name) > 3:
        key = name[3].lower() + name[4:]
        pts = face.get('lipColumns', {}).get(key)
        return pts if isinstance(pts, list) and pts else None
    return None


def _cycles(graph):
    """Nodes that can reach themselves through graph (id -> [ids])."""
    out = set()
    for start in graph:
        stack = list(graph[start])
        seen = set()
        while stack:
            cur = stack.pop()
            if cur == start:
                out.add(start)
                break
            if cur in seen or cur not in graph:
                continue
            seen.add(cur)
            stack += graph[cur]
    return out


def rules(rig, limits=None):
    out = []
    E = lambda code, path, msg: out.append((code, path, msg))
    bones = rig['bones']
    pages = rig['pages']
    pieces = rig['pieces']
    garments = rig.get('garments', [])
    variants = rig.get('variants', [])
    maps = rig.get('maps', [])
    vsw = rig.get('viewSwitches', [])
    views = rig['views']
    bases = rig.get('bases', {})
    face = rig.get('face')
    psize = rig['pageSize']
    all_ids = {}

    def index(coll, name):
        m = {}
        for i, it in enumerate(coll):
            if it['id'] in all_ids:
                E('E_DUP_ID', '%s[%d].id' % (name, i), 'repeats %s (%s)' % (it['id'], all_ids[it['id']]))
            else:
                all_ids[it['id']] = name
            if it['id'] not in m:
                m[it['id']] = it
        return m

    B = index(bones, 'bones')
    P = index(pages, 'pages')
    G = index(garments, 'garments')
    PC = index(pieces, 'pieces')
    V = index(variants, 'variants')
    index(maps, 'maps')
    index(vsw, 'viewSwitches')
    known_ch, level_bones = limit_names(limits)

    def channel_ok(name, path, code):
        if not CHANNEL_RE.match(name) or name in formula.RESERVED:
            E(code, path, 'bad channel name')
        elif known_ch is not None and name not in known_ch:
            E('E_CHANNEL', path, 'not a channel of limits.json: %s' % name)

    def expr_ok(s, path, condition=False):
        err = formula.check(s)
        if err:
            E('E_FORMULA', path, err)
        elif condition and not formula.channels(s):
            E('E_FORMULA', path, 'needs a channel (a constant condition never changes)')
        for ch in formula.channels(s):
            channel_ok(ch, path, 'E_FORMULA')

    parents = {}
    kinds = {}
    for b in bones:
        parents[b['id']] = b['parent']
        kinds[b['id']] = b['kind']

    # skeleton
    body_have = {b['id'] for b in bones if b['kind'] == 'body'}
    for name in skeleton.BODY:
        if name not in body_have:
            E('E_SKELETON', 'bones', 'body bone %s missing' % name)
    if level_bones is not None:
        for name in level_bones:
            if name not in skeleton.BODY:
                E('E_SKELETON', 'bones', 'limits.json levels name %s, not a spec bone' % name)
    front = views.get('front')
    for i, b in enumerate(bones):
        bp = 'bones[%d]' % i
        # pivots within the frame +/- one frame
        if front is not None:
            W, H = front['frame']
            x, y = b['pivot']
            if not (-W <= x <= 2 * W and -H <= y <= 2 * H):
                E('E_PIVOT', bp + '.pivot', 'more than a frame outside the front frame')
        for vn in sorted(b.get('pivots', {})):
            if vn not in views:
                E('E_VIEW', '%s.pivots.%s' % (bp, vn), 'unknown view')
                continue
            W, H = views[vn]['frame']
            x, y = b['pivots'][vn]
            if not (-W <= x <= 2 * W and -H <= y <= 2 * H):
                E('E_PIVOT', '%s.pivots.%s' % (bp, vn), 'more than a frame outside the %s frame' % vn)
        # deformer fields
        for key in ('drive', 'axis', 'scale'):
            if key in b and b['kind'] != 'deformer':
                E('E_DEFORMER', '%s.%s' % (bp, key), 'only deformer bones have %s' % key)
        if b['kind'] == 'deformer':
            if 'drive' in b:
                expr_ok(b['drive'], bp + '.drive')
            if 'axis' in b and b['axis'][0] == 0 and b['axis'][1] == 0:
                E('E_DEFORMER', bp + '.axis', 'zero axis')
        if b['kind'] == 'body':
            if b['id'] not in skeleton.BODY:
                E('E_SKELETON', bp, '%s is not one of the 53 body bones' % b['id'])
            elif b['parent'] != skeleton.BODY[b['id']]:
                E('E_SKELETON', bp + '.parent', '%s must hang from %s' % (b['id'], skeleton.BODY[b['id']]))
            continue
        par = b['parent']
        if par is None:
            E('E_BONE_PARENT', bp + '.parent', 'only pelvis is a root')
            continue
        if par not in B:
            E('E_BONE_PARENT', bp + '.parent', 'unknown parent %s' % par)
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
            E('E_BONE_PARENT', bp + '.parent', 'chain does not reach a body bone')

    # views
    used_views = {p['view'] for p in pieces}
    for vn in sorted(views):
        if views[vn]['base'] not in bases:
            E('E_VIEW', 'views.%s.base' % vn, 'unknown base %s' % views[vn]['base'])
        for ch in sorted(views[vn].get('pArt', {})):
            channel_ok(ch, 'views.%s.pArt' % vn, 'E_VIEW')
        if vn not in used_views:
            E('E_VIEW', 'views.%s' % vn, 'no piece is drawn in this view')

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
    for key in ('offNeeds', 'wornWith'):
        graph = {}
        for g in garments:
            graph.setdefault(g['id'], [])
            graph[g['id']] += [x for x in g.get(key, []) if x in G]
        cyc = _cycles(graph)
        for i, g in enumerate(garments):
            if g['id'] in cyc and G[g['id']] is g:
                E('E_GARMENT', 'garments[%d].%s' % (i, key), '%s is in a %s cycle' % (g['id'], key))
    for i, pg in enumerate(pages):
        ld = pg['load']
        if isinstance(ld, dict) and 'worn' in ld and ld['worn'] in G and pg['id'] not in G[ld['worn']]['pages']:
            E('E_PAGE_LOAD', 'pages[%d].load' % i, 'garment %s does not list this page' % ld['worn'])

    # face stencils
    if face is not None:
        for sn in sorted(face.get('stencils', {})):
            st = face['stencils'][sn]
            for part in ('upper', 'lower'):
                if spline_points(face, st[part]) is None:
                    E('E_FACE', 'face.stencils.%s.%s' % (sn, part), 'no face spline %s' % st[part])
        if 'depthMap' in face and face['depthMap'] not in PC:
            E('E_MAP', 'face.depthMap', 'unknown piece')

    # pieces
    zmap = {}
    by_page = {}
    links = []                                   # valid pin and rides links: (piece index, kind, target id)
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
                seen_t = set()
                for k in range(0, len(tri), 3):
                    a, b, c = tri[k], tri[k + 1], tri[k + 2]
                    cr = (v[2 * b] - v[2 * a]) * (v[2 * c + 1] - v[2 * a + 1]) - (v[2 * c] - v[2 * a]) * (v[2 * b + 1] - v[2 * a + 1])
                    if not cr > 1e-9:
                        E('E_MESH', pp + '.mesh.tri', 'triangle %d has zero area or the wrong winding' % (k // 3))
                        break
                    key = tuple(sorted((a, b, c)))
                    if key in seen_t:
                        E('E_MESH', pp + '.mesh.tri', 'triangle %d repeats' % (k // 3))
                        break
                    seen_t.add(key)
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
        # R5 fields
        if 'clip' in p:
            if face is None or p['clip']['stencil'] not in face.get('stencils', {}):
                E('E_FACE', pp + '.clip', 'no face stencil %s' % p['clip']['stencil'])
        if 'spline' in p:
            if spline_points(face, p['spline']) is None:
                E('E_FACE', pp + '.spline', 'no face spline %s' % p['spline'])
            elif m['type'] != 'strip':
                E('E_FACE', pp + '.spline', 'a spline-bound piece needs a strip mesh')
        if 'pin' in p:
            pn = p['pin']
            tgt = PC.get(pn['piece'])
            if ('vertex' in pn) == ('u' in pn):
                E('E_PIN', pp + '.pin', 'a pin has a vertex or a u, not both or neither')
            elif tgt is None or pn['piece'] == p['id']:
                E('E_PIN', pp + '.pin', 'pinned to an unknown piece or to itself')
            elif 'vertex' in pn and pn['vertex'] >= len(tgt['mesh']['v']) // 2:
                E('E_PIN', pp + '.pin', 'vertex %d is not in %s' % (pn['vertex'], pn['piece']))
            elif 'u' in pn and tgt['mesh']['type'] != 'strip':
                E('E_PIN', pp + '.pin', 'u pins need a strip piece')
            else:
                links.append((i, 'pin', pn['piece']))
        if 'rides' in p:
            tgt = PC.get(p['rides'])
            if p['rides'] == p['id']:
                E('E_MAP', pp + '.rides', 'a piece cannot ride itself')
            elif p['kind'] != 'map':
                E('E_MAP', pp + '.rides', 'only map pieces ride a lattice')
            elif tgt is None or tgt['mesh']['type'] != 'lattice':
                E('E_MAP', pp + '.rides', '%s is not a lattice piece' % p['rides'])
            else:
                links.append((i, 'rides', p['rides']))

    # cycles through pin and rides links together: each piece on one is reported at the link it starts
    adj = {}
    for i, kind, tgt in links:
        adj.setdefault(pieces[i]['id'], []).append(tgt)
    for i, kind, tgt in links:
        me = pieces[i]['id']
        stack, seen, found = [tgt], set(), False
        while stack:
            cur = stack.pop()
            if cur == me:
                found = True
                break
            if cur in seen:
                continue
            seen.add(cur)
            stack += adj.get(cur, [])
        if found:
            if kind == 'pin':
                E('E_PIN', 'pieces[%d].pin' % i, 'pin/rides cycle back to %s' % me)
            else:
                E('E_MAP', 'pieces[%d].rides' % i, 'pin/rides cycle back to %s' % me)

    # z switches (after every base z is known)
    zsw = {}
    for i, p in enumerate(pieces):
        for k, sw in enumerate(p.get('zSwitch', [])):
            sp = 'pieces[%d].zSwitch[%d]' % (i, k)
            have = [x in sw for x in ('channel', 'at', 'hysteresis')]
            if not ('when' in sw or all(have)):
                E('E_Z_SWITCH', sp, 'needs when, or channel, at and hysteresis')
            elif any(have) and not all(have):
                E('E_Z_SWITCH', sp, 'channel, at and hysteresis go together')
            if 'channel' in sw:
                channel_ok(sw['channel'], sp + '.channel', 'E_Z_SWITCH')
            if 'when' in sw:
                expr_ok(sw['when'], sp + '.when', condition=True)
            if sw['z'] == p['z'] or (p['view'], sw['z']) in zmap:
                E('E_Z_SWITCH', sp, 'switch z %d is a base z' % sw['z'])
            zk = (p['view'], sw['z'])
            if zk in zsw and zsw[zk] != i:
                E('E_Z_SWITCH', sp, 'switch z %d is also %s\'s switch z' % (sw['z'], pieces[zsw[zk]]['id']))
            elif zk not in zsw:
                zsw[zk] = i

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

    # variants, maps, view switches
    for i, vr in enumerate(variants):
        channel_ok(vr['channel'], 'variants[%d].channel' % i, 'E_VARIANT')
        if isinstance(vr['at'], list) and not vr['at'][0] < vr['at'][1]:
            E('E_VARIANT', 'variants[%d].at' % i, 'band needs lo < hi')
        for key in ('pieces', 'replaces'):
            for pid in vr.get(key, []):
                if pid not in PC:
                    E('E_VARIANT', 'variants[%d].%s' % (i, key), 'unknown piece %s' % pid)
        if set(vr['pieces']) & set(vr.get('replaces', [])):
            E('E_VARIANT', 'variants[%d].replaces' % i, 'a variant replaces one of its own pieces')
    for i, mp in enumerate(maps):
        if mp['piece'] not in PC:
            E('E_MAP', 'maps[%d].piece' % i, 'unknown piece')
        elif PC[mp['piece']]['kind'] != 'map':
            E('E_MAP', 'maps[%d].piece' % i, '%s is not a map piece' % mp['piece'])
        expr_ok(mp['drive'], 'maps[%d].drive' % i)
    for i, sw in enumerate(vsw):
        sp = 'viewSwitches[%d]' % i
        src = sw.get('from', 'front')
        if sw['view'] not in views:
            E('E_VIEW', sp + '.view', 'unknown view')
        if src not in views:
            E('E_VIEW', sp + '.from', 'unknown view')
        if sw['view'] == src:
            E('E_VIEW', sp + '.view', 'switches to its own view')
        channel_ok(sw['channel'], sp + '.channel', 'E_VIEW')
        if 'when' in sw:
            expr_ok(sw['when'], sp + '.when', condition=True)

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


PNG_SIG = b'\x89PNG\r\n\x1a\n'


def png_header(raw):
    """(w, h, depth, colour type, interlace) from a PNG's IHDR, or None if raw is not a PNG."""
    if len(raw) < 33 or raw[:8] != PNG_SIG or raw[12:16] != b'IHDR':
        return None
    w, h = struct.unpack('>II', raw[16:24])
    return w, h, raw[24], raw[25], raw[28]


def _inside(root, path):
    r = os.path.realpath(root)
    p = os.path.realpath(path)
    return p == r or p.startswith(r + os.sep)


def files(rig, root):
    import numpy as np
    from PIL import Image
    out = []
    E = lambda code, path, msg: out.append((code, path, msg))
    dec = {}
    size = rig['pageSize']
    for name in sorted(rig.get('bases', {})):
        fp = os.path.join(root, rig['bases'][name]['file'])
        if os.path.lexists(fp) and (not os.path.exists(fp) or not _inside(root, fp)):
            E('E_FILE', 'bases.%s.file' % name, 'outside the rig folder')
    for i, pg in enumerate(rig['pages']):
        fp = os.path.join(root, pg['file'])
        fpath = 'pages[%d].file' % i
        if not os.path.exists(fp):
            E('E_FILE', fpath, 'missing')
            continue
        if not _inside(root, fp):
            E('E_FILE', fpath, 'outside the rig folder')
            continue
        with open(fp, 'rb') as f:
            raw = f.read()
        if _md5(raw) != pg['md5']:
            E('E_FILE', 'pages[%d].md5' % i, 'file md5 differs')
        hd = png_header(raw)
        if hd is None:
            E('E_FILE', fpath, 'not a PNG')
            continue
        if hd != (size, size, 8, 6, 0):
            E('E_FILE', fpath, 'not a %d^2 8-bit RGBA non-interlaced PNG' % size)
            continue
        try:
            with Image.open(fp) as im:
                im.load()
                if im.mode != 'RGBA':
                    raise ValueError(im.mode)
                a = np.asarray(im, dtype=np.uint8)
        except Exception:
            E('E_FILE', fpath, 'not a PNG')
            continue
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


def _no_constants(name):
    raise ValueError('%s is not JSON' % name)


def loads(text):
    """Strict JSON (no NaN or Infinity), as JS JSON.parse reads it."""
    return json.loads(text, parse_constant=_no_constants)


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


def validate_path(path, root=None, limits=None, schema=None):
    """Read a rig2.json strictly and validate it; a file that is not strict JSON is one E_SHAPE at ''."""
    try:
        with open(path, 'rb') as f:
            rig = loads(f.read().decode('utf-8'))
    except (ValueError, UnicodeDecodeError) as e:
        return [dict(code='E_SHAPE', path='', msg='not JSON (%s)' % str(e)[:80])]
    return validate(rig, schema, root, limits)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('rig')
    ap.add_argument('--files', default=None)
    ap.add_argument('--no-files', action='store_true')
    ap.add_argument('--limits', default=None)
    ap.add_argument('--no-limits', action='store_true')
    o = ap.parse_args(argv)
    root = None if o.no_files else (o.files or os.path.dirname(os.path.abspath(o.rig)))
    lim = None if o.no_limits else load_limits(o.limits or find_limits())
    f = validate_path(o.rig, root=root, limits=lim)
    print(json.dumps({'ok': not f, 'findings': f}))
    return 1 if f else 0


if __name__ == '__main__':
    sys.exit(main())
