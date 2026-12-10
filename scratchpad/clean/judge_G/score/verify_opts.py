import json,hashlib,cv2,numpy as np
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
K=json.load(open(C+'/judge_G_key.json'))['crops']
P={'G1':C+'/trial_G/G1','G2':C+'/trial_G/G2','GE':C+'/trial_G/GE','E':C+'/trial_E'}
for f,v in sorted(K.items()):
  for o,d in sorted(v['options'].items()):
    p=f'{C}/judge_G/{f}/{o}.png'; sh=hashlib.sha256(open(p,'rb').read()).hexdigest()
    a=cv2.imread(p); msg=''
    if d['method'] in P:
      b=cv2.imread(f"{P[d['method']]}/{v['crop']}_2x.png"); msg=f'same_as_trial={a.shape==b.shape and np.array_equal(a,b)}'
    print(f,o,d['method'],'sha_ok' if sh==d['sha256'] else 'SHA_MISMATCH',a.shape,msg)
# identical pairs
for f,v in sorted(K.items()):
  ims={d['method']:cv2.imread(f'{C}/judge_G/{f}/{o}.png').astype(int) for o,d in v['options'].items()}
  print(f,'G1-G2 maxdiff',np.abs(ims['G1']-ims['G2']).max(),'G2-GE',np.abs(ims['G2']-ims['GE']).max(),'mean|G2-GE|',round(np.abs(ims['G2']-ims['GE']).mean(),3))
