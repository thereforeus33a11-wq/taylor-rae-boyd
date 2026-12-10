import numpy as np
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/'
for name in ['clothed_front.png','clothed_hisleft.png']:
    a=np.asarray(Image.open(T+name).convert('RGB')).astype(np.int32)
    H,W,_=a.shape
    # background estimate from border
    border=np.concatenate([a[:20].reshape(-1,3),a[:,:20].reshape(-1,3),a[:,-20:].reshape(-1,3)])
    bg=np.median(border,axis=0)
    d=np.sqrt(((a-bg)**2).sum(-1))
    print(name,'bg',bg,'border d p99',np.percentile(np.sqrt(((border-bg)**2).sum(-1)),99.5))
    m=d>28
    rows=np.where(m.sum(1)>3)[0]; cols=np.where(m.sum(0)>3)[0]
    print(' fig rows',rows.min(),rows.max(),' cols',cols.min(),cols.max())
    np.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/measure/mask_'+name.split('.')[0]+'.npy',m)
    # width profile every 10 rows in head/shoulder region
    for y in range(60,1000,10):
        xs=np.where(m[y])[0]
        if len(xs)==0: print(y,'-'); continue
        # contiguous runs
        runs=[];s=xs[0];p=xs[0]
        for x in xs[1:]:
            if x!=p+1:
                runs.append((s,p));s=x
            p=x
        runs.append((s,p))
        runs=[r for r in runs if r[1]-r[0]>3]
        print(y, xs.min(), xs.max(), xs.max()-xs.min()+1, runs[:6])
