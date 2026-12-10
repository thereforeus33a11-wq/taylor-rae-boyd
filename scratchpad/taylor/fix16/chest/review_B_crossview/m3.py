from PIL import Image, ImageDraw
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
O=R+'fix16/chest/review_B_crossview/'
for kind in ['bare','clothed']:
    ims=[Image.open(R+p).convert('RGB') for p in ['fix14/front/%s_v14.png'%kind,'fix16/chest/B/%s_v16chest.png'%kind,'fix14/herleft/%s_v14.png'%kind,'fix14/herright/%s_v14.png'%kind,'fix14/back/%s_v14.png'%kind]]
    # crop upper body: front y 300-1000 ; side shifted by chest transform (y_s = y_f -5)
    cr=[ims[0].crop((450,300,1150,1000)),ims[1].crop((450,300,1150,1000)),ims[2].crop((450,295,1150,995)),ims[3].crop((514,295,1214,995)),ims[4].crop((486,295,1186,995))]
    s=0.6
    cr=[c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS) for c in cr]
    W=sum(c.width for c in cr)+8*4; S=Image.new('RGB',(W,cr[0].height+16),'white'); d=ImageDraw.Draw(S); x=0
    for t,c in zip(['front v14','front B','side L','side R','back'],cr):
        S.paste(c,(x,16)); d.text((x+3,2),t,fill='black'); x+=c.width+8
    S.save(O+'upper_%s_06.png'%kind)
