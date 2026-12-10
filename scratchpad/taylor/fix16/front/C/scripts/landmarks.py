"""Landmarks of the C result, computed from the construction (the same
transforms that placed each feature, applied to v14's hand-checked landmark
points), then checked by eye on straight.py's --overlay picture.
Writes C/landmarks_bare.json and C/landmarks_clothed.json (same face)."""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
import geom
from s3_features import T_EYE, T_BROW, T_NOSE, T_MOUTH

v14 = json.load(open(os.path.join(FRONT, 'measure', 'v14_landmarks.json')))


def tf(M, p):
    return [round(float(v), 2) for v in (M @ np.array([p[0], p[1], 1.0]))]


def mir(p):
    return [round(1600 - p[0], 2), p[1]]


ix, iy = T_EYE['iris_src']
ix += T_EYE['iris_shift']
dx, dy = T_EYE['iris_dst']
ME = rot_about(ix, iy, T_EYE['deg'], dx - ix, dy - iy)
eR = v14['eye_R']
# lid edges above / below the (moved) iris centre, in the source frame
top_src = [ix, 255.7]
bot_src = [ix, 277.6]
eye_R = dict(in_=tf(ME, eR['in']), out=tf(ME, eR['out']), top=tf(ME, top_src), bot=tf(ME, bot_src),
             wing=tf(ME, eR['wing']))
eye_R = {('in' if k == 'in_' else k): v for k, v in eye_R.items()}
eye_L = {k: mir(v) for k, v in eye_R.items()}
iris_R = dict(c=[dx, dy], w=28.0, h=20.0)
iris_L = dict(c=mir([dx, dy]), w=28.0, h=20.0)
sx, sy = T_BROW['src_c']; bx, by = T_BROW['dst_c']
MB = rot_about(sx, sy, T_BROW['deg'], bx - sx, by - sy)
brow_R = dict(**{'in': tf(MB, [812.0, 233.5]), 'out': tf(MB, [888.5, 227.5])})
brow_L = {k: mir(v) for k, v in brow_R.items()}
tx, ty = T_NOSE
nose = dict(tip=[v14['nose']['tip'][0] + tx, v14['nose']['tip'][1] + ty],
            dash=[v14['nose']['dash'][0] + tx, v14['nose']['dash'][1] + ty])
sx, sy = T_MOUTH['src_c']; mx, my = T_MOUTH['dst_c']
MM = rot_about(sx, sy, T_MOUTH['deg'], mx - sx, my - sy)
mouth = dict(L=tf(MM, v14['mouth']['L']), R=tf(MM, v14['mouth']['R']))
ys = list(np.arange(290, 404.1, 4.0)) + [405.0]
face_L = [[round(float(AXIS - geom.half(y)), 2), float(y)] for y in ys] + [[AXIS, geom.CHIN_Y]]
face_R = [[round(float(AXIS + geom.half(y)), 2), float(y)] for y in ys] + [[AXIS, geom.CHIN_Y]]
lm = dict(
    image='fix16/front/C/{clothed,bare}_v16face.png (same face in both)',
    notes='Computed from the construction: each v14 landmark (measure/v14_landmarks.json) moved by the '
          'transform that placed its feature (eye: iris and sclera moved 3 px inward inside the opening, '
          'then rotated +4.99 deg and placed; L eye = mirror about x 800; brows: R brow rotated +3 deg and '
          'placed, L = mirror; nose +10,-1 px; mouth rotated +6.7 deg and centred). Face outline = the new '
          'fitted outline (target half-widths). The L eye inner corner is under the hair lock (it is the '
          'mirror of the visible R inner corner). Checked on the straight.py overlay.',
    axis_x=AXIS, iris_L=iris_L, iris_R=iris_R, eye_L=eye_L, eye_R=eye_R, brow_L=brow_L, brow_R=brow_R,
    nose=nose, mouth=mouth, chin=[AXIS, geom.CHIN_Y], face_L=face_L, face_R=face_R,
    neck_L=[[756.5, 424], [756.5, 452]], neck_R=[[843.5, 424], [843.5, 452]], notch=[800.0, 482.5],
    occluded=['eye_L.in (under the hair lock; mirror of eye_R.in)', 'face_L rows ~350-366 (under the lock)'])
if __name__ == '__main__':
    for nm in ('bare', 'clothed'):
        json.dump(lm, open(os.path.join(C, 'landmarks_%s.json' % nm), 'w'), indent=1)
    print(json.dumps({k: lm[k] for k in ('iris_L', 'iris_R', 'eye_L', 'eye_R', 'brow_L', 'brow_R', 'nose', 'mouth', 'chin')}, indent=0))
