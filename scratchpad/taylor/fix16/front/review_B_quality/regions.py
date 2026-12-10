import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/tools')
import qgate as q, numpy as np
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
boxes={'crown':(650,20,960,120),'visor/bangs':(660,120,950,210),'hairL':(630,200,710,450),'hairR':(890,200,1005,450),
 'eyes':(695,215,905,295),'eyeL':(695,215,800,295),'eyeR':(800,215,905,295),'lowerface':(700,295,900,420),'jawR':(800,330,900,420),'jawL':(700,330,800,420),'neck':(740,400,860,450)}
for kind in ['clothed','bare']:
  a=q.load_rgb(S+'/fix14/front/%s_v14.png'%kind); b=q.load_rgb(S+'/fix16/front/B/%s_v16face.png'%kind)
  print(kind)
  for n,bx in boxes.items():
    r=[]
    for im in (a,b):
      w,lv,ne=q.ink_edges(im,box=bx,exclude_wedge=False)
      lap=q.lap_var(im,box=bx,exclude_wedge=False); ge=q.grad_energy(im,box=bx,exclude_wedge=False)
      r.append((np.median(w) if len(w) else np.nan, np.percentile(w,75) if len(w) else np.nan, np.percentile(w,90) if len(w) else np.nan,np.median(lv) if len(lv) else np.nan,len(w),lap,lap/ge))
    print('  %-12s med %.2f->%.2f p75 %.2f->%.2f p90 %.2f->%.2f ink %.1f->%.1f n %d->%d lap %.0f->%.0f (%.0f%%) lap/ge %.2f->%.2f'%(n,r[0][0],r[1][0],r[0][1],r[1][1],r[0][2],r[1][2],r[0][3],r[1][3],r[0][4],r[1][4],r[0][5],r[1][5],100*r[1][5]/r[0][5],r[0][6],r[1][6]))
