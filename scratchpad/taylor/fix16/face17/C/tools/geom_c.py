"""geom_c.py - candidate C design geometry (target frame = r1 after the s1 dome trim; axis x 799.6).

Measured on the originals (7570699c, 33a7fbe2 middle panel), scaled to IOD 108 by the brow-to-iris distance:
crown ~94 (cap above the visor ~0.43 IOD), visor top 140 and bottom 216 at the axis (0.70 IOD tall, 10-15 px
above the brow tops 228-231), visor width 232 px (2.15 IOD, ~0.76 of the hair width at that level),
top edge arched (ends ~36 px lower), bottom edge nearly flat (ends 6 px lower), rounded end caps.
"""
import numpy as np
import cl

AX = 799.6


def mirror(P):
    P = np.asarray(P, float).copy()
    P[:, 0] = 2 * AX - P[:, 0]
    return P

VHW = 122.0                 # visor half width (0.80 of the hair half-width at that level)
VTOP, VBOT = 140.0, 216.0   # at the axis
VTOP_DROP, VBOT_DROP = 36.0, 6.0


def vis_top(x):
    u = np.abs((np.asarray(x, float) - AX) / VHW)
    # one continuous arch (originals: the band top is a smooth arc, ends ~36 px lower)
    return VTOP + 40.0 * u ** 1.8


UTOP = 0.88   # top edge ends here; the end caps slant down-outward to the bottom tips (band wraps the head)
UBOT = 1.02


def x_end(y, side=1):
    """x of the slanted end cap at height y (side +1 image-right, -1 image-left)."""
    y0 = vis_top(AX + UTOP * VHW) + 3.0
    y1 = vis_bot(AX + UBOT * VHW) - 1.0
    t = np.clip((np.asarray(y, float) - y0) / (y1 - y0), 0, 1)
    u = UTOP + 0.035 + (UBOT - UTOP - 0.035) * t ** 0.8
    return AX + side * u * VHW


def vis_bot(x):
    u = np.abs((np.asarray(x, float) - AX) / VHW)
    r = np.clip((u - 0.90) / 0.10, 0, 1)
    return VBOT + 9.0 * u ** 2.2 - 3.0 * r ** 2


def visor_outline():
    """closed outline: top edge left -> right, slanted right end cap, bottom edge right -> left, left cap."""
    us = np.linspace(-UTOP, UTOP, 37)
    top = np.stack([AX + us * VHW, vis_top(AX + us * VHW)], 1)
    yt = vis_top(AX + UTOP * VHW)
    yb = vis_bot(AX + UBOT * VHW)
    ys = np.array([yt + 3.0, yt + 0.3 * (yb - yt), yt + 0.62 * (yb - yt), yb - 3.5])
    capR = np.stack([x_end(ys, 1), ys], 1)
    capR[0, 0] -= 1.2     # rounded top corner
    capR = np.vstack([capR, [[AX + (UBOT - 0.012) * VHW, yb - 0.3]]])
    ub = np.linspace(UBOT - 0.04, -(UBOT - 0.04), 45)
    bot = np.stack([AX + ub * VHW, vis_bot(AX + ub * VHW)], 1)
    capL = mirror(capR[::-1])
    P = np.vstack([top, capR, bot, capL])
    return cl.catmull(P, step=0.5, closed=True)


def crease():
    us = np.linspace(-0.97, 0.97, 21)
    x = AX + us * VHW
    y = vis_bot(x) - 21.0 - 3.0 * (1 - us ** 2)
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
