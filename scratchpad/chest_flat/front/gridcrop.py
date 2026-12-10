import cv2, numpy as np, sys
def gridcrop(path, box, scale, out, step=20, boost=False):
    I=cv2.imread(path); x0,y0,x1,y1=box
    c=I[y0:y1,x0:x1].copy()
    if boost:
        c=np.clip((c.astype(float)/90.0)**0.65*255,0,255).astype(np.uint8)
    c=cv2.resize(c,None,fx=scale,fy=scale,interpolation=cv2.INTER_NEAREST)
    for x in range((x0//step+1)*step, x1, step):
        X=(x-x0)*scale; cv2.line(c,(X,0),(X,c.shape[0]),(0,140,0) if x%100 else (0,0,255),1)
        if x%40==0: cv2.putText(c,str(x),(X+2,12),cv2.FONT_HERSHEY_PLAIN,0.8,(0,255,0),1)
    for y in range((y0//step+1)*step, y1, step):
        Y=(y-y0)*scale; cv2.line(c,(0,Y),(c.shape[1],Y),(0,140,0) if y%100 else (0,0,255),1)
        if y%40==0: cv2.putText(c,str(y),(2,Y-2),cv2.FONT_HERSHEY_PLAIN,0.8,(0,255,0),1)
    cv2.imwrite(out,c)
if __name__=='__main__':
    p,o=sys.argv[1],sys.argv[2]; box=tuple(int(v) for v in sys.argv[3].split(',')); s=int(sys.argv[4]); b=len(sys.argv)>5
    gridcrop(p,box,s,o,boost=b)
