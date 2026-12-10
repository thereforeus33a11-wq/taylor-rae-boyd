import json
from PIL import Image, ImageDraw
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/'
T=[
 dict(id='ribcage_edge',status='missing',kind='line',imgs='both',pts=[(986,690),(981,708),(974,728),(966,748),(957,764)],peak=1.5),
 dict(id='serratus_hint_existing',status='ok',kind='line',imgs='both',pts=[(868,691),(886,712),(905,734)],peak=1.4),
 dict(id='serratus_hint_2_optional',status='weak',kind='line',imgs='both',pts=[(872,742),(882,753),(893,764)],peak=1.0),
 dict(id='side_abdomen_oblique_existing',status='ok',kind='line',imgs='both',pts=[(934,872),(940,920),(948,980),(956,1040),(957,1060)],peak=1.8),
 dict(id='hipV_groin_crease_existing',status='ok',kind='line',imgs='bare (clothed above waistband to y1039)',pts=[(957,1020),(962,1070),(968,1120),(975,1150),(982,1168)],peak=2.3),
 dict(id='hip_side_form',status='weak',kind='shade',imgs='bare',poly=[(880,1000),(925,1000),(930,1060),(928,1130),(935,1185),(905,1195),(895,1130),(885,1060)],strength=0.18),
 dict(id='buttock_form_pale',status='weak',kind='shade',imgs='bare',poly=[(668,1040),(700,1020),(712,1060),(690,1120),(675,1180),(655,1200),(648,1130),(652,1075)],strength=0.15),
 dict(id='gluteal_fold',status='weak',kind='line',imgs='both',pts=[(697.5,1297.5),(707,1295.5),(718,1292.5),(729,1289),(737,1286.5)],peak=2.4),
 dict(id='buttock_under_curve',status='weak',kind='shade',imgs='both',poly=[(698,1296),(718,1292),(737,1286),(748,1281),(745,1268),(728,1272),(712,1277),(700,1283)],strength=0.22),
 dict(id='thigh_outer_groove',status='missing',kind='line',imgs='both',pts=[(812,1340),(806,1420),(802,1500),(800,1565)],peak=1.2),
 dict(id='thigh_above_knee_vastus',status='missing',kind='line',imgs='both',pts=[(803,1572),(818,1592),(836,1606)],peak=1.1),
 dict(id='knee_back_crease',status='weak',kind='line',imgs='both',pts=[(757,1622),(756,1645),(754,1670),(752,1693)],peak=1.4),
 dict(id='knee_hamstring_flick',status='weak',kind='line',imgs='both',pts=[(733,1692),(738,1687),(744,1682)],peak=1.0),
 dict(id='kneecap_lower_edge',status='weak',kind='line',imgs='both',pts=[(832,1683),(835,1703),(840,1722),(846,1734)],peak=1.3),
 dict(id='kneecap_upper_arc_optional',status='missing',kind='line',imgs='both',pts=[(849,1630),(858,1620),(872,1615)],peak=1.0),
 dict(id='calf_lateral_groove',status='missing',kind='line',imgs='both',pts=[(774,1762),(770,1850),(763,1950),(754,2060)],peak=1.1),
 dict(id='calf_gastrocnemius_lower_edge',status='missing',kind='line',imgs='both',pts=[(697,1995),(715,1978),(732,1968)],peak=1.0),
 dict(id='ankle_bone_existing',status='ok',kind='line',imgs='both',pts=[(741,2230),(748,2255),(756,2280),(760,2297)],peak=1.2),
 dict(id='achilles_edge_optional',status='weak',kind='line',imgs='both',pts=[(727,2140),(729,2190),(732,2235)],peak=0.9),
 dict(id='elbow_existing',status='ok',kind='line',imgs='both',pts=[(734,785),(736,800),(738,817)],peak=1.6),
 dict(id='deltoid_insertion_optional',status='missing',kind='line',imgs='both',pts=[(788,610),(793,625),(799,640)],peak=1.0),
 dict(id='collarbone_profile_optional',status='weak',kind='line',imgs='bare',pts=[(862,503),(882,508),(903,515)],peak=1.2),
 dict(id='lumbar_curve',status='n/a hidden by forearm',kind='note',imgs='both',pts=[(722,850),(724,930),(729,990)]),
 dict(id='shoulder_blade',status='n/a hidden by hair',kind='note',imgs='both',box=(593,480,720,880)),
 dict(id='mons_contour_tuft',status='ok (tuft weak: no wisp past contour)',kind='note',imgs='bare',pts=[(1000,1030),(996,1100),(988,1150),(983,1175)]),
 dict(id='navel_notch',status='ok',kind='note',imgs='both',box=(990,880,1004,906)),
]
for t in T:
    for k in ('pts','poly'):
        if k in t: t[k+'_herleft_mirror']=[(1663-x,y) for x,y in t[k]]
json.dump(T,open('herright_census_targets.json','w'),indent=1)
col={'missing':(230,0,0),'weak':(255,140,0),'ok':(0,170,0)}
for kind in ['bare','clothed']:
    im=Image.open(V+'%s_v14.png'%kind).convert('RGB'); d=ImageDraw.Draw(im)
    for i,t in enumerate(T):
        c=col.get(t['status'].split()[0],(120,120,120))
        if kind=='clothed' and t['imgs']=='bare': continue
        if 'pts' in t: d.line(t['pts'],fill=c,width=3); x,y=t['pts'][0]
        elif 'poly' in t: d.polygon(t['poly'],outline=c); x,y=t['poly'][0]
        else: b=t['box']; d.rectangle(b,outline=c); x,y=b[0],b[1]
        d.text((x+6,y-4),str(i),fill=c)
    im.crop((560,460,1100,2420)).save('targets_v14_%s.png'%kind)
    im.crop((600,600,1050,1350)).resize((900,1500)).save('targets_v14_%s_torso_2x.png'%kind)
print(len(T))
