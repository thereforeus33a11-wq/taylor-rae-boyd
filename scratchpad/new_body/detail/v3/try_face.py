import sys; sys.path.insert(0, '.')
from common import *
from s_face import face_stage
OUT, fa, info = face_stage(A)
print(len(info), 'dots; sizes', np.percentile([i[2] for i in info], [0, 25, 50, 75, 100]).round(2))
save(OUT, 'work/face_try.png')
