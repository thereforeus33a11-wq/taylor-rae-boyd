import sys, numpy as np, cv2, json, time
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles')
import freckles14 as F
W='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/work/'
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
view=F.load_view('back')
cc=np.load(W+'clean_back_clothed.npy'); cb=np.load(W+'clean_back_bare.npy')
t=time.time()
res=F.apply_view(view,cc,cb,erase=False)
print('apply s',time.time()-t)
sys.path.insert(0,W); from compact import compact; print(compact(res["stats"]))
np.save(W+'r_back_clothed.npy',res['clothed']); np.save(W+'r_back_bare.npy',res['bare'])
def up(a,k): return cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST)
# comic reference at turnaround scale
c=F.load_rgb(U+'dbcb6747-image.png'); s=0.621
cs=cv2.resize(c,(int(c.shape[1]*s),int(c.shape[0]*s)),interpolation=cv2.INTER_AREA)
ref=cs[int(90*s):int(90*s)+150, int(200*s):int(200*s)+260]
mine_c=res['clothed'][1040:1190,570:830]; mine_b=res['bare'][1040:1190,570:830]
row=np.concatenate([ref,np.full((150,6,3),255,np.uint8),mine_c,np.full((150,6,3),255,np.uint8),mine_b],1)
F.save_rgb(up(row,2),W+'cmp_back_2x.png')
F.save_rgb(row,W+'cmp_back_1x.png')
F.save_rgb(res['bare'][940:1270,540:1120],W+'r_back_bare_1x.png'); F.save_rgb(res['clothed'][940:1270,540:1120],W+'r_back_clothed_1x.png')
