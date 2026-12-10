import sys, numpy as np, cv2
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
fin=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')
x0,y0,x1,y1=map(int,sys.argv[1].split(',')); z=int(sys.argv[2])
c=cv2.resize(fin[y0:y1,x0:x1],None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST)
for x in range(x0,x1):
    if x%5==0:
        col=(0,255,255) if x%10==0 else (0,140,0)
        c[:, (x-x0)*z]=col if x%10==0 else c[:, (x-x0)*z]//2+np.array(col)//2
        if x%10==0: cv2.putText(c,str(x),((x-x0)*z+2,10),cv2.FONT_HERSHEY_PLAIN,0.7,(0,255,255),1)
for y in range(y0,y1):
    if y%5==0:
        col=(0,255,255) if y%10==0 else (0,140,0)
        c[(y-y0)*z]=col if y%10==0 else c[(y-y0)*z]//2+np.array(col)//2
        if y%10==0: cv2.putText(c,str(y),(2,(y-y0)*z-2),cv2.FONT_HERSHEY_PLAIN,0.7,(0,255,255),1)
cv2.imwrite(S+'/clean/trial_C/look/'+sys.argv[3],c)
