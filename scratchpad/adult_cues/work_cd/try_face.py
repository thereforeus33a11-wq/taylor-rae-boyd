import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, facecues as FC, blush, numpy as np, cv2
from PIL import Image
k=float(sys.argv[1]); lid=float(sys.argv[2]); chin=float(sys.argv[3]); flat=float(sys.argv[4]); jaw=float(sys.argv[5]); tag=sys.argv[6]
for v in ['front','hisleft']:
    can=C.load_canon(v); a=C.load(C.BASE+'/options/A/%s.png'%v)
    a,_=FC.lip_shine_off(a,v)
    for cfg in FC.EYES[v]:
        a=FC.eye_edit(a,cfg,k,lid,corner_dx=3.0 if 'corner' in cfg else 0.0)
    F=FC.front_field(chin,flat,jaw) if v=='front' else FC.hisleft_field(chin,4.0,jaw)
    w=np.clip(np.rint(F.apply(a)),0,255).astype(np.uint8)
    box=(700,320,980,540) if v=='front' else (640,300,840,540)
    z=3
    A=Image.fromarray(C.load(C.BASE+'/options/A/%s.png'%v)).crop(box); B=Image.fromarray(w).crop(box)
    W,H=A.size
    s=Image.new('RGB',(W*z*2+10,H*z),'white'); s.paste(A.resize((W*z,H*z),Image.LANCZOS),(0,0)); s.paste(B.resize((W*z,H*z),Image.LANCZOS),(W*z+10,0))
    C.save_any(s,C.BASE+'/work_cd/face_%s_%s.png'%(tag,v))
    print(v,'chin fwd', F.fwd(np.array([842.0 if v=='front' else 728.0]),np.array([507.0 if v=='front' else 505.0])), 'corner', F.fwd(np.array([794.0]),np.array([493.0])) if v=='hisleft' else '')
