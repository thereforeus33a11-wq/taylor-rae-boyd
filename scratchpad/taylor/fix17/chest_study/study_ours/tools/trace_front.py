import numpy as np, json, sys
from PIL import Image
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
def load(f): return np.array(Image.open(P+f).convert('RGB')).astype(float)
def luma(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def hem_trace(a, x0=630, x1=972, ylo=588, yhi=665):
    L=luma(a); out={}
    for x in range(x0,x1):
        col=a[ylo:yhi,x]; R,G,B=col[:,0],col[:,1],col[:,2]
        red=(R>140)&(G<95)&(B<95)
        idx=np.where(red)[0]
        if len(idx)<4: continue
        # longest run
        runs=np.split(idx, np.where(np.diff(idx)>1)[0]+1)
        run=max(runs,key=len)
        if len(run)<4: continue
        t,b=run[0]+ylo, run[-1]+ylo
        # outer ink edges: walk out while dark (luma<130)
        y=t-1
        while y>ylo-10 and L[y,x]<130: y-=1
        top_edge=y+1
        # subpixel: fraction of first pixel
        y=b+1
        while y<yhi+10 and L[y,x]<130: y+=1
        bot_edge=y-1
        out[x]=dict(red_top=int(t),red_bot=int(b),top=int(top_edge),bot=int(bot_edge))
    return out
def under_trace(a, hem, x0=630, x1=972, yhi=672, thr=120):
    L=luma(a); out={}
    for x in range(x0,x1):
        if x in hem: ys=hem[x]['bot']+2
        else: ys=595
        seg=L[ys:yhi,x]
        if len(seg)==0: continue
        i=int(np.argmin(seg)); 
        if seg[i]<thr: out[x]=dict(y=int(ys+i), L=round(float(seg[i]),1))
    return out
if __name__=='__main__':
    res={}
    for k,f in [('v14_clothed','fix14/front/clothed_v14.png'),('v16_clothed','fix16/chest/clothed_v16chest_shade0.png')]:
        a=load(f); h=hem_trace(a); u=under_trace(a,h)
        res[k]=dict(hem=h,under=u)
    json.dump(res,open(sys.argv[1],'w'))
    for k in res:
        h=res[k]['hem']; u=res[k]['under']
        print(k)
        for x in range(640,965,5):
            hs=h.get(x); us=u.get(x)
            print(x, (hs['top'],hs['bot'],hs['bot']-hs['top']+1) if hs else None, (us['y'],us['L']) if us else None)
