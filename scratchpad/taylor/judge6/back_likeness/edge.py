import numpy as np
from PIL import Image
P = {'front':'/home/user/kyoko-agent/taylor/front_v6.png',
 's0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__0.png',
 's1':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__1.png',
 's10':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__10.png',
 'q0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__qwen-image-3-edit__0.png'}
L = {'front':(107,2415),'s0':(111,2437),'s1':(122,2407),'s10':(98,2428),'q0':(96,1963)}
# measure inner width between dark outline pixels (lum<80) for each leg at fractions
for k,f in P.items():
    im = np.asarray(Image.open(f).convert('L')).astype(int)
    m = np.load(k+'_mask.npy')
    c,s = L[k]; H=s-c
    out=[]
    for fr in [0.50,0.55,0.60,0.65,0.70,0.76,0.80,0.89]:
        y=int(c+fr*H)
        row=im[y]; mr=m[y]
        # leg runs
        dif=np.diff(np.concatenate([[0],mr.astype(int),[0]])); st=np.where(dif==1)[0]; en=np.where(dif==-1)[0]
        rs=[(a,b) for a,b in zip(st,en) if b-a>40]
        ws=[]
        for a,b in rs:
            dark=np.where(row[a:b]<90)[0]
            if len(dark)>1: ws.append(int(dark[-1]-dark[0]))
        out.append((fr,[b-a for a,b in rs],ws))
    print(k,H)
    for o in out: print('  ',o[0],'mask',o[1],'ink',o[2],'ink/H',[round(w/H,4) for w in o[2]])
