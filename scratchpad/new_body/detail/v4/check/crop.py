import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4/check')
from load import *
def crop(name,x0,x1,y0,y1,z,imgs=None,resample=Image.NEAREST):
    imgs=imgs or [T5,T7a,T8a]
    tiles=[Image.fromarray(im[y0:y1,x0:x1].astype(np.uint8)).resize(((x1-x0)*z,(y1-y0)*z),resample) for im in imgs]
    W=sum(t.width for t in tiles)+6*(len(tiles)-1); H=tiles[0].height
    out=Image.new('RGB',(W,H),(255,255,255)); x=0
    for t in tiles: out.paste(t,(x,0)); x+=t.width+6
    out.save(name)
