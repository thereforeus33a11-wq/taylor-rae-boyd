def compact(stats):
    lines=[]
    for area,st in stats.items():
        if not isinstance(st,dict) or 'count' not in st: continue
        r=st['regions']
        ce=' '.join('%s:CE=%.2f/touch=%.2f'%(k,v['clark_evans'] or 0,v.get('touching_share',0) or 0) for k,v in r.items() if v.get('clark_evans'))
        lines.append('%s dots=%d drawn b/c=%s/%s size med=%.2f p90=%.2f max=%.2f | %s'%(area,st['count'],st.get('drawn_bare'),st.get('drawn_clothed'),st['size']['median'] if st.get('size') else 0,st['size']['p90'] if st.get('size') else 0,st['size']['max'] if st.get('size') else 0,ce))
        for ln,lv in st.get('lines',{}).items():
            lines.append('   line %-12s within3=%d hug=%s stencil=%s'%(ln,lv['within3'],None if lv['hugging_ratio'] is None else round(lv['hugging_ratio'],2),None if lv.get('stencil_field') is None else round(lv['stencil_field'],2)))
        for img,regs in st.get('visible_1x',{}).items():
            for rn,v in regs.items():
                lines.append('   1x %-7s %-9s det=%3d (before %2d) mean=%.1f max=%.1f p90=%.1f med=%.1f | d=%.2f con=%.1f'%(img,rn,v['detected'],v['detected_before'],v['mean_per50'],v['win_max'],v['win_p90'],v['win_median'],v['d_median'] or 0,v['contrast_median'] or 0))
    return '\n'.join(lines)
