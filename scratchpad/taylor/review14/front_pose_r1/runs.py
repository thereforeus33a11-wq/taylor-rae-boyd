from PIL import Image, ImageOps
import numpy as np, sys
f=sys.argv[1]; mir=sys.argv[2]=='1'
im=Image.open(f).convert('RGB')
if mir: im=ImageOps.mirror(im)
a=np.asarray(im).astype(int); R,G,B=a[...,0],a[...,1],a[...,2]
skin=(R-B>55)&(R>120)&(G<200)&(R-G>35)   # tan skin (and red glove?)
glove=(R>100)&(G<70)&(B<80)
m=skin|glove
import scipy.ndimage as nd
for y in range(int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])):
    row=m[y]
    lab,n=nd.label(row)
    print(y,[(r[0],r[1]) for r in [(s[0].start,s[0].stop-1) for s in nd.find_objects(lab)] if r[1]-r[0]>6])
