import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, facecues as FC, numpy as np
from PIL import Image
v=sys.argv[1]; i=int(sys.argv[2]); k=float(sys.argv[3]); lid=float(sys.argv[4]); cd=float(sys.argv[5]); z=int(sys.argv[6])
a=C.load(C.BASE+'/options/A/%s.png'%v); cfg=FC.EYES[v][i]
b=FC.eye_edit(a,cfg,k,lid,corner_dx=cd)
box=cfg['box']; A=Image.fromarray(a).crop(box); B=Image.fromarray(b).crop(box); W,H=A.size
s=Image.new('RGB',(W*z*2+10,H*z),'white'); s.paste(A.resize((W*z,H*z),Image.NEAREST),(0,0)); s.paste(B.resize((W*z,H*z),Image.NEAREST),(W*z+10,0))
C.save_any(s,C.BASE+'/work_cd/eye_%s_%d.png'%(v,i))
