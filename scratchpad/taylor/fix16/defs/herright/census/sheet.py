import sys
from PIL import Image, ImageDraw
R='reg/'
V14='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/'
SRC={'v07':R+'v07_warped_ref.png','v08':R+'v08_warped_ref.png','v10':R+'v10_warped_ref.png','v11':R+'v11_warped_ref.png',
 'v12c':R+'v12c_warped_ref.png','v12b':R+'v12b_warped_ref.png','v13c':R+'v13c_warped_ref.png','v13b':R+'v13b_warped_ref.png',
 'v14ac':R+'v14ac_warped_ref.png','v14ab':R+'v14ab_warped_ref.png','v14c':V14+'clothed_v14.png','v14b':V14+'bare_v14.png'}
_cache={}
def get(n):
    if n not in _cache: _cache[n]=Image.open(SRC[n]).convert('RGB')
    return _cache[n]
def sheet(box,names,out,scale=1.0,cols=None,grid=50):
    x0,y0,x1,y1=box; w=int((x1-x0)*scale); h=int((y1-y0)*scale)
    cols=cols or len(names); rows=(len(names)+cols-1)//cols
    W=Image.new('RGB',(cols*(w+4),rows*(h+18)),'white'); d=ImageDraw.Draw(W)
    for i,n in enumerate(names):
        im=get(n).crop(box).resize((w,h),Image.LANCZOS)
        dd=ImageDraw.Draw(im)
        if grid:
            for gx in range((x0//grid+1)*grid,x1,grid):
                X=int((gx-x0)*scale); dd.line([(X,0),(X,5)],fill=(0,0,255)); dd.line([(X,h-6),(X,h)],fill=(0,0,255))
            for gy in range((y0//grid+1)*grid,y1,grid):
                Y=int((gy-y0)*scale); dd.line([(0,Y),(5,Y)],fill=(0,0,255)); dd.line([(w-6,Y),(w,Y)],fill=(0,0,255))
        c=i%cols; r=i//cols; X=c*(w+4); Y=r*(h+18)
        W.paste(im,(X,Y+16)); d.text((X+3,Y+2),'%s  box %s'%(n,box),fill='black')
    W.save(out)
if __name__=='__main__':
    pass
