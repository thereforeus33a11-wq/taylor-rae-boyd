import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census_tools')
from tiles import *
ims={v:Image.open(B+v+'_v14.png').convert('RGB') for v in ['clothed','bare']}
def z(name, boxes, s=4, cols=2, tick=10):
    T=[]
    for (v,x0,y0,w,h) in boxes:
        T.append(tile(ims[v],x0,y0,w,h,s,tickstep=tick,label=v))
    sheet(T,cols,O+'z_'+name+'.png')
if __name__=='__main__':
    jobs=eval(open(sys.argv[1]).read())
    for name,boxes,s,cols,tick in jobs:
        z(name,boxes,s,cols,tick)
