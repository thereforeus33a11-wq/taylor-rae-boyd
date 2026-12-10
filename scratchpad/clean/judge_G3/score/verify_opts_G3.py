import json,hashlib,cv2,numpy as np
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
K=json.load(open(C+'/judge_G3_key.json'))['crops']
P={'G2':C+'/trial_G/G2','G3a':C+'/trial_G3/G3a','G3b':C+'/trial_G3/G3b'}
for f,v in sorted(K.items()):
  for o,d in sorted(v['options'].items()):
    p=f'{C}/judge_G3/{f}/{o}.png'; sh=hashlib.sha256(open(p,'rb').read()).hexdigest()
    a=cv2.imread(p); msg=''
    if d['method'] in P:
      b=cv2.imread(f"{P[d['method']]}/{v['crop']}_2x.png"); msg=f'same_as_trial={a.shape==b.shape and np.array_equal(a,b)}'
    print(f,o,d['method'],'sha_ok' if sh==d['sha256'] else 'SHA_MISMATCH',a.shape,msg)
for f,v in sorted(K.items()):
  ims={d['method']:cv2.imread(f'{C}/judge_G3/{f}/{o}.png').astype(int) for o,d in v['options'].items()}
  print(f,'max|G2-G3a|',np.abs(ims['G2']-ims['G3a']).max(),'max|G2-G3b|',np.abs(ims['G2']-ims['G3b']).max(),'max|G3a-G3b|',np.abs(ims['G3a']-ims['G3b']).max(),'mean|G3a-G3b|',round(np.abs(ims['G3a']-ims['G3b']).mean(),3))
# is G2's c1/c2 option the same picture as round 2's G2 option?
K2=json.load(open(C+'/judge_G_key.json'))['crops']
for f,v in sorted(K2.items()):
  for o,d in v['options'].items():
    if d['method']=='G2':
      h3=[dd['sha256'] for dd in K[f]['options'].values() if dd['method']=='G2'][0]
      print(f,'G2 round2 sha == round3 sha:',d['sha256']==h3)
