import sys, numpy as np, subprocess
from PIL import Image
V="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/bare_v14.png"
src=np.array(Image.open('tmp_seam_bare.png').convert('RGB')).astype(float)
ink=np.array([20.,11.,14.]); bg=np.array([201.,201.,202.])
trials={
 'A':[(993,567,'o',0.55)],
 'B':[(993,567,'o',0.55),(995,568,'o',0.25)],
 'C':[(988,568,'i',0.6),(987,567,'i',0.75)],
 'D':[(993,567,'o',0.55),(988,568,'i',0.6)],
}
for name,mods in trials.items():
    im=src.copy()
    for x,y,side,a in mods:
        if side=='o': im[y,x]=bg*(1-a)+ink*a
        else:
            sk=im[y,x-2]; im[y,x]=sk*(1-a)+ink*a if False else im[y,x]*0+ (sk*(a)+ink*(1-a))
    Image.fromarray(np.clip(np.rint(im),0,255).astype(np.uint8)).save('tmp_ct_%s.png'%name)
    out=subprocess.run(['python3','winlist.py',V,'tmp_ct_%s.png'%name,'991','570','25'],capture_output=True,text=True).stdout
    print(name, out)
