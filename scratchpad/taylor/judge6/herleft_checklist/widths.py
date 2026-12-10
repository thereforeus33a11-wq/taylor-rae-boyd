from PIL import Image
import numpy as np
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
cfg={ # file, crown, chin, ground, xrange for leg
 'front':('/home/user/kyoko-agent/taylor/front_v6.png',82,405,2412,(480,830)),
 's0':(D+'herleft__seedream-v5-5-edit__0.png',98,415,2405,(600,1150)),
 's1':(D+'herleft__seedream-v5-5-edit__1.png',88,413,2455,(600,1150)),
 's10':(D+'herleft__seedream-v5-5-edit__10.png',95,413,2400,(600,1150)),
 'q0':(D+'herleft__qwen-image-3-edit__0.png',78,326,1975,(430,950)),
}
for k,(f,cr,ch,gr,(xa,xb)) in cfg.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=a[5:40,5:40].reshape(-1,3).mean(0)
    m=np.abs(a-bg).sum(2)>45
    H=gr-cr; HH=ch-cr
    out=[]
    for frac in [0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.94]:
        y=int(cr+frac*H)
        row=m[y,xa:xb]
        xs=np.where(row)[0]
        if len(xs)==0: out.append((frac,None)); continue
        # longest run with gaps<=6
        runs=[];s=xs[0];p=xs[0]
        for x in xs[1:]:
            if x-p>8: runs.append((s,p)); s=x
            p=x
        runs.append((s,p))
        r=max(runs,key=lambda r:r[1]-r[0])
        out.append((frac,round((r[1]-r[0])/HH,2),r[0]+xa,r[1]+xa))
    print(k,'H/HH=%.2f'%(H/HH),out)
