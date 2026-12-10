# Front tee chest panel: mask, bounds per row, print box, tone samples.
import sys, json, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
src=sys.argv[1]; outp=sys.argv[2]
a=np.array(Image.open(src).convert('RGB')).astype(np.float32); L=a@np.array([.299,.587,.114],np.float32)
sat=a.max(2)-a.min(2)
# tee = dark fabric + grey print, within torso box; connected to (842,740)
dark=(L<60)&(sat<30)
prt=(L>=60)&(L<140)&(sat<22)
box=np.zeros(L.shape,bool); box[590:900,600:1080]=True
tee=(dark|prt)&box
tee=ndi.binary_closing(tee,iterations=2)
lab,n=ndi.label(tee); tee=lab==lab[740,842]
tee=ndi.binary_fill_holes(tee)
ys,xs=np.nonzero(tee)
rows={}
for y in range(ys.min(),ys.max()+1,5):
    xx=np.nonzero(tee[y])[0]
    if len(xx): rows[int(y)]=(int(xx.min()),int(xx.max()),int(len(xx)))
# columns: top (neckline) and bottom (hem) per x
cols={}
for x in range(xs.min(),xs.max()+1,10):
    yy=np.nonzero(tee[:,x])[0]
    if len(yy): cols[int(x)]=(int(yy.min()),int(yy.max()))
# print box: grey strokes inside tee, y 640-800
pm=prt&tee; pm[:640]=False; pm[800:]=False
py,px=np.nonzero(pm)
# fabric tone (print masked) smoothed
fab=(dark&tee).astype(np.float32)
Ls=cv2.GaussianBlur(L*fab,(0,0),10)/np.maximum(cv2.GaussianBlur(fab,(0,0),10),1e-3)
samp={f'{x},{y}':round(float(Ls[y,x]),1) for x,y in [(770,725),(842,725),(915,725),(770,800),(842,795),(915,800),(700,700),(985,700),(842,650),(842,700),(842,760),(842,820)]}
prof={int(y):round(float(np.median(Ls[y,760:780])),1) for y in range(630,840,10)}
profR={int(y):round(float(np.median(Ls[y,905:925])),1) for y in range(640,840,10)}
res=dict(tee_px=int(tee.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],rows=rows,cols=cols,
  print_bbox=[int(px.min()),int(py.min()),int(px.max()),int(py.max())],print_px=int(pm.sum()),
  fabric_L_mean=round(float(L[dark&tee].mean()),1),fabric_L_p5_p95=[round(float(np.percentile(L[dark&tee],5)),1),round(float(np.percentile(L[dark&tee],95)),1)],
  print_L_mean=round(float(L[pm].mean()),1),
  sigma10_samples=samp,column_profile_x770=prof,column_profile_x915=profR)
json.dump(res,open(outp,'w'),indent=1)
print(json.dumps({k:v for k,v in res.items() if k not in('rows','cols')},indent=1))
print('rows',{k:v for k,v in list(rows.items())[::4]})
print('cols',cols)
Image.fromarray((tee*255).astype(np.uint8)).crop((600,560,1080,900)).save(outp.replace('.json','_mask.png'))
