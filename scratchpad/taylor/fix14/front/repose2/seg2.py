import numpy as np, cv2
from PIL import Image
def ld(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def classify(a):
    R,G,B=a[...,0],a[...,1],a[...,2]
    L=0.299*R+0.587*G+0.114*B
    mx=a.max(2); mn=a.min(2); sat=mx-mn
    lab=np.zeros(a.shape[:2],np.uint8)
    bg=(np.abs(a-np.array([202,202,202])).max(2)<10)
    ink=L<90
    # hair: yellowish: R-G small, G-B large
    hair=(~ink)&((R-G)<35)&((G-B)>18)&(R>120)
    skin=(~ink)&((R-G)>=35)&(R>110)&((R-B)>40)
    white=(~ink)&(sat<25)&(L>150)&(~bg)
    blue=(~ink)&(B>R+5)
    lab[bg]=1; lab[hair]=2; lab[skin]=3; lab[white]=4; lab[blue]=5; lab[ink]=6
    return lab
if __name__=='__main__':
    import sys
    a=ld(sys.argv[1]); lab=classify(a)
    pal=np.array([[255,0,255],[200,200,200],[240,220,120],[200,120,90],[255,255,255],[120,170,255],[0,0,0]],np.uint8)
    Image.fromarray(pal[lab]).crop((400,250,1300,1250)).save(sys.argv[2])
