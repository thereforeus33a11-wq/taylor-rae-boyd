import numpy as np; from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/'
L=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float64)
T=L(D+'../tall5/T5.png'); A=L(D+'cand_A.png')
for e in ['E1','E2']:
    E=L(D+f'eyes_{e}.png'); m=np.zeros(T.shape[:2]); m[56:544,704:1112]=np.load(D+f'E/work2_{e}_m1.npy')
    ch=(E!=T).any(2)
    print(e,'changed outside mask>0:',(ch&(m==0)).sum(),' A!=T where m>0:',((A!=T).any(2)&(m>0)).sum())
    # A==T5 under the mask, so E's own feathered-mask result (T5*(1-m)+paint*m) is taken as-is there
    out=np.where((m>0)[...,None],E,A)
    out=np.clip(np.round(out),0,255).astype(np.uint8)
    # cleanliness: where E changed, out must equal E exactly (since A==T there)
    o=out.astype(float)
    print(' out!=E in E-changed px:',(o!=E).any(2)[ch].sum(),' out!=A outside E-changed:',((o!=A).any(2)&~ch).sum())
    Image.fromarray(out).save(D+f'T6_{e}.png',optimize=True)
