import json, hl
from PIL import Image, ImageDraw
T=[
 {'id':'gluteal_fold_crease','status':'weak','kind':'line','imgs':'both','pts':[[967,1297],[958,1296],[948,1295],[939,1293],[932,1291]],'peak_fwhm':1.9,'core_rgb':[95,45,32],'note':'taper to 0 at x932 (fingertips); darkest at notch end'},
 {'id':'buttock_undercurve_rim','status':'missing','kind':'band','imgs':'both','pts':[[969,1291],[960,1290],[950,1289],[941,1289]],'width':2.5,'rgb':[180,151,152],'note':'continue the inner rim band along the fold, fade to 0'},
 {'id':'fold_shadow_thigh_top','status':'weak','kind':'shade','imgs':'both','poly':[[966,1299],[945,1298],[936,1295],[945,1303],[966,1305]],'ratio':[0.91,0.82,0.79]},
 {'id':'back_of_knee_crease','status':'weak','kind':'line','imgs':'both','pts':[[899,1626],[900,1648],[902,1670],[905,1690]],'peak_fwhm':1.5,'core_rgb':[90,40,28],'note':'ink core inside existing soft wedge'},
 {'id':'back_of_knee_tendon_tick','status':'weak','kind':'line','imgs':'both','pts':[[929,1703],[924,1692],[919,1684]],'peak_fwhm':1.3},
 {'id':'kneecap_accent_back','status':'weak','kind':'line','imgs':'both','pts':[[829,1693],[826,1712],[822,1730],[817,1748]],'peak_fwhm':1.5},
 {'id':'kneecap_accent_front','status':'weak','kind':'line','imgs':'both','pts':[[793,1708],[796,1725],[800,1742],[804,1754]],'peak_fwhm':1.2,'note':'lighter; start below band-aid edge'},
 {'id':'rib_margin','status':'weak','kind':'line','imgs':'both','pts':[[728,780],[742,808],[754,832],[764,846]],'peak_fwhm':1.3,'note':'light; OG style, never in earlier herleft versions'},
 {'id':'thigh_back_line','status':'missing','kind':'line','imgs':'both','pts':[[940,1318],[933,1400],[923,1480],[912,1560]],'peak_fwhm':1.2,'note':'OG 05b4 only; low priority, faint, broken'},
 {'id':'achilles_hollow','status':'missing','kind':'shade','imgs':'both','pts':[[938,2195],[942,2240],[945,2282]],'width':6,'ratio':[0.94,0.90,0.88],'note':'OG p3 only; low priority'},
 {'id':'tuft_past_contour','status':'weak','kind':'hair','imgs':'bare','box':[664,1035,690,1145],'note':'spec E: a few wisps 2-6 px past the front contour'},
 {'id':'ab_hip_line','status':'ok','kind':'line','imgs':'both','pts':[[730,865],[724,900],[717,940],[711,980],[707,1010]]},
 {'id':'groin_crease','status':'ok','kind':'line','imgs':'bare','pts':[[707,1010],[705,1031],[707,1060],[709,1087],[704,1119],[697,1151],[692,1183]]},
 {'id':'serratus_line','status':'ok','kind':'line','imgs':'both','pts':[[800,686],[785,704],[766,724]]},
 {'id':'oblique_core_and_iliac_highlight','status':'ok','kind':'shade','imgs':'both','box':[740,760,860,990]},
 {'id':'navel_notch','status':'ok','kind':'line','imgs':'both','box':[662,876,676,902]},
 {'id':'ankle_malleolus','status':'ok','kind':'line','imgs':'both','pts':[[912,2234],[917,2266],[905,2295]]},
 {'id':'elbow','status':'ok','kind':'line','imgs':'both','box':[874,766,930,818]},
 {'id':'arm_front_overlap','status':'ok','kind':'line','imgs':'bare','pts':[[822,539],[826,580],[830,617]]},
]
if __name__=='__main__':
    json.dump(T,open(hl.OUT+'herleft_census_targets.json','w'),indent=1)
    col={'missing':(255,0,0),'weak':(255,150,0),'ok':(0,170,0)}
    for k in ['v14b','v14c']:
        im=Image.fromarray(hl.load(k)).copy(); d=ImageDraw.Draw(im)
        for t in T:
            c=col[t['status']]
            if 'pts' in t: d.line([tuple(p) for p in t['pts']],fill=c,width=3)
            if 'poly' in t: d.polygon([tuple(p) for p in t['poly']],outline=c)
            if 'box' in t: d.rectangle(t['box'],outline=c,width=2)
            p=t.get('pts',t.get('poly',[t.get('box',[0,0])[:2]]))[0]
            d.text((p[0]+6,p[1]-4),t['id'],fill=c)
        im.crop((560,420,1180,2420)).save(hl.OUT+'targets_on_%s.png'%k)
