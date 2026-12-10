# lobes.py: stroke definitions for the two thick lobe hoops (#7 his left, #9 his right), traced on the canon.
import numpy as np
from pieces_hoops import default_gain
LOBE_L = dict(centre=(959.4, 429.5), strokes=[dict(
    pts=[(960.4, 409.8), (960.7, 413.5), (961.4, 417.0), (961.9, 421.0), (962.5, 425.0), (962.4, 429.0), (961.5, 432.6),
         (959.8, 435.6), (958.0, 437.6), (956.4, 437.6), (955.5, 435.6), (955.4, 432.6), (956.2, 429.8), (957.5, 427.4)],
    w=[3.7, 3.8, 3.95, 4.0, 4.0, 3.9, 3.7, 3.4, 3.2, 3.0, 2.7, 2.5, 2.4, 2.3],
    z=[0, 0, 0, 0, 0, 0, 0, 0, -0.3, -0.8, -1.4, -2.0, -2.6, -3.2],
    g=[1, 1, 1, 1, 1, 1, 1, 0.8, 0.5, 0.3, 0.2, 0.15, 0.1, 0.0],
    dark=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0.1, 0.2, 0.3, 0.4, 0.5], cut=(True, True))])
LOBE_R = dict(centre=(733.2, 447.5), strokes=[dict(
    pts=[(728.7, 431.0), (728.6, 436.5), (728.3, 440.0), (728.2, 444.0), (728.4, 448.0), (729.2, 451.6), (730.8, 454.6),
         (733.0, 456.2), (735.4, 456.0), (737.2, 454.0), (738.2, 451.0), (738.4, 448.0), (738.2, 443.5)],
    w=[3.1, 3.1, 3.1, 3.1, 3.1, 3.1, 3.05, 3.0, 2.95, 2.85, 2.7, 2.6, 2.6],
    z=[0, 0, 0, 0, 0, 0, 0, 0, -0.4, -0.9, -1.4, -1.8, -2.2],
    g=[1, 1, 1, 1, 1, 1, 0.9, 0.55, 0.85, 0.3, 0.15, 0.1, 0.0],
    dark=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0.1, 0.2, 0.3, 0.35], cut=(True, True))])
def lobe_gain(centre):
    def f(X, Y):
        phi = np.degrees(np.arctan2(Y - centre[1], X - centre[0]))
        return default_gain(phi, dash_at=62, dash_w=12, low=0.0)
    return f

def dash_gain(centre, dash_at=62, dash_w=11):
    def f(X, Y):
        phi = np.degrees(np.arctan2(Y - centre[1], X - centre[0]))
        d = np.abs((phi - dash_at + 180) % 360 - 180)
        return np.ones_like(X)
    return f

# #6 mid-helix hoop, edge-on: a slightly curved bar from inside the rim (upper-left, where it goes through) out past the edge
MID = dict(centre=(990.0, 396.0), strokes=[dict(
    pts=[(989.6, 381.9), (992.6, 384.2), (995.8, 386.9), (998.9, 389.7), (1001.5, 392.3)],
    w=[3.2, 3.35, 3.5, 3.7, 3.9], z=[0, 0.3, 0.6, 0.9, 1.2], g=[0.45, 0.75, 0.7, 0.55, 0.3],
    dark=[0.6, 0.35, 0.3, 0.3, 0.35], cut=(False, False))])
