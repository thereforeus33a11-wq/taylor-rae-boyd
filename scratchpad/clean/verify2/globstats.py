import numpy as np, cv2
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V=['E1_MA','E1_MB','E2_MA','E2_MB']
for v in V:
    f=cv2.imread(f'{S}/new_body/detail/mouth/final_{v}.png').astype(np.float32)
    m2=cv2.imread(f'{S}/clean/master_2x/final_{v}_2x.png')
    m1=cv2.imread(f'{S}/clean/master_1x/final_{v}_1x.png').astype(np.float32)
    d2=cv2.resize(m2,(1936,2903),interpolation=cv2.INTER_AREA).astype(np.float32)
    for n,x in [('m1',m1),('down2',d2)]:
        d=np.abs(x-f).max(axis=2)
        print(v,n,'mean',d.mean().round(3),'p99',np.percentile(d,99),'p99.9',np.percentile(d,99.9),'max',d.max(),'>24',(d>24).sum(),'>48',(d>48).sum())
    # blurred compare (design/color): gaussian 4px
    for n,x in [('m1',m1),('down2',d2)]:
        bd=np.abs(cv2.GaussianBlur(x,(0,0),3)-cv2.GaussianBlur(f,(0,0),3)).max(axis=2)
        print(v,n,'blur3 max',bd.max().round(1),'p99.9',np.percentile(bd,99.9).round(2), '>8',(bd>8).sum())
    if v=='E2_MB':
        d=np.abs(d2-f).max(axis=2); np.save('dmap.npy',d)
        bd=np.abs(cv2.GaussianBlur(d2,(0,0),3)-cv2.GaussianBlur(f,(0,0),3)).max(axis=2); np.save('bmap.npy',bd)
