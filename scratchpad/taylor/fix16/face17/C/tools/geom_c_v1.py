"""geom_c.py - candidate C design geometry (target frame = r1 after the s1 dome trim; axis x 799.6).

Measured on the originals (7570699c, 33a7fbe2 middle panel), scaled to IOD 108 by the brow-to-iris distance:
crown ~94 (cap above the visor ~0.43 IOD), visor top 140 and bottom 216 at the axis (0.70 IOD tall, 10-15 px
above the brow tops 228-231), visor width 232 px (2.15 IOD, ~0.76 of the hair width at that level),
top edge arched (ends ~36 px lower), bottom edge nearly flat (ends 6 px lower), rounded end caps.
"""
import numpy as np
import cl

AX = 799.6
VHW = 122.0                 # visor half width (0.80 of the hair half-width at that level)
VTOP, VBOT = 140.0, 216.0   # at the axis
VTOP_DROP, VBOT_DROP = 36.0, 6.0


def vis_top(x):
    u = np.abs((np.asarray(x, float) - AX) / VHW)
    # arched top; the corners round off over the outer 15 % (rounded band ends, not a slab)
    r = np.clip((u - 0.88) / 0.12, 0, 1)
    return VTOP + 42.0 * u ** 2.0 + 5.0 * r ** 2.0


def vis_bot(x):
    u = np.abs((np.asarray(x, float) - AX) / VHW)
    r = np.clip((u - 0.90) / 0.10, 0, 1)
    return VBOT + 9.0 * u ** 2.2 - 3.0 * r ** 2


def visor_outline():
    """closed outline: top edge left -> right, right end cap, bottom edge right -> left, left end cap."""
    us = np.linspace(-0.985, 0.985, 41)
    top = np.stack([AX + us * VHW, vis_top(AX + us * VHW)], 1)
    xr = AX + VHW
    capR = np.array([[xr + 1.6, vis_top(xr) + 6], [xr + 2.8, vis_top(xr) + 18], [xr + 2.6, vis_bot(xr) - 8],
                     [xr + 0.8, vis_bot(xr) - 1.5]])
    bot = np.stack([AX - us * VHW, vis_bot(AX - us * VHW)], 1)
    capL = np.array([[2 * AX - p[0], p[1]] for p in capR[::-1]])
    P = np.vstack([top, capR, bot, capL])
    return cl.catmull(P, step=0.5, closed=True)


def crease():
    us = np.linspace(-0.93, 0.93, 21)
    x = AX + us * VHW
    y = vis_bot(x) - 22.0 - 2.0 * (1 - np.abs(us)) ** 2
    return cl.catmull(np.stack([x, y], 1), step=0.5)


# ---- brows (square-on: image-left = mirror of image-right about AX)
BROW_R = np.array([[827.0, 236.0], [840.0, 231.0], [856.0, 228.6], [872.0, 229.4], [886.0, 232.6], [897.5, 238.5]])


def brow_R():
    return cl.catmull(BROW_R, step=0.25)


def brow_L():
    P = BROW_R.copy()
    P[:, 0] = 2 * AX - P[:, 0]
    return cl.catmull(P, step=0.25)


def mirror(P):
    P = np.asarray(P, float).copy()
    P[:, 0] = 2 * AX - P[:, 0]
    return P
