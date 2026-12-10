import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def load():
    return np.asarray(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/test/T0.png').convert('RGB')).astype(np.float32)
def masks(a, thr=45):
    g=a.mean(2)
    dark=g<thr
    lab,n=ndi.label(dark)
    bg=lab==lab[0,0]
    # also include other border-touching dark comps
    border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(border))
    fig=~bg
    fig=ndi.binary_fill_holes(fig)
    return g,bg,fig
