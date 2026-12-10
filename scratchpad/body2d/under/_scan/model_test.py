import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/tools')
import ulib, under_fill as uf, numpy as np, cv2, json
L=ulib.Layers()
out='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/under/_scan/'
kw=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
for item in sys.argv[1].split(','):
    Dfull=L.rgba(item)[...,3]>0
    box=uf.box_of(Dfull,16,L.H,L.W); x0,y0,x1,y1=box
    D=Dfull[y0:y1,x0:x1]
    low=uf.lower_names(L,[item])
    rgb,a=ulib.composite(L,low,box=box,bg=False)
    nr,na,Dg,inside,d,diag=uf.fill_model(rgb,a,D,**kw.get(item,{}))
    others=[n for n in L.built() if n!=item]
    lay=np.zeros((L.H,L.W,4),np.uint8); s=lay[y0:y1,x0:x1]; s[Dg,:3]=np.round(nr[Dg]); s[Dg,3]=np.round(na[Dg]*255)
    off,_=ulib.composite(L,others,extra={'u':(L.parts[item]['z']-0.5,lay)},box=box)
    ins=np.repeat(inside[...,None]*255.,3,2)
    ulib.up(np.concatenate([L.src[y0:y1,x0:x1].astype(float),off,ins],1),6).save(out+'model_'+item+'.png')
    print(item, box, diag)
