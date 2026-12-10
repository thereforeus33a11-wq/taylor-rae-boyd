import numpy as np, cv2, sys
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def load(v):
    f=cv2.imread(f'{S}/new_body/detail/mouth/final_{v}.png')
    m2=cv2.imread(f'{S}/clean/master_2x/final_{v}_2x.png')
    m1=cv2.imread(f'{S}/clean/master_1x/final_{v}_1x.png')
    return f,m1,m2
def crop(v,x0,y0,x1,y1,z,out,mode='fm2'):
    # coords at 1x; z = display zoom relative to 1x
    f,m1,m2=load(v)
    a=f[y0:y1,x0:x1]; b=m2[2*y0:2*y1,2*x0:2*x1]; c=m1[y0:y1,x0:x1]
    W=(x1-x0)*z; H=(y1-y0)*z
    A=cv2.resize(a,(W,H),interpolation=cv2.INTER_NEAREST)
    B=cv2.resize(b,(W,H),interpolation=cv2.INTER_NEAREST if z>=2 else cv2.INTER_AREA)
    C=cv2.resize(c,(W,H),interpolation=cv2.INTER_NEAREST)
    sep=np.full((H,6,3),255,np.uint8); sep[:,:,1]=0
    parts=[A,sep,B] if mode=='fm2' else [A,sep,C,sep,B]
    cv2.imwrite(out,np.hstack(parts))
if __name__=='__main__':
    a=sys.argv
    crop(a[1],*map(int,a[2:7]),a[7],a[8] if len(a)>8 else 'fm2')
