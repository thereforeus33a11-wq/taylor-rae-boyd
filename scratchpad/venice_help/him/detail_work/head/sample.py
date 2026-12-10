from PIL import Image
import numpy as np
a = np.asarray(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png').convert('RGB')).astype(int)
def med(x,y,r=2):
    p = a[y-r:y+r+1, x-r:x+r+1].reshape(-1,3)
    m = np.median(p,0).astype(int)
    return '#%02x%02x%02x' % tuple(m), tuple(m)
pts = {
 'white hair lit top (700,200)':(700,200),
 'white hair top (850,120)':(850,120),
 'white hair (880,180)':(880,180),
 'white hair shaded side (985,320)':(985,320),
 'white hair shadow lavender (650,330)':(650,330),
 'black hair (760,280)':(760,280),
 'black hair (740,330)':(740,330),
 'black hair highlight (765,230)':(765,230),
 'red temple lock (950,262)':(950,262),
 'red temple lock (965,275)':(965,275),
 'strand white (948,400)':(948,400),
 'strand white (946,470)':(946,470),
 'strand red (940,540)':(940,540),
 'strand red (942,560)':(942,560),
 'iris his right (765,385)':(765,385),
 'iris his right (786,385)':(786,385),
 'iris his left (890,372)':(890,372),
 'iris his left (908,372)':(908,372),
 'pupil his right (776,381)':(776,381),
 'pupil his left (898,364)':(898,364),
 'sclera his left (922,368)':(922,368),
 'sclera his right (750,386)':(750,386),
 'brow his left (890,323)':(890,323),
 'brow his right (770,334)':(770,334),
 'shadow his left lid (907,342)':(907,342),
 'shadow his right lid (775,360)':(775,360),
 'upper lip (840,455)':(840,455),
 'lower lip (842,463)':(842,463),
 'skin forehead his left (900,280)':(900,280),
 'skin forehead (870,300)':(870,300),
 'skin chin (840,490)':(840,490),
 'skin jaw his right (770,470)':(770,470),
 'blush cheek his right (785,425)':(785,425),
 'blush cheek his left (895,425)':(895,425),
 'nose bridge (838,400)':(838,400),
 'nose highlight (836,412)':(836,412),
 'ear his left (975,380)':(975,380),
 'neck (840,505)':(840,505),
 'background (300,300)':(300,300),
}
for k,(x,y) in pts.items():
    r = 0 if 'highlight' in k and 'nose' in k else 2
    print(f'{k:40s}', *med(x,y,r))
