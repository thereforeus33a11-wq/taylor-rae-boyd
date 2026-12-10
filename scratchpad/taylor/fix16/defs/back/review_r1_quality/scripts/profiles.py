import sys, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for kind in ['bare','clothed']:
    base=dl.load_rgb(f'{T}/fix14/back/{kind}_v14.png')
    pre=f'{T}/fix16/defs/back/out/back_{kind}_defs'
    comp=dl.load_rgb(pre+'_composite.png')
    ink=np.array(Image.open(pre+'_ink.png').convert('RGBA'))
    inkA=ink[...,3]/255.
    fm=dl.figure_masks(base)
    prot=dl.protect_masks(base.shape,'back')
    Lb=dl.luma(base.astype(float)); Lc=dl.luma(comp.astype(float))
    Db=dl.darkness(Lb,9); Dc=dl.darkness(Lc,9)
    new_zone=cv2.dilate((inkA>=0.25).astype(np.uint8),np.ones((3,3),np.uint8))>0
    old_lines=cv2.dilate((Db>25).astype(np.uint8),np.ones((5,5),np.uint8))>0
    stronger=cv2.dilate(((Dc-Db)>8).astype(np.uint8),np.ones((3,3),np.uint8))>0
    new_reg=new_zone&(~old_lines|stronger)&(cv2.erode(fm['body'].astype(np.uint8),np.ones((5,5),np.uint8))>0)
    for m in prot.values(): new_reg&=~m
    m,pts,cand=dl.measure_region(comp,new_reg,L=Lc,D=Dc,min_len=6)
    print('==',kind,'n pts',len(pts), 'ok', m['ok'].sum())
    # pts are (y,x)? check
    ys,xs=np.nonzero(new_reg); print('new_reg bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    for i in np.argsort(pts[:,0] if pts.shape[1]==2 else pts[:,0]):
        if not m['ok'][i]: continue
        print(pts[i].tolist(), 'Lc %.0f bg %.0f/%.0f ew %.2f/%.2f fwhm %.2f'%(m['Lc'][i],m['bgl'][i],m['bgr'][i],m['ewl'][i],m['ewr'][i],m['fwhm'][i]))
    # Also invalid count by area
    bad=~m['ok']
    print('invalid pts sample', pts[bad][:40].tolist())
