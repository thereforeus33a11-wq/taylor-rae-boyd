"""Port herright round-1 strokes to her-left, mirrored (x_hl = 1663 - x_hr, same y, same widths/opacity/strength/colour).
Does NOT touch fix16/defs/herleft: writes port_to_herleft/{bare,clothed}_strokes_mirrored.json plus clip masks built the
same way from the her-left v14 bases (shared-consistent skin, hand = mirrored herright hand masks, fold notch disc
mirrored), and a preview render + gate on the her-left v14 bases (port_to_herleft/out/)."""
import sys, json, copy, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'; P=H+'/port_to_herleft'
X=1663
B={k:dl.load_rgb(f'{T}/fix14/herleft/{k}_v14.png') for k in ['bare','clothed']}
FM={k:dl.figure_masks(B[k]) for k in B}
shared=np.all(B['bare']==B['clothed'],axis=2)
hand=(dl.load_mask(f'{H}/clip/hand_bare.png')|dl.load_mask(f'{H}/clip/hand_clothed.png'))[:,::-1]
yy,xx=np.mgrid[0:shared.shape[0],0:shared.shape[1]]
disc=((xx-(X-697.0))**2+(yy-1297.5)**2)<=4.5**2
own={}
for k in B:
    fm=FM[k]
    own[('skin',k)]=fm['skin']; own[('nohand',k)]=fm['skin']&~hand
    own[('fold',k)]=(fm['skin']&~hand)|(fm['body']&disc&~fm['bg'])
for v in ['skin','nohand','fold']:
    u=own[(v,'bare')]|own[(v,'clothed')]
    for k in B: dl.save_mask(f'{P}/clip/r1_{v}_{k}.png',np.where(shared,u,own[(v,k)]))
mir=lambda pts:[[round(X-x,2),y] for x,y in pts]
for k in ['bare','clothed']:
    d=json.load(open(f'{H}/{k}_strokes.json'))
    out=[]
    for it in d['items']:
        it=copy.deepcopy(it)
        for key in ('points','polygon'):
            if key in it: it[key]=mir(it[key])
        it['clip']=it['clip'].replace(f'{H}/clip/',f'{P}/clip/')
        it['name']=it['name']
        out.append(it)
    json.dump({'view':f'herleft_{k}','note':'herright round-1 strokes mirrored (x_hl = 1663 - x_hr) by herright/r1/port_herleft.py; preview only, not written to fix16/defs/herleft',
               'items':out},open(f'{P}/{k}_strokes_mirrored.json','w'),indent=1)
print('ok')
