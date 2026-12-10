"""atlas2.py: pack rig2 pieces into 2048 x 2048 pages with 32 px tiles and md5s (spec §4.9, §6.2).

Extends body2d_tools/atlas.py. That packer scattered 32 px tiles of full-frame layers (good for a static stack);
rig2 pieces are meshes, so each piece needs one contiguous rect its uvs point into. Here each piece gets a cell that
starts on the 32 px grid and holds its rect plus a >= 2 px transparent gutter (no bilinear bleed between pieces),
shelf-packed tallest first. Page groups:
    body               every front body, hidden, map, metal and hair piece at 1x  -> pages body0, body1, ...
    face               the face at 2x: ONE page (an overflow is an error)        -> page face
    outfit:<garment>   each garment's pieces, loaded only while it is worn       -> pages outfit_<garment>0, ...
    view:<view>        later views, loaded only while that view is drawn        -> pages view_<view>0, ...
    outfit:<g>@<view>  a garment in a later view: loaded while worn AND drawn   -> pages outfit_<g>_<view>0, ...
Colour under alpha 0 is zeroed first, so md5s are stable and pieces round-trip byte for byte. Per page: the PNG md5,
the decoded RGBA md5 and an md5 per 32 px tile (null for an empty tile)."""
import hashlib
import os

import numpy as np
from PIL import Image

TILE = 32
PAGE = 2048
GUTTER = 2


def _md5(b):
    return hashlib.md5(b).hexdigest()


def tile_md5s(rgba, tile=TILE):
    h, w = rgba.shape[:2]
    out = []
    for ty in range(0, h, tile):
        for tx in range(0, w, tile):
            t = rgba[ty:ty + tile, tx:tx + tile]
            out.append(None if not t.any() else _md5(np.ascontiguousarray(t).tobytes()))
    return out


def group_of(piece):
    """'body' | 'face' | 'outfit:<g>' | 'view:<v>' for a piece dict (kind, texScale, garment, view)."""
    view = piece.get('view', 'front')
    if piece['kind'] == 'outfit':
        return 'outfit:' + piece['garment'] + ('' if view == 'front' else '@' + view)
    if view != 'front':
        return 'view:' + view
    if piece.get('texScale', 1) == 2:
        return 'face'
    return 'body'


