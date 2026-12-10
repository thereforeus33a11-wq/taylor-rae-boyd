import numpy as np
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
def L(p): return np.asarray(Image.open(D+p).convert('RGB')).astype(np.int16)
T5=L('tall5/T5.png'); A3=L('detail/v3/cand_A3.png')
T7a=L('detail/v3/T7_E1.png'); T7b=L('detail/v3/T7_E2.png')
T8a=L('detail/v4/T8_E1.png'); T8b=L('detail/v4/T8_E2.png')
from skimage.color import rgb2lab
def lab(x): return rgb2lab(x.astype(np.uint8))
