# clip masks: skin minus hand (per image), computed with the same figure_masks defline uses
import sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
W='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herright/work'
hand=(np.array(Image.open(f'{W}/hand_bare.png'))>0)|(np.array(Image.open(f'{W}/hand_clothed.png'))>0)
for kind in ['bare','clothed']:
    base=dl.load_rgb(f'{T}/fix14/herright/{kind}_v14.png')
    fm=dl.figure_masks(base)
    m=fm['skin']&~hand
    dl.save_mask(f'{W}/clip_skin_nohand_{kind}.png',m)
    print(kind,'skin',fm['skin'].sum(),'nohand',m.sum())
# fold clip: skin minus hand, plus the outline/rim pixels of the notch tip so the fold tucks into the outline
for kind in ['bare','clothed']:
    base=dl.load_rgb(f'{T}/fix14/herright/{kind}_v14.png')
    fm=dl.figure_masks(base)
    m=fm['skin']&~hand
    yy,xx=np.mgrid[0:base.shape[0],0:base.shape[1]]
    disc=((xx-697.0)**2+(yy-1297.5)**2)<=4.5**2
    m2=m|(fm['body']&disc&~fm['bg'])
    dl.save_mask(f'{W}/clip_fold_{kind}.png',m2)
    print(kind,'fold clip extra px',(m2&~m).sum())
