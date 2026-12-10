from PIL import Image; import numpy as np
from scipy import ndimage as ndi
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
V14='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
def dots(path, box, scale_to_v17):
    a=np.array(Image.open(path).convert('RGB')).astype(float)
    x0,y0,x1,y1=box; s=a[y0:y1,x0:x1]
    L=s.mean(2)
    med=ndi.median_filter(L,size=9)
    skinish=(s[...,0]>140)&(s[...,0]-s[...,2]>40)
    medR=ndi.median_filter(s[...,0],9); medG=ndi.median_filter(s[...,1],9); medB=ndi.median_filter(s[...,2],9)
    m=((med-L)>18)&(ndi.binary_erosion(skinish|((med-L)>18),iterations=0) if False else True)
    # restrict to areas where local median is skin
    skinmed=(medR>150)&(medR-medB>45)&(medR<250)
    m=m&skinmed
    lab,n=ndi.label(m)
    sizes=ndi.sum(m,lab,range(1,n+1))
    keep=[i for i in range(n) if 1<=sizes[i]<=40]
    cols=[]; areas=[]; con=[]
    for i in keep:
        mm=lab==i+1
        cols.append(s[mm].mean(0)); areas.append(sizes[i]*scale_to_v17**2)
        con.append((med[mm]-L[mm]).mean())
    cols=np.array(cols)
    return len(keep), np.median(areas), np.percentile(areas,90), cols.mean(0).round(1), np.median(con)
for name,p,box,sc in [('v17 clothed','../clothed_v17face.png',(712,284,888,335),1.0),
                      ('v14 clothed',V14+'clothed_v14.png',(700,270,900,340),1.0),
                      ('7570 (scaled area to v17)',U+'7570699c-image.png',(680,330,960,420),109/140.4),
                      ('682 (scaled)',U+'682ff3a1-image.png',(200,360,560,520),109/198.4)]:
    n,ma,p90,col,con=dots(p,box,sc)
    print(f'{name}: n={n} median area(v17 px)={ma:.2f} p90={p90:.2f} mean dot RGB={col} median contrast={con:.1f}')
