import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from draw import *
from data import A,B
OUT=sys.argv[1]
def mk(P, box, k, extra):
    s=Sheet(P['file'],box,k)
    s.line([P['crown'],P['chin']],(255,0,0),2); s.dot(P['crown'],(255,0,0),5); s.dot(P['chin'],(255,0,0),5)
    s.line(P['eyes'],(0,120,255),2)
    for e in P['eyes']: s.dot(e,(0,120,255),4)
    s.text(P['crown'],'crown',(200,0,0),15,'rm',off=(-10,0),bold=True)
    s.text(P['chin'],'chin',(200,0,0),15,'lm',off=(10,0),bold=True)
    mx=(P['crown'][0]+P['chin'][0])/2; my=(P['crown'][1]+P['chin'][1])/2
    s.text((mx,my),f"HH {P['HH']} px",(200,0,0),17,'rm',off=(-14,0),bold=True)
    s.line([P['neckV'],P['navel']],(0,150,0),2); s.dot(P['neckV'],(0,150,0)); s.dot(P['navel'],(0,150,0))
    s.text(P['navel'],'navel',(0,110,0),14,'lm',off=(10,0),bold=True); s.text(P['neckV'],'neck V',(0,110,0),14,'lm',off=(10,-8),bold=True)
    N=P['near_N']; f=P['far_bumps'][0]
    s.line([N[:2],f[:2]],(200,0,200),2); s.dot(N[:2],(200,0,200)); s.dot(f[:2],(200,0,200))
    s.text(N[:2],'nipples',(150,0,150),14,'lm',off=(12,0),bold=True)
    extra(s)
    return s.img
def exA(s):
    s.text((571,120),'head rolled 28 deg, 3/4, bowed',(0,0,0),14,'la',off=(-120,0))
    s.text((634,740),'torso axis 18 deg (seated twist)',(0,110,0),14,'la',off=(-150,24))
def exB(s):
    s.line(B['shoulders'],(255,140,0),2)
    for p in B['shoulders']: s.dot(p,(255,140,0))
    s.text(B['shoulders'][0],'deltoid',(200,90,0),14,'ra',off=(-4,6),bold=True)
    s.text((600,405),'shoulders 333 px',(200,90,0),14,'ma',off=(0,-40),bold=True)
    s.text((540,78),'crown clipped (+-4)',(0,0,0),13,'la',off=(14,6))
imA=mk(A,(430,20,1010,800),0.9,exA)
imB=mk(B,(360,60,830,800),0.95,exB)
lines=['How head height (HH) and the body axes were read.',
 'Crown = outer edge of the hair over the skull (no',
 'ahoge); chin = bottom of the chin skin (G1 rules).',
 'A 58a6821a: crown (571,70), chin (735,362), measured',
 'along the head axis (eye midpoint -> chin, 29 deg off',
 'vertical) = 335 px. Eye-to-chin 147 px would give',
 '350 px at G1 eye 0.58 HH, so HH_A = 335-350.',
 'B 6df88b20: crown (540,76) (hair touches the upper',
 'panel edge at y78-79), chin (537,347) = 271 px.',
 'Checks: nipple-navel 245 px = 0.90 HH (G1) gives 272;',
 'hem band 10 vs A 12 px gives 279. HH_B = 275 (269-280).',
 'Torso: B is upright (neck V to navel 0.6 deg). A is',
 'twisted and bent (neck V to navel 18 deg, navel to',
 'fly 28 deg), so A body ratios use local measures only.',
 'NS projected: A 170 px = 0.51 HH, B 138 px = 0.50 HH.',
 'B shoulder width (outer deltoids) 333 px = 1.21 HH;',
 'chest at nipple line 230 px = 0.84 HH; ribs at the',
 'fold 220 px = 0.80 HH (right edge next to the arm).']
W=imA.width+imB.width+20
main=Image.new('RGB',(W,max(imA.height,imB.height)),(255,255,255)); main.paste(imA,(0,0)); main.paste(imB,(imA.width+20,0))
out=compose(main,'Head height and axes: A 58a6821a (left, 0.9x) and B 6df88b20 (right, 0.95x)',lines,panel_w=440)
out.save(OUT); print(out.size)
