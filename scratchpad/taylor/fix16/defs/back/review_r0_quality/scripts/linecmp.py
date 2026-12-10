import numpy as np
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
b=np.array(Image.open(T+'/fix14/back/bare_v14.png').convert('RGB')).astype(float)
c=np.array(Image.open(T+'/fix16/defs/back/bare_v16defs.png').convert('RGB')).astype(float)
L=lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def measure(img,name,x0,x1,y0,y1):
    l=L(img); peaks=[];sums=[];cores=[]
    for y in range(y0,y1):
        row=l[y,x0:x1]
        bg=np.percentile(row,80)
        dr=(bg-row).clip(0)
        i=int(np.argmax(dr)); peaks.append(dr[i]); sums.append(dr[max(0,i-3):i+4].sum()); cores.append(img[y,x0+i])
    peaks=np.array(peaks); sums=np.array(sums); n=len(peaks); mid=slice(n//4,3*n//4)
    pk=peaks[mid]; sm=sums[mid]
    # beading: row-to-row alternation of peak relative to smooth (3-tap median)
    from scipy.ndimage import median_filter, uniform_filter1d
    sm_pk=uniform_filter1d(peaks,7)[mid]
    bead=np.mean(np.abs(pk-sm_pk)/np.maximum(sm_pk,1))
    beadsum=np.mean(np.abs(sm-uniform_filter1d(sums,7)[mid])/np.maximum(uniform_filter1d(sums,7)[mid],1))
    core=np.median(np.array(cores)[mid],0)
    bgv=np.median([np.percentile(l[y,x0:x1],80) for y in range(y0,y1)])
    mx,mn=core.max(),core.min()
    print(f'{name:28s} peak drop med {np.median(pk):5.1f} sum med {np.median(sm):5.1f} (cov px ~{np.median(sm)/max(1,np.median(pk)):.2f}) bead(peak) {bead:.3f} bead(sum) {beadsum:.3f} core rgb {tuple(int(v) for v in core)} sat {(mx-mn)/mx:.2f} bg luma {bgv:.0f}')
print('v14 own secondary lines (bare):')
measure(b,'achilles L1 (669-673)',662,682,2255,2300)
measure(b,'achilles L2 (702-707)',695,715,2258,2300)
measure(b,'achilles R1 (946-951)',939,959,2265,2305)
measure(b,'achilles R2 (978-986)',972,994,2262,2305)
measure(b,'knee tendon L (648-662)',642,670,1655,1710)
measure(b,'knee tendon R (996-1008)',990,1016,1642,1702)
measure(b,'knee tendon R (929-942)',922,950,1680,1715)
measure(b,'dimple L (779-786)',774,792,965,976)
print('new lines (bare composite):')
measure(c,'spine (832, tan part)',824,840,900,925)
measure(c,'calf L medial',712,745,1972,2012)
measure(c,'calf R medial',918,950,1972,2012)
