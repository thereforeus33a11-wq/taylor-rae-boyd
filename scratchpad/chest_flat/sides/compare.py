from PIL import Image
import sys
tag=sys.argv[1]
for n,box in [('hisleft',(560,480,960,1000)),('hisright',(700,480,1100,1000))]:
    o=Image.open('orig/clothed_%s.png'%n).crop(box); m=Image.open('%s_%s.png'%(n,tag)).crop(box)
    c=Image.new('RGB',(o.width*2+10,o.height),(255,255,255)); c.paste(o,(0,0)); c.paste(m,(o.width+10,0))
    c.save('cmp_%s_%s.png'%(n,tag))
