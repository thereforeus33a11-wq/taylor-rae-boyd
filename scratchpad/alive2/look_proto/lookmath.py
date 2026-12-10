"""Look-state maths for Taylor's 2D rig: hair root growth + dye fade, nail recolour. Pure functions, no I/O.
Shared by look_proto.py (prototype renders) and meant as the reference the JS port (js/appearance.js) is tested against.
All coordinates are rig body.jpg pixels (1664 x 2496; image-left = his right)."""
import numpy as np

# --- scale (HIM_DETAILS proportions: crown y~204, head ~297 px, ~7.2 heads barefoot = 5'2" = 1575 mm) -------------
PX_PER_MM = 2138.0 / 1575.0          # 1.357 px per mm in body.jpg pixels
GROWTH_MM_PER_DAY = 0.4              # AY decision
def root_px(days):
    return max(0.0, days) * GROWTH_MM_PER_DAY * PX_PER_MM

# --- colours ---------------------------------------------------------------------------------------------------------
def hx(s):
    s = s.lstrip('#'); return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)

# natural brown = his brows (measured on the canon front: median #1F1010 of 450 dark px in his left brow; HIM_DETAILS
# gives #1F1110; darkest core #140202). A hair mass needs a ramp: deep / base (brow) / lit (his right brow fragment,
# seen through the fringe, #2B1718) / gloss (HIM_DETAILS' brown tips #583330).
NATURAL_RAMP = [(0.00, hx('#140202')), (0.45, hx('#1F1010')), (0.80, hx('#2B1718')), (1.00, hx('#583330'))]

def ramp(t, stops):
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,))
    for (t0, c0), (t1, c1) in zip(stops[:-1], stops[1:]):
        m = (t >= t0) & (t <= t1)
        f = ((t[m] - t0) / max(1e-6, t1 - t0))[:, None]
        out[m] = c0 * (1 - f) + c1 * f
    return out

# --- sRGB <-> Lab (D65), vectorised -----------------------------------------------------------------------------------
def _lin(c):
    c = c / 255.0; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def _gam(c):
    c = np.clip(c, 0, 1); return 255.0 * np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
_M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
_W = np.array([0.95047, 1.0, 1.08883])
def rgb2lab(rgb):
    xyz = _lin(rgb) @ _M.T / _W
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def lab2rgb(lab):
    fy = (lab[..., 0] + 16) / 116; fx = fy + lab[..., 1] / 500; fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f ** 3 > 216 / 24389, f ** 3, (116 * f - 16) / (24389 / 27)) * _W
    return _gam(xyz @ np.linalg.inv(_M).T)

# --- dye fade (deterministic; a function of days since that zone was last dyed, never random) ------------------------
# Typical salon timelines for hair washed a few times a week; estimates, tunable in one table.
FADE = {
    # Rev 2 (fidelity S5): AY says the dye fades SLOWLY, and the user asked only for roots and the hair going brown, so
    # these are deliberately slow (half-life = tau x ln 2). They are an open question for the user (DESIGN_look G).
    # white = bleached + pink-cast toner. Bleach is permanent; the toner washes out (half-life 60 d), then it warms
    # slowly toward straw (half-life 180 d). It never goes back to brown by fading: only regrowth is brown.
    'white':   {'toner_tau': 86.6, 'brass_tau': 259.7},
    # black = permanent dye over his own dark brown: drifts toward his natural brown (half-life 240 d, mix capped 85%)
    'black':   {'tau': 346.3},
    # crimson = semi-permanent red over bleach: washes toward a dusty rose-copper (half-life 75 d)
    'crimson': {'tau': 108.2},
}

def fade_white(rgb, days):
    lab = rgb2lab(rgb); T = np.exp(-days / FADE['white']['toner_tau']); B = 1 - np.exp(-days / FADE['white']['brass_tau'])
    w = np.clip((lab[..., 0] - 35) / 40, 0, 1)            # outlines and deep shade keep their colour
    a = lab[..., 1] * (T + (1 - T) * 0.25)
    b = lab[..., 2] + (1 - T) * 3.0 + B * 4.0
    out = lab.copy(); out[..., 1] = lab[..., 1] * (1 - w) + a * w; out[..., 2] = lab[..., 2] * (1 - w) + b * w
    return lab2rgb(out)

def fade_black(rgb, days, shade_t):
    F = 1 - np.exp(-days / FADE['black']['tau'])
    target = ramp(np.clip(shade_t * 0.9 + 0.12, 0, 1), NATURAL_RAMP)   # a faded black reads as his own dark brown
    return rgb * (1 - 0.85 * F)[..., None] + target * (0.85 * F)[..., None]

def fade_crimson(rgb, days):
    F = 1 - np.exp(-days / FADE['crimson']['tau'])
    lab = rgb2lab(rgb); out = lab.copy()
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(a, b); h = np.arctan2(b, a)
    h2 = h + np.deg2rad(14) * F                            # toward copper
    C2 = C * (1 - 0.55 * F)
    out[..., 0] = L + 22 * F
    out[..., 1] = C2 * np.cos(h2); out[..., 2] = C2 * np.sin(h2)
    return lab2rgb(out)

def shade_t_white(rgb):
    """0 = outline/deep shade, 1 = brightest highlight, from the white zone's own luminance range."""
    L = rgb.mean(-1); return np.clip((L - 110) / (243 - 110), 0, 1)

def root_color(rgb, zone):
    """What a dyed pixel looks like in his natural brown, keeping its cel shading."""
    L = rgb.mean(-1)
    if zone == 'white':   t = shade_t_white(rgb)
    elif zone == 'black': t = np.clip((L - 8) / 140, 0, 1) * 0.9 + 0.35     # flat black: gloss lines -> brown gloss
    else:                 t = np.clip((L - 30) / 70, 0, 1) * 0.8 + 0.15      # crimson's own light range
    return ramp(np.clip(t, 0, 1), NATURAL_RAMP)

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

# --- nails -------------------------------------------------------------------------------------------------------------
def nail_recolor(rgb, alpha, color_hex, finish='gloss'):
    """Paint a near-black glossy nail another colour: body -> colour, gloss tick -> a light tint of it, a 1 px dark
    rim kept from the original line art (the caller passes an eroded interior weight in alpha)."""
    c = hx(color_hex)
    L = rgb.mean(-1)
    t = np.clip((L - 30) / 150, 0, 1)                      # 0 = nail body, 1 = gloss highlight
    if finish == 'matte': t = t * 0.25
    body = c * (0.82 + 0.18 * (1 - t))[..., None]
    hl = c * 0.35 + np.array([245, 240, 240.0]) * 0.65
    new = body * (1 - t[..., None]) + hl * t[..., None]
    return rgb * (1 - alpha[..., None]) + new * alpha[..., None]
