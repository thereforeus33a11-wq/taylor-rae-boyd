import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/rules')
from skinmask15 import skin_mask15, hair_mask15, _load
from probe import classes
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs'
tests={
 'back':[('hair block',(700,200,960,800),'hair'),('pale band L',(700,1000,780,1060),'skin'),('pale band R',(880,1000,960,1060),'skin'),('tan thigh',(640,1300,760,1450),'skin'),('shoulder L MED',(560,470,640,560),'skin'),('lower back',(700,900,960,935),'skin')],
 'front':[('pale under shorts',(650,1060,760,1150),'skin'),('tan thigh',(640,1250,740,1400),'skin'),('chest',(700,540,900,600),'skin'),('shoulder L',(590,460,660,560),'skin'),('hair L',(540,300,600,600),'hair'),('hair R',(1000,300,1060,600),'hair'),('midriff',(720,700,880,800),'skin')],
 'herleft':[('hair',(840,150,1000,500),'hair'),('hair back',(960,500,1060,900),'hair'),('pale hip',(720,1020,830,1090),'skin'),('tan thigh',(700,1350,800,1500),'skin'),('upper arm',(760,520,840,600),'skin')],
}
for v,ts in tests.items():
    for kind in ('bare','clothed'):
        a=_load(f'{I}/{v}/{kind}_v14clean.png'); sk=skin_mask15(a,v); hm=hair_mask15(a,v)
        pale,tan,ink,fg=classes(a); cand=pale|tan
        for nm,(x0,y0,x1,y1),want in ts:
            s=sk[y0:y1,x0:x1]; c=cand[y0:y1,x0:x1]; h=hm[y0:y1,x0:x1]
            share_skin=(s.sum()/max(c.sum(),1))
            print(f'{v:7s} {kind:7s} {nm:18s} want {want:4s}: old-classifier skin {c.mean():.3f}; skin15 / old-skin {share_skin:.3f}; hair {h.mean():.3f}')
