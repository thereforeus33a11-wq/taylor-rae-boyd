from PIL import Image, ImageDraw
P='drive_pkg/upload/02/'
fs=[('v07',P+'v07/herright_v7.png'),('v08',P+'v08/herright_v8.png'),('v10',P+'v10/herright_v10.png'),('v11',P+'v11/herright_v11.png'),
('v12c',P+'v12/herright_v12.png'),('v12b',P+'v12/bare_herright_bare.png'),('v13c',P+'v13/herright_clothed_v13.png'),('v13b',P+'v13/herright_bare_v13.png'),
('v14ac',P+'v14a/herright_clothed_v14a.png'),('v14ab',P+'v14a/herright_bare_v14a.png'),('v14c','taylor/fix14/herright/clothed_v14.png'),('v14b','taylor/fix14/herright/bare_v14.png')]
w,h=416,624
W=Image.new('RGB',(w*6,h*2),'white'); d=ImageDraw.Draw(W)
for i,(n,f) in enumerate(fs):
    im=Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS)
    x=(i%6)*w; y=(i//6)*h; W.paste(im,(x,y)); d.text((x+5,y+5),n,fill='red')
W.save('taylor/fix16/defs/herright/census/all_versions_full.png')