def _cell(n):
    return -(-(n + 2 * GUTTER) // TILE) * TILE


def shelf(sizes, page=PAGE):
    """sizes: [(key, w, h)]. Returns {key: (page_index, x, y)} of each rect (inside its cell, after the gutter)."""
    order = sorted(sizes, key=lambda t: (-_cell(t[2]), -_cell(t[1]), str(t[0])))
    out = {}
    pg, x, y, shelf_h = 0, 0, 0, 0
    for key, w, h in order:
        cw, ch = _cell(w), _cell(h)
        if cw > page or ch > page:
            raise ValueError('%s (%dx%d) does not fit a %d page' % (key, w, h, page))
        if x + cw > page:
            x, y, shelf_h = 0, y + shelf_h, 0
        if y + ch > page:
            pg, x, y, shelf_h = pg + 1, 0, 0, 0
        out[key] = (pg, x + GUTTER, y + GUTTER)
        x += cw
        shelf_h = max(shelf_h, ch)
    return out


def pack(pieces, out_dir=None, page=PAGE):
    """pieces: [dict(id, rgba (h, w, 4) uint8 at texScale, kind, texScale, garment?, view?)].
    Returns dict(pages=[page entries for rig2.json, with 'array'], placed={id: (page_id, rect)},
    stats). Writes pages/<id>.png under out_dir when given."""
    groups = {}
    for p in pieces:
        a = p['rgba']
        if a.ndim != 3 or a.shape[0] == 0 or a.shape[1] == 0:
            raise ValueError('piece %s is empty (%s): nothing to pack' % (p['id'], 'x'.join(map(str, a.shape[:2]))))
        if not a[..., 3].any():
            raise ValueError('piece %s is fully transparent: nothing to pack' % p['id'])
        groups.setdefault(group_of(p), []).append(p)
    pages = []
    placed = {}
    per_group = {}
    for g in sorted(groups):
        ps = groups[g]
        pos = shelf([(p['id'], p['rgba'].shape[1], p['rgba'].shape[0]) for p in ps], page)
        n = 1 + max(v[0] for v in pos.values())
        if g == 'face' and n > 1:
            raise ValueError('the face does not fit one page')
        if g == 'face':
            ids, kind, load = ['face'], 'face', 'always'
        elif g == 'body':
            ids, kind, load = ['body%d' % k for k in range(n)], 'body', 'always'
        elif g.startswith('outfit:') and '@' in g:
            gid, vid = g.split(':', 1)[1].split('@')
            ids, kind, load = ['outfit_%s_%s%d' % (gid, vid, k) for k in range(n)], 'outfit', {'worn': gid, 'view': vid}
        elif g.startswith('outfit:'):
            gid = g.split(':', 1)[1]
            ids, kind, load = ['outfit_%s%d' % (gid, k) for k in range(n)], 'outfit', {'worn': gid}
        else:
            vid = g.split(':', 1)[1]
            ids, kind, load = ['view_%s%d' % (vid, k) for k in range(n)], 'view', {'view': vid}
        per_group[g] = n
        arrs = [np.zeros((page, page, 4), np.uint8) for _ in range(n)]
        for p in ps:
            k, x, y = pos[p['id']]
            a = p['rgba'].copy()
            a[a[..., 3] == 0] = 0
            h, w = a.shape[:2]
            arrs[k][y:y + h, x:x + w] = a
            placed[p['id']] = (ids[k], [x, y, w, h])
        for k in range(n):
            e = dict(id=ids[k], kind=kind, file='pages/%s.png' % ids[k], size=[page, page], load=load, array=arrs[k])
            if kind == 'outfit':
                e['garment'] = load['worn']
            if 'view' in load if isinstance(load, dict) else False:
                e['view'] = load['view']
            pages.append(e)
    for e in pages:
        a = e['array']
        e['rgbaMd5'] = _md5(a.tobytes())
        e['tiles'] = dict(cols=page // TILE, rows=page // TILE, md5=tile_md5s(a))
        if out_dir is not None:
            fp = os.path.join(out_dir, e['file'])
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            Image.fromarray(a, 'RGBA').save(fp, format='PNG', compress_level=6)
            with open(fp, 'rb') as f:
                e['md5'] = _md5(f.read())
    used = sum(int(np.prod(p['rgba'].shape[:2])) for p in pieces)
    stats = dict(pages=len(pages), used_px=used, fill=round(used / (len(pages) * page * page), 4) if pages else 0,
                 rgba_bytes=len(pages) * page * page * 4, etc2_bytes=len(pages) * page * page, by_group=per_group)
    return dict(pages=pages, placed=placed, stats=stats)


def piece_md5(page_array, rect):
    x, y, w, h = rect
    return _md5(np.ascontiguousarray(page_array[y:y + h, x:x + w]).tobytes())


def unpack(page_array, rect):
    x, y, w, h = rect
    return page_array[y:y + h, x:x + w].copy()


def _worn_set(worn):
    if worn is None:
        return None
    if isinstance(worn, (str, bytes)):
        raise TypeError('worn is a set of garment ids, not a string: %r' % (worn,))
    return set(worn)


def loaded(pages, worn=None, view='front'):
    """The pages in memory at once: the 'always' pages (body and face of the front; they stay resident in every
    view), the outfit pages of the garments worn in that view (worn: a set of garment ids, None = every garment),
    and the pages of the view being drawn."""
    worn = _worn_set(worn)
    out = []
    for e in pages:
        ld = e['load']
        if ld == 'always':
            out.append(e)
            continue
        if ld.get('view', 'front') != view:
            continue
        if 'worn' not in ld or worn is None or ld['worn'] in worn:
            out.append(e)
    return out


def budget(pages, worn=None, view='front', transition_from=None, max_rgba_mb=96.0, max_etc2_mb=24.0,
           transition_cap_mb=(128.0, 32.0), page=PAGE):
    """Phone memory for the pages loaded together; ETC2 RGBA is 1 byte per px.

    Steady state (lead ruling, 10 Dec): a view never holds more than max_rgba_mb / max_etc2_mb (96 / 24 MB;
    CANON_PLAN L4's 4-page front set is 67.1 / 16.8 MB).
    Transitions: with transition_from (the view being swapped from), the pages of both views are counted and checked
    against transition_cap_mb (RGBA, ETC2), default 128 / 32 MB. The rule R5 follows: the incoming view's pages load
    while the outgoing view's are still resident, and the outgoing view's pages are freed as soon as the incoming
    view's first frame is drawn. The result's `cap` says which caps applied."""
    ids = {e['id'] for e in loaded(pages, worn, view)}
    if transition_from is not None:
        ids |= {e['id'] for e in loaded(pages, worn, transition_from)}
    n = len(ids)
    rgba = n * page * page * 4 / 1e6
    etc2 = n * page * page / 1e6
    if transition_from is not None:
        cap_rgba, cap_etc2 = transition_cap_mb
        cap = 'transition'
    else:
        cap_rgba, cap_etc2 = max_rgba_mb, max_etc2_mb
        cap = 'steady'
    return dict(pages=n, rgba_mb=round(rgba, 1), etc2_mb=round(etc2, 1), cap=cap, cap_rgba_mb=cap_rgba,
                cap_etc2_mb=cap_etc2, ok=rgba <= cap_rgba and etc2 <= cap_etc2)
