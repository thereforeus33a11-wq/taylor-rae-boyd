"""Geometry for the clean master (method G3b), so the build reruns on another source.
Every coordinate is measured on final_E2_MB.png (1936x2903, 1x). Another source is described by a geometry JSON:
  {"canvas": [W, H],                          the source's 1x size
   "body_offset": [dx, dy],                   where a body point (x, y) of final_E2_MB lands: (x + dx, y + dy)
   "head": {"s": 1.211, "pivot": [px, py]}}   the head piece scaled by s about pivot (final_E2_MB coords), then offset
That is exactly what the head-size sweep (new_body/head_sweep/build.py) does: it scales the head as one rigid piece
about the chin/neck pivot and keeps the body pixel-identical (its canvas grows at the top, so the body moves down).
A 2x source (e.g. a master) is not a valid source: the method's input is a 1x final.
Head geometry (scaled): the face/head window, the head metal (brow stud, nose stud, ear hoops, ear ball), the eye and
mouth variant boxes, the head prompt region. Body geometry (offset only): every other metal item and prompt region."""
import json, copy
HEAD_ITEM_NAMES = ('brow stud (H1)', 'nose hoop (H2)', 'left-ear hoop (H4)', 'left-ear ball (H4)', 'right-ear hoop (H3)')
CORE = (850, 232, 1086, 470)         # trial G3's face/head window (window_G3.CORE)
FEATHER_1X = 16
CONTEXT_1X = 24
EYE_BOX = (881, 313, 1059, 361)      # where the E1 / E2 finals differ (1x, exclusive end)
MOUTH_BOX = (905, 417, 999, 463)     # where the MA / MB finals differ
# prompt regions (final_E2_MB 1x): content tags per area, used per redraw tile (see run_master_pod.py)
TAGS = {
    'head': ((700, 40, 1200, 480), 'c1_face'),
    'neck': ((800, 460, 1120, 560), 'c2_ears_choker'),
    'torso': ((560, 540, 1380, 1080), 'black t-shirt, short sleeves, cropped t-shirt, shoulders, grey outline, black background'),
    'arm_l': ((140, 600, 640, 1130), 'arm, bare arms, forearm, elbow, pale skin, grey outline, black background'),
    'arm_r': ((1300, 600, 1800, 1130), 'arm, bare arms, forearm, elbow, pale skin, grey outline, black background'),
    'hand_l': ((140, 1130, 520, 1480), 'c3_hand_cuff'),
    'hand_r': ((1400, 1130, 1800, 1480), 'c3_hand_cuff'),
    'belt': ((640, 1060, 1260, 1300), 'c4_belt_navel_hem'),
    'jeans': ((620, 1260, 1260, 2480), 'black jeans, skinny jeans, black pants, legs, thighs, knees, grey outline, black background'),
    'boots': ((700, 2380, 1250, 2903), 'c5_boot_jeanshem'),
}


class Geom:
    def __init__(self, cfg=None):
        cfg = cfg or {}
        self.cfg = cfg
        self.canvas = tuple(cfg.get('canvas', (1936, 2903)))
        self.off = tuple(cfg.get('body_offset', (0.0, 0.0)))
        h = cfg.get('head', {})
        self.s = float(h.get('s', 1.0)); self.piv = tuple(h.get('pivot', (950.0, 495.0)))

    @classmethod
    def load(cls, path):
        return cls(json.load(open(path)) if path else None)

    def identity(self):
        return self.s == 1.0 and self.off == (0.0, 0.0)

    def body_pt(self, p):
        return (p[0] + self.off[0], p[1] + self.off[1])

    def head_pt(self, p):
        return (self.piv[0] + self.s * (p[0] - self.piv[0]) + self.off[0], self.piv[1] + self.s * (p[1] - self.piv[1]) + self.off[1])

    def box(self, b, head):
        f = self.head_pt if head else self.body_pt
        a, c = f((b[0], b[1])), f((b[2], b[3]))
        if self.identity():
            return tuple(b)
        return (int(round(a[0])), int(round(a[1])), int(round(c[0])), int(round(c[1])))

    def item(self, it, head):
        it = copy.deepcopy(it)
        if self.identity():
            return it
        f = self.head_pt if head else self.body_pt; k = self.s if head else 1.0
        for key in ('c', 'ci', 'tip'):
            if key in it: it[key] = tuple(round(v, 2) for v in f(it[key]))
        for key in ('rx', 'ry', 'rxi', 'ryi', 'rad', 'rad_in'):
            if key in it: it[key] = it[key] * k
        if 'pts' in it: it['pts'] = [tuple(round(v, 2) for v in f(p)) for p in it['pts']]
        for key in ('outer', 'inner', 'rect'):
            if key in it:
                a, c = f(it[key][:2]), f(it[key][2:]); it[key] = (a[0], a[1], c[0], c[1])
        return it

    # head window (window_G3 rule): CORE, feather 16 px at 1x, the grid = core + feather + 24 px context
    def core(self):
        return self.box(CORE, True)

    def feather(self):
        return int(round(FEATHER_1X * self.s))

    def outer(self):
        c, f = self.core(), self.feather(); return (c[0] - f, c[1] - f, c[2] + f, c[3] + f)

    def region(self):
        o = self.outer(); return (o[0] - CONTEXT_1X, o[1] - CONTEXT_1X, o[2] + CONTEXT_1X, o[3] + CONTEXT_1X)

    def variant_boxes(self):
        return dict(eye=self.box(EYE_BOX, True), mouth=self.box(MOUTH_BOX, True))

    def tag_regions(self, prompts):
        out = []
        for name, (b, tags) in TAGS.items():
            bb = self.box(b, name == 'head')
            out.append((bb, prompts.get(tags, tags)))
        return out
