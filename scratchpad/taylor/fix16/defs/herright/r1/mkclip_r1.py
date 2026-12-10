"""Round-1 clip masks for herright, made so that bare and clothed get IDENTICAL clip values on every pixel where the
two v14 bases are identical (shared skin): there the clip is the OR of the two images' masks; elsewhere each image's own.
Writes clip/r1_{skin,nohand,fold}_{bare,clothed}.png. Rebuild from the merged bases before a v15 re-render."""
import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
B={k:dl.load_rgb(f'{T}/fix14/herright/{k}_v14.png') for k in ['bare','clothed']}
FM={k:dl.figure_masks(B[k]) for k in B}
shared=np.all(B['bare']==B['clothed'],axis=2)
hand=dl.load_mask(f'{H}/clip/hand_bare.png')|dl.load_mask(f'{H}/clip/hand_clothed.png')
yy,xx=np.mgrid[0:shared.shape[0],0:shared.shape[1]]
disc=((xx-697.0)**2+(yy-1297.5)**2)<=4.5**2
own={}
for k in B:
    fm=FM[k]
    own[('skin',k)]=fm['skin'].copy()
    own[('nohand',k)]=fm['skin']&~hand
    own[('fold',k)]=(fm['skin']&~hand)|(fm['body']&disc&~fm['bg'])
for v in ['skin','nohand','fold']:
    union=own[(v,'bare')]|own[(v,'clothed')]
    for k in B:
        m=np.where(shared,union,own[(v,k)])
        dl.save_mask(f'{H}/clip/r1_{v}_{k}.png',m)
        print(v,k,'px',int(m.sum()),'added on shared px vs own',int((m&~own[(v,k)]).sum()))
print('shared px',int(shared.sum()),'shared skin mismatch (bare xor clothed skin on shared)',int((shared&(FM['bare']['skin']^FM['clothed']['skin'])).sum()))
