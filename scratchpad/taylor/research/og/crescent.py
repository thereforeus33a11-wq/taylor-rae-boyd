import sys, glob, numpy as np
from PIL import Image, ImageFilter
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def run(src,x0,y0,x1,y1,cols,med=9,thr=0.235,direction='down'):
    im=Image.open(glob.glob(U+src+'*')[0]).convert('RGB').crop((x0,y0,x1,y1))
    raw=np.asarray(im).astype(float)
    m=np.asarray(im.filter(ImageFilter.MedianFilter(med))).astype(float)
    r,g,b=m[...,0],m[...,1],m[...,2]; L=0.2126*r+0.7152*g+0.0722*b
    red=(r-g)/np.maximum(r,1)
    skin=(r>g+15)&(g>b+10)&(L>90)&(r>150)
    res=[]
    for cx in cols:
        c=cx-x0
        col_red=red[:,c]; col_skin=skin[:,c]; col_L=L[:,c]
        # hem = first skin pixel after a run of non-skin from top
        ys=np.where(col_skin)[0]
        if len(ys)==0: continue
        top=ys[0]
        # pale run
        k=top
        while k<len(col_red)-1 and col_skin[k] and col_red[k]<thr: k+=1
        pale_end=k
        # edge width 10-90 on red across boundary
        a=col_red[max(top,pale_end-20):max(top+1,pale_end-6)]
        bb=col_red[pale_end+6:pale_end+20]
        if len(a)==0 or len(bb)==0: continue
        ra,rb=np.median(a),np.median(bb)
        seg=col_red[max(top,pale_end-20):pale_end+20]
        def cross(th):
            for i in range(len(seg)-1):
                if (seg[i]-th)*(seg[i+1]-th)<=0 and seg[i]!=seg[i+1]: return i+(th-seg[i])/(seg[i+1]-seg[i])
        c1,c2=cross(ra+0.1*(rb-ra)),cross(ra+0.9*(rb-ra))
        w=None if c1 is None or c2 is None else abs(c2-c1)
        pale_rgb=np.median(raw[top+3:max(top+4,pale_end-3),c],axis=0)
        tan_rgb=np.median(raw[pale_end+6:pale_end+30,c],axis=0)
        res.append((cx,y0+top,y0+pale_end,pale_end-top,w,'#%02X%02X%02X'%tuple(pale_rgb.astype(int)),'#%02X%02X%02X'%tuple(tan_rgb.astype(int)),round(ra,3),round(rb,3)))
    for r_ in res: print(r_)
    return res
if __name__=='__main__':
    src=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); cols=list(map(int,sys.argv[6].split(',')))
    med=int(sys.argv[7]) if len(sys.argv)>7 else 9; thr=float(sys.argv[8]) if len(sys.argv)>8 else 0.235
    print('x, hem_y, paleend_y, height_px(vertical), edge10-90(px), pale, tan, red_pale, red_tan')
    run(src,x0,y0,x1,y1,cols,med,thr)
