"""mesh.py: a triangle mesh per piece from its alpha, denser at joints; strip and lattice meshes; bone weights.

Skinned mesh (the default for body pieces): a balanced quadtree over the piece's frameRect. Root cells are `cell` px;
cells within `joint_radius` of a joint pivot are split down to `joint_cell` px; cells with no alpha are dropped; the
tree is 2:1 balanced so neighbouring cells differ by at most one level, and a cell with a finer neighbour is fanned
from its centre (no T-junctions, so nothing cracks when the joint bends). Every alpha > 0 pixel lies inside a kept
cell, so the mesh covers the piece. Triangles follow SCHEMA.md's winding:
(x1 - x0)(y2 - y0) - (x2 - x0)(y1 - y0) > 0 in frame px.

Coordinates: meshes are built in piece-local frame px (0..w, 0..h of frameRect); place() turns them into the
rig2.json `v` (frame px) and `uv` (page px, times texScale).

Bone weights (bone_weights): every vertex rides the piece's bone; near a joint pivot it blends to the bone across
that joint with a smoothstep across the joint line, at most 2 bones per vertex, and only between a parent and its
child (spec §4.9: up to 2 bones, only at joint overlaps). Where two joints pull on one vertex (two children, as
neighbouring fingers off the hand), the second bone is the stronger one with a weight tapered by the other's pull
(w1 - w2), so weights never jump between neighbouring fingers."""
import numpy as np

import skeleton


# ------------------------------------------------------------------------------------------- skinned (quadtree)
def _any(ii, x0, y0, x1, y1):
    """Any True in mask[y0:y1, x0:x1], from the integral image ii (shape (h+1, w+1))."""
    h, w = ii.shape[0] - 1, ii.shape[1] - 1
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    if x1 <= x0 or y1 <= y0:
        return False
    return ii[y1, x1] - ii[y0, x1] - ii[y1, x0] + ii[y0, x0] > 0


def _rect_dist(x0, y0, x1, y1, px, py):
    dx = max(x0 - px, 0, px - x1)
    dy = max(y0 - py, 0, py - y1)
    return (dx * dx + dy * dy) ** 0.5


