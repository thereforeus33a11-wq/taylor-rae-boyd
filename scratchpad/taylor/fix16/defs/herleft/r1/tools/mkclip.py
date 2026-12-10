"""Clip masks for herleft shade items (fix round 1, defect 10 + hand):
clip/shade_{kind}.png = skin mask (deflib.figure_masks, the one defline uses)
                        minus rim-coloured pixels (R-B < 35 and mean > 140, the blue-grey rim band and its
                        transition pixels) dilated by 1 px, minus the hand/glove mask dilated by 4 px.
clip/line_{kind}.png  = skin minus hand dilated by 4 px (for lines near the hand)."""
import sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
hand=np.array(Image.open(H+'/clip/hand_both_dil4.png'))>0
for kind in ['bare','clothed']:
    base=dl.load_rgb(f'{T}/fix14/herleft/{kind}_v14.png')
    fm=dl.figure_masks(base)
    b=base.astype(int)
    rim=((b[...,0]-b[...,2])<35)&(b.mean(-1)>140)
    rimd=cv2.dilate(rim.astype(np.uint8),np.ones((3,3),np.uint8))>0
    shade=fm['skin']&~rimd&~hand
    line=fm['skin']&~hand
    dl.save_mask(f'{H}/clip/shade_{kind}.png',shade)
    dl.save_mask(f'{H}/clip/line_{kind}.png',line)
    print(kind,'skin',int(fm['skin'].sum()),'skin&rim(dil1)',int((fm['skin']&rimd).sum()),'hand',int((fm['skin']&hand).sum()),'shade',int(shade.sum()))
    # check at the reviewer's pixels
    for (x,y) in [(964,1304),(965,1304),(963,1306),(960,1300),(955,1300)]:
        print('   ',(x,y),tuple(b[y,x]),'skin',bool(fm['skin'][y,x]),'shade-clip',bool(shade[y,x]))
