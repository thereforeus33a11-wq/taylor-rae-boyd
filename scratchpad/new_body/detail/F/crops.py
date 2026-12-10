import sys
from PIL import Image
pre=sys.argv[1]
for v in ['E1','E2']:
    im=Image.open(f'{pre}{v}_head4x.png')
    def c(x0,y0,x1,y1,s): return im.crop(((x0-704)*4,(y0-56)*4,(x1-704)*4,(y1-56)*4)).resize(((x1-x0)*4*s//2,(y1-y0)*4*s//2),Image.LANCZOS)
    c(995,312,1066,345,4).save(f'F/w_{v}_top.png'); c(965,340,1040,360,4).save(f'F/w_{v}_low.png'); c(984,320,1022,356,4).save(f'F/w_{v}_iris.png')
    c(866,326,932,366,4).save(f'F/w_{v}_R.png')
