"""side-by-side: original (nearest, same scale) | trial C result. Args: crop key, x0,y0,x1,y1 (final 1x), zoom (relative to 1x), out name"""
import sys, json, numpy as np, cv2
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2].split(',')); z=int(sys.argv[3]); outn=sys.argv[4]
extra=sys.argv[5:]  # extra result dirs/stage names
B=json.load(open(S+'/crops/crops.json'))['boxes_x0y0x1y1'][k.split('_E')[0] if '_E' in k else k]
o=cv2.imread(S+f'/crops/{k}.png'); r=cv2.imread(S+f'/trial_C/{k}_2x.png')
a=o[y0-B[1]:y1-B[1], x0-B[0]:x1-B[0]]; b=r[(y0-B[1])*2:(y1-B[1])*2, (x0-B[0])*2:(x1-B[0])*2]
A=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST); Bb=cv2.resize(b,None,fx=z/2,fy=z/2,interpolation=cv2.INTER_NEAREST)
panels=[A,Bb]
for e in extra:
    im=cv2.imread(S+f'/trial_C/{e}' if '/' in e else e)
    c=im[(y0-B[1])*2:(y1-B[1])*2, (x0-B[0])*2:(x1-B[0])*2]; panels.append(cv2.resize(c,None,fx=z/2,fy=z/2,interpolation=cv2.INTER_NEAREST))
sep=np.full((A.shape[0],6,3),(0,200,0),np.uint8)
row=[]
for p in panels: row+= [p,sep]
cv2.imwrite(S+'/trial_C/look/'+outn, np.concatenate(row[:-1],1))
