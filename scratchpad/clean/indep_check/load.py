import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V=['E1_MA','E1_MB','E2_MA','E2_MB']
def fin(v): return np.asarray(Image.open(f'{S}/new_body/detail/mouth/final_{v}.png').convert('RGB')).astype(np.int16)
def m2(v): return np.asarray(Image.open(f'{S}/clean/master_2x/final_{v}_2x.png').convert('RGB')).astype(np.int16)
def m1(v): return np.asarray(Image.open(f'{S}/clean/master_1x/final_{v}_1x.png').convert('RGB')).astype(np.int16)
