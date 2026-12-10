"""Local view definitions for the shared freckle tool (fix14/freckles/freckles14.py, v14b), herleft + herright.
Changed from the tool's maps/herleft.json (per the v14a reviews; the render parameters are untouched):
 - butt: support now runs from the back contour forward past the hand onto the outer hip / leg-opening band,
   with the forearm+hand cut out (`exclude`); a lobe keeps the lateral cheek dense right up to the hand; a light
   lobe gives a sprinkle in front of the hand; the extent reaches there too.
 - shoulder: cap lobe moved down off the top contour (no arc along the outline); the arm lobe moved up so the
   dusting ends about a third of the way to the elbow (shoulder top y~458, elbow y~800), just past the sleeve line.
herright = herleft mirrored (x -> 1663 - x), map = herleft's mirrored (mirror_map), own seeds."""
import json, os
W=1663
HERE=os.path.dirname(os.path.abspath(__file__))
def mpts(pts): return [[W-p[0],p[1]] for p in pts]
def mirror_area(a, seed):
    b=json.loads(json.dumps(a)); b["seed"]=seed
    for k,v in list(b.items()):
        if k=="blobs": b[k]=[dict(bl,c=[W-bl["c"][0],bl["c"][1]],a=-bl.get("a",0.0)) for bl in v]
        elif k=="exclude": b[k]=[mpts(p) for p in v]
        elif isinstance(v,list) and v and isinstance(v[0],(list,tuple)): b[k]=mpts(v)
    return b
HAND=[(862,930),(930,930),(932,1000),(935,1060),(938,1100),(943,1140),(948,1180),(952,1220),(954,1250),(950,1266),
      (939,1283),(925,1291),(912,1301),(895,1299),(881,1295),(869,1279),(856,1261),(843,1257),(836,1240),(833,1200),
      (834,1165),(842,1141),(854,1119),(862,1101),(863,1000)]
butt=dict(kind="butt",seed=14707,params={},
    support=[(770,1042),(936,1032),(941,980),(1050,980),(1050,1275),(980,1275),(955,1262),(930,1272),(870,1262),(822,1236),(770,1192)],
    exclude=[HAND],
    extent=[(806,1046),(930,1002),(1050,1000),(1050,1236),(1000,1244),(960,1236),(900,1240),(842,1214),(806,1178)],
    blobs=[dict(c=[994,1124],r=[50,40],a=30,w=1.0),
           dict(c=[1008,1186],r=[26,30],a=40,w=0.8),
           dict(c=[1008,1097],r=[22,44],a=70,w=0.3),
           dict(c=[985,1060],r=[90,75],a=10,w=0.05),
           dict(c=[958,1114],r=[22,50],a=0,w=0.7),       # lateral cheek right up to the hand
           dict(c=[826,1102],r=[32,48],a=0,w=0.28)],     # light sprinkle in front of the hand (outer hip / leg-opening band)
    upper=[(938,995),(985,1010),(1002,1050),(940,1050)])
shoulder=dict(kind="shoulder",seed=14808,params={},
    support=[(848,440),(935,448),(950,478),(958,530),(956,600),(954,645),(872,645),(862,600),(850,520)],
    extent=[(852,452),(958,456),(958,600),(950,616),(900,622),(870,606),(860,560)],
    blobs=[dict(c=[900,506],r=[44,32],a=0,w=1.0),
           dict(c=[938,536],r=[16,36],a=0,w=0.5),
           dict(c=[914,586],r=[30,36],a=0,w=0.6)])
ERASE=[[(930,960),(1060,960),(1060,1300),(930,1300)],[(820,430),(965,430),(965,720),(820,720)],[(780,1090),(845,1090),(845,1170),(780,1170)]]
PROTECT=[[(820,425),(965,425),(965,520),(951,520),(947,492),(936,470),(916,458),(895,454),(872,457),(851,465),(834,476),(820,486)],
         [(952,470),(965,470),(965,725),(948,725),(948,600),(951,520)],
         [(812,552),(832,552),(832,580),(812,580)]]
herleft=dict(name="herleft15",shape=[2496,1664],note="her-left profile (v14 final): see make_views15.py",
    areas=dict(butt=butt,shoulder=shoulder),erase=ERASE,erase_protect=PROTECT)
herright=dict(name="herright15",shape=[2496,1664],note="her-right = her-left mirrored; map = her-left's mirrored; own seeds",
    areas=dict(butt=dict(mirror_area(butt,15029),mirror_map=butt),shoulder=dict(mirror_area(shoulder,15010),mirror_map=shoulder)),
    erase=[mpts(e) for e in ERASE],erase_protect=[mpts(e) for e in PROTECT])
def j(o): return json.loads(json.dumps(o))
for v in (herleft,herright):
    with open(os.path.join(HERE,v["name"]+".json"),"w") as f: json.dump(j(v),f,indent=1)
    print("wrote",v["name"])
