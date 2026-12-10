# Write MY copy of the back view's freckle areas (fmaps/back.json) from the shared maps/back.json, changing only
# lobes (blobs), extent, support and the 'upper' stat polygon. Seeds, kinds, params, fold, cleft, erase polygons unchanged.
import json, sys, copy
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back'
v=json.load(open(FR+'/maps/back.json'))
MX=1662   # her-right = mirror x' = 1662 - x (the shared json's own mirror)
L=v['areas']['butt_herleft']; R=v['areas']['butt_herright']
# her-left buttock: round lobes centred ON the tan line (their iso-lines cross it), no diagonal chain along it;
# irregular lobes up the outer and inner cheek; a broad light sprinkle over the whole top.
L['blobs']=[
 dict(c=[648,1092],r=[82,72],a=0,w=1.0),            # lower-outer curve (dense core, round)
 dict(c=[606,1050],r=[30,44],a=70,w=0.6),           # up the outer cheek
 dict(c=[774,1206],r=[44,42],a=0,w=0.62),           # inner lower curve by the cleft end
 dict(c=[714,1134],r=[38,40],a=-20,w=0.42),         # mid-cheek patch ABOVE the line (breaks the sash)
 dict(c=[772,1062],r=[34,52],a=12,w=0.16),          # inner-upper blotch
 dict(c=[664,1008],r=[40,26],a=-15,w=0.15),         # outer-upper blotch
 dict(c=[708,1068],r=[118,80],a=20,w=0.08,p=1.4),   # broad wash
 dict(c=[724,975],r=[150,48],a=0,w=0.075,p=1.3),    # light sprinkle over the whole top
]
R['blobs']=[
 dict(c=[MX-646,1100],r=[80,70],a=0,w=1.0),
 dict(c=[MX-608,1046],r=[30,46],a=-74,w=0.6),
 dict(c=[MX-770,1204],r=[46,42],a=0,w=0.62),
 dict(c=[MX-724,1122],r=[38,38],a=25,w=0.34),
 dict(c=[MX-760,1048],r=[30,50],a=-8,w=0.17),
 dict(c=[MX-676,1012],r=[44,24],a=10,w=0.14),
 dict(c=[MX-708,1068],r=[118,80],a=-20,w=0.08,p=1.4),
 dict(c=[MX-716,978],r=[150,48],a=0,w=0.072,p=1.3),
]
# extent: up to the top of the buttock (the support's top, y 940), with an irregular top edge
L['extent']=[[555,968],[598,952],[650,946],[700,955],[752,944],[800,952],[845,960],[845,1215],[805,1238],[740,1248],[680,1244],[630,1230],[592,1205],[560,1172]]
R['extent']=[[MX-x,y] for x,y in [[555,962],[596,950],[646,958],[704,946],[756,954],[802,946],[845,956],[845,1215],[805,1238],[740,1248],[680,1244],[630,1230],[592,1205],[560,1172]]]
# support: top edge just under the clothed waistband's top edge (+3 px), so no dot sits on the pale waist strip that
# the clothed image shows above the waistband (it would line up along the waistband); the rest of the support unchanged
L['support']=[[552,1000],[612,996],[635,983],[660,971],[685,963],[710,957],[735,954],[760,952],[800,951]]+L['support'][2:]
R['support']=[[1110,1000],[1050,996],[1027,983],[1002,968],[977,964],[952,958],[927,954],[902,951],[862,951]]+R['support'][2:]
# 'upper' stat polygon = the true top of the buttock, y 940-1000, full cheek width
L['upper']=[[560,940],[828,940],[828,1000],[560,1000]]
R['upper']=[[MX-x,y] for x,y in L['upper']]
# shoulders: the exposed upper-arm lobe as strong as the covered shoulder top
SL=v['areas']['shoulder_herleft']; SR=v['areas']['shoulder_herright']
for S in (SL,SR):
    S['blobs'][-1]['w']=float(sys.argv[1]) if len(sys.argv)>1 else 0.8
    S['blobs'][-1]['r']=[34,52]
# her-left shoulder support: right edge 3-5 px inside the hair-edge line (traced on the clean image), so no dot can sit
# on the hair strand next to it (one did, at 671,663). The old edge cut up to 14 px into the hair at y 640-716.
SL['support']=[[560,430],[700,430],[712,446],[707,480],[700,520],[692,560],[681,600],[669,640],[659,680],[651,716],[560,716]]
json.dump(v,open(D+'/fmaps/back.json','w'),indent=1)
print('written')