def skinned(cov, joints=(), cell=16, joint_cell=4, joint_radius=24):
    """cov: (h, w) bool coverage in frame px (h, w multiples of cell). joints: [(x, y)] piece-local frame px.
    Returns dict(type='skinned', v=(n, 2) float local px, tri=(m, 3) int)."""
    h, w = cov.shape
    if h % cell or w % cell:
        raise ValueError('frameRect must be whole cells (cut.crop_box)')
    if cell % joint_cell:
        raise ValueError('joint_cell must divide cell')
    ii = np.zeros((h + 1, w + 1), np.int64)
    ii[1:, 1:] = cov.astype(np.int64).cumsum(0).cumsum(1)

    def target(x, y, s):
        for jx, jy in joints:
            if _rect_dist(x, y, x + s, y + s, jx, jy) < joint_radius:
                return joint_cell
        return cell

    leaves = set()
    stack = [(x, y, cell) for y in range(0, h, cell) for x in range(0, w, cell) if _any(ii, x, y, x + cell, y + cell)]
    while stack:
        x, y, s = stack.pop()
        if s > target(x, y, s):
            hs = s // 2
            for cx, cy in ((x, y), (x + hs, y), (x, y + hs), (x + hs, y + hs)):
                if _any(ii, cx, cy, cx + hs, cy + hs):
                    stack.append((cx, cy, hs))
        else:
            leaves.add((x, y, s))
    sizes = sorted({s for _, _, s in leaves} | {cell})

    def leaf_at(px, py):
        for s in sizes:
            k = (px // s * s, py // s * s, s)
            if k in leaves:
                return k
        return None

    # 2:1 balance
    changed = True
    while changed:
        changed = False
        for (x, y, s) in sorted(leaves, key=lambda t: -t[2]):
            if (x, y, s) not in leaves or s <= joint_cell:
                continue
            split = False
            for t in range(0, s, joint_cell):
                for px, py in ((x + t, y - 1), (x + t, y + s), (x - 1, y + t), (x + s, y + t)):
                    nb = leaf_at(px, py) if 0 <= px < w and 0 <= py < h else None
                    if nb is not None and nb[2] < s // 2:
                        split = True
                        break
                if split:
                    break
            if split:
                leaves.discard((x, y, s))
                hs = s // 2
                for cx, cy in ((x, y), (x + hs, y), (x, y + hs), (x + hs, y + hs)):
                    if _any(ii, cx, cy, cx + hs, cy + hs):
                        leaves.add((cx, cy, hs))
                sizes = sorted(set(sizes) | {hs})
                changed = True
    corners = set()
    for x, y, s in leaves:
        corners |= {(x, y), (x + s, y), (x, y + s), (x + s, y + s)}
    vid = {}
    verts = []

    def V(p):
        if p not in vid:
            vid[p] = len(verts)
            verts.append(p)
        return vid[p]

    tris = []
    for x, y, s in sorted(leaves, key=lambda t: (t[1], t[0], t[2])):
        # boundary walk, clockwise on screen (y down): top L->R, right T->B, bottom R->L, left B->T
        ring = []
        for t in range(0, s, joint_cell):
            if (x + t, y) in corners:
                ring.append((x + t, y))
        for t in range(0, s, joint_cell):
            if (x + s, y + t) in corners:
                ring.append((x + s, y + t))
        for t in range(s, 0, -joint_cell):
            if (x + t, y + s) in corners:
                ring.append((x + t, y + s))
        for t in range(s, 0, -joint_cell):
            if (x, y + t) in corners:
                ring.append((x, y + t))
        if len(ring) == 4:
            a, b, c, d = (V(p) for p in ring)
            tris += [(a, b, c), (a, c, d)]
        else:
            ctr = V((x + s / 2, y + s / 2))
            ids = [V(p) for p in ring]
            for k in range(len(ids)):
                tris.append((ctr, ids[k], ids[(k + 1) % len(ids)]))
    return dict(type='skinned', v=np.array(verts, np.float64).reshape(-1, 2), tri=np.array(tris, np.int64).reshape(-1, 3))


# ------------------------------------------------------------------------------------------- strip and lattice
def lattice(w, h, cols, rows):
    """A cols x rows vertex grid over a w x h local box (the face's 4x4 lattices, the brows' 2x5 strips)."""
    xs = np.linspace(0, w, cols)
    ys = np.linspace(0, h, rows)
    v = np.array([(x, y) for y in ys for x in xs], np.float64)
    tri = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            a = r * cols + c
            b, cc, d = a + 1, a + cols + 1, a + cols
            tri += [(a, b, cc), (a, cc, d)]
    return dict(type='lattice', cols=cols, rows=rows, v=v, tri=np.array(tri, np.int64))


def strip(points_top, points_bottom):
    """A 2-row strip between two polylines of equal length (lid and lip spline strips), local px."""
    pt, pb = np.asarray(points_top, np.float64), np.asarray(points_bottom, np.float64)
    if pt.shape != pb.shape:
        raise ValueError('strip rows need the same number of points')
    n = len(pt)
    v = np.vstack([pt, pb])
    tri = []
    for c in range(n - 1):
        a, b, cc, d = c, c + 1, n + c + 1, n + c
        tri += [(a, b, cc), (a, cc, d)]
    t = np.array(tri, np.int64)
    # keep SCHEMA winding whichever way the rows run
    x0, y0 = v[t[:, 0], 0], v[t[:, 0], 1]
    cr = (v[t[:, 1], 0] - x0) * (v[t[:, 2], 1] - y0) - (v[t[:, 2], 0] - x0) * (v[t[:, 1], 1] - y0)
    t[cr < 0] = t[cr < 0][:, [0, 2, 1]]
    return dict(type='strip', cols=n, rows=2, v=v, tri=t)


def cross(v, tri):
    x0, y0 = v[tri[:, 0], 0], v[tri[:, 0], 1]
    return (v[tri[:, 1], 0] - x0) * (v[tri[:, 2], 1] - y0) - (v[tri[:, 2], 0] - x0) * (v[tri[:, 1], 1] - y0)


def covers(v, tri, mask, origin=(0, 0)):
    """Fraction of mask's True pixel centres (local px) inside some triangle."""
    ys, xs = np.nonzero(mask)
    px, py = xs + 0.5 + origin[0], ys + 0.5 + origin[1]
    hit = np.zeros(len(xs), bool)
    for a, b, c in tri:
        (ax, ay), (bx, by), (cx, cy) = v[a], v[b], v[c]
        x0, x1 = min(ax, bx, cx), max(ax, bx, cx)
        y0, y1 = min(ay, by, cy), max(ay, by, cy)
        m = (~hit) & (px >= x0) & (px <= x1) & (py >= y0) & (py <= y1)
        if not m.any():
            continue
        qx, qy = px[m], py[m]
        d1 = (bx - ax) * (qy - ay) - (qx - ax) * (by - ay)
        d2 = (cx - bx) * (qy - by) - (qx - bx) * (cy - by)
        d3 = (ax - cx) * (qy - cy) - (qx - cx) * (ay - cy)
        inside = (d1 >= -1e-9) & (d2 >= -1e-9) & (d3 >= -1e-9)
        idx = np.nonzero(m)[0]
        hit[idx[inside]] = True
    return float(hit.mean()) if len(hit) else 1.0


def place(m, frame_rect, page_rect, tex_scale):
    """Flat rig2 arrays from a local mesh: v in frame px, uv in page px."""
    v = m['v']
    fv = v + np.array(frame_rect[:2], np.float64)
    uv = v * tex_scale + np.array(page_rect[:2], np.float64)
    out = dict(type=m['type'], v=[float(x) for x in fv.ravel()], uv=[float(x) for x in uv.ravel()],
               tri=[int(x) for x in np.asarray(m['tri']).ravel()])
    if 'cols' in m:
        out['cols'], out['rows'] = int(m['cols']), int(m['rows'])
    return out


def alpha_cover(alpha, tex_scale):
    """Frame-px coverage of an alpha crop at tex_scale (a frame px is covered if any of its page px is)."""
    a = alpha > 0
    if tex_scale == 1:
        return a
    h, w = a.shape
    return a.reshape(h // tex_scale, tex_scale, w // tex_scale, tex_scale).any(axis=(1, 3))


# ------------------------------------------------------------------------------------------- bone weights
def _smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def joints_for(bone, pivots, parents, children=None):
    """Joints of a piece riding `bone`: to its parent at its own pivot, and to each child at the child's pivot.
    Each joint: (other bone, pivot (x, y), unit direction pointing from the pivot toward the other bone's side).
    pivots: bone -> (x, y) in the frame; bones without a pivot are skipped."""
    out = []
    p = parents.get(bone)
    if p is not None and bone in pivots and p in pivots:
        a, b = np.array(pivots[bone], float), np.array(pivots[p], float)
        if np.linalg.norm(b - a) > 0:
            out.append((p, tuple(a), tuple((b - a) / np.linalg.norm(b - a))))
    kids = children if children is not None else [k for k, v in parents.items() if v == bone]
    for c in kids:
        if c in pivots and bone in pivots:
            a, b = np.array(pivots[c], float), np.array(pivots[bone], float)
            if np.linalg.norm(a - b) > 0:
                out.append((c, tuple(a), tuple((a - b) / np.linalg.norm(a - b))))
    return out


def bone_weights(v, bone, joints, radius=16.0, reach=None, parents=None):
    """v: (n, 2) frame px. joints: from joints_for. radius: half-width of the blend across each joint line; reach:
    how far from the pivot a joint's blend acts (default 3 x radius). Returns rig2 skin dict
    {bones, j, w} with 2 slots per vertex, weights rounded to 1e-4 and summing to 1.
    Every bone must be one of the spec skeleton's names (or in parents, for secondary bones), and each joint's other
    bone must be the parent or a child of `bone`."""
    parents = parents if parents is not None else skeleton.BODY
    if bone not in parents:
        raise ValueError('unknown bone %s' % bone)
    reach = reach if reach is not None else 3 * radius
    names = [bone]
    best_w = np.zeros(len(v))
    best_j = np.full(len(v), -1)
    second_w = np.zeros(len(v))
    for other, piv, d in joints:
        if other not in parents:
            raise ValueError('unknown bone %s' % other)
        if not skeleton.adjacent(bone, other, parents):
            raise ValueError('%s and %s are not parent and child' % (bone, other))
        if other not in names:
            names.append(other)
        k = names.index(other)
        rel = v - np.array(piv)
        t = rel @ np.array(d)
        dist = np.linalg.norm(rel, axis=1)
        w = _smooth(-radius, radius, t) * (1 - _smooth(reach * 0.75, reach, dist))
        better = w > best_w
        second_w = np.where(better, best_w, np.maximum(second_w, w))
        best_w = np.where(better, w, best_w)
        best_j = np.where(better, k, best_j)
    # taper: where two joints both pull (neighbouring fingers off one hand), the stronger keeps only its lead over
    # the other, so a vertex's weight changes continuously as it moves from one finger's side to the next
    best_w = best_w - second_w
    w1 = np.round(best_w, 4)
    j1 = np.where(w1 > 0, best_j, -1)
    w1 = np.where(j1 >= 0, w1, 0.0)
    w0 = np.round(1.0 - w1, 4)
    j = np.stack([np.zeros(len(v), int), j1], 1).ravel()
    w = np.stack([w0, w1], 1).ravel()
    return dict(bones=names, j=[int(x) for x in j], w=[float(x) for x in w])
