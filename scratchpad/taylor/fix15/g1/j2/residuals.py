import json
t=json.load(open('G1_D1_targets.json'))
B=t['body']; G=t['garment']
tgt={'crown':B['crown']['h'],'eye':B['eye line (iris centres)']['h'],'chin':B['chin']['h'],
 'shoulder':B['shoulder top (outline where it leaves the hair)']['h'],'sleeve':B['sleeve band bottom, outer arm (clothed)']['h'],
 'nipple':B['nipple centre']['h'],'crophem':B['crop hem CF lower edge']['h'],'navel':B['navel (cavity centre)']['h'],
 'wbCF':B['waistband top CF']['h'],'button':B['button']['h'],'crotch':B['crotch (front thigh-gap apex)']['h'],
 'fold':B['gluteal fold (back cheek centre; profile under-curve meets thigh)']['h'],'knee':B['knee (patella centre)']['h'],
 'ankle':B['ankle (malleolus)']['h'],'wbSide':1390,'wbCB':1456,'apexBack':1192,'gusset':1194}
# v14 measured h (bare sole), judge-2 views table + own checks
now={
 'front':{'crown':2323,'eye':2131,'chin':1993,'shoulder':1964,'sleeve':1841,'nipple':1823,'crophem':1786,'navel':1550,'wbCF':1366,'button':1343,'crotch':1228,'knee':751,'ankle':149,'wbSide':1398,'gusset':1204},
 'back':{'crown':2329,'shoulder':1966,'sleeve':1820,'wbSide':1427,'wbCB':1458,'apexBack':1177,'fold':1160,'knee':724,'ankle':127,'gusset':1174},
 'profile':{'crown':2291,'eye':2095,'chin':1955,'shoulder':1929,'sleeve':1819,'nipple':1805,'crophem':1766,'navel':1492,'wbCF':1306,'wbSide':1391,'wbCB':1387,'fold':1082,'knee':700,'ankle':112},
}
def after(v,k,h):
    if v=='front':
        if k=='ankle': return 119
        h=h-30 if k not in ('ankle',) else h
        # torso warp (front pixel y knots 640->640, 851->876, 1058->1080, 1173->1173)
        if k=='navel': h-=25
        if k in ('wbCF','button'): h-=22
        if k=='wbSide': h=1390      # garment redraw
        if k=='gusset': h=1196      # garment: gusset up to the crotch
        return h
    if v=='back':
        if k in ('crown','shoulder'): return h-32
        if k=='sleeve': return h-32+23   # arm -32, then sleeves shortened 23 (garment)
        if k=='fold': return h+22
        if k in ('apexBack','gusset'): return 1182+(h-1160)*0.911
        if k=='wbCB': return 1182+(h-1160)*0.911
        if k=='wbSide': return 1390     # garment
        return h
    if v=='profile':
        if k=='chin': return h+6        # head rebuilt at 330 px, crown kept
        if k=='eye': return h+1
        if k=='fold': return h+100
        if k=='knee': return h+20
        if k=='wbCB': return 1456       # garment (RULES L-G1)
        return h
rows=[]
for v,d in now.items():
    for k,h in d.items():
        a=after(v,k,h)
        rows.append((v,k,h,tgt[k],h-tgt[k],round(a),round(a-tgt[k])))
for r in rows: print('%-8s %-9s now %5d  tgt %5d  d_now %+4d   after %5d  d_after %+4d'%r)
