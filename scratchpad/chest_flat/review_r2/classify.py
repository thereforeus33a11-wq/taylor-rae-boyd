import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
for v in ['front','hisleft','hisright']:
    A=np.asarray(Image.open(O+f'clothed_{v}.png').convert('RGB')).astype(int)
    B=np.asarray(Image.open(F+f'clothed_{v}.png').convert('RGB')).astype(int)
    d=np.abs(A-B).max(2)>8
    def cls(X):
        r,g,b=X[...,0],X[...,1],X[...,2]; l=(r*299+g*587+b*114)/1000
        bg=(l>140)&(np.abs(r-b)<14)&(np.abs(r-g)<14)
        red=(r>100)&(r-g>60)&(r-b>50)&(l<140)   # red hair strand
        skin=(r-b>25)&(l>90)&~red
        dark=l<70
        return dict(bg=bg,red=red,skin=skin,dark=dark)
    ca=cls(A); cb=cls(B)
    print(v,'changed>8:',d.sum())
    for k in ca:
        m=d&ca[k]
        ys,xs=np.nonzero(m)
        box=(xs.min(),ys.min(),xs.max(),ys.max()) if len(ys) else None
        print(f'  orig {k}: {m.sum()} box {box}')
    for k in cb:
        m=d&cb[k]
        ys,xs=np.nonzero(m)
        box=(xs.min(),ys.min(),xs.max(),ys.max()) if len(ys) else None
        print(f'  new  {k}: {m.sum()} box {box}')
    # skin->skin changes (skin moved)
    m=d&ca['skin']&cb['skin']; ys,xs=np.nonzero(m)
    print('  skin->skin',m.sum(), (xs.min(),ys.min(),xs.max(),ys.max()) if len(ys) else None)
    m=d&ca['red']; 
    # also any red in orig in box region
