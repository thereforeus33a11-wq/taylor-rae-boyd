import re,sys,os
cats={
 'restrict':r"(do not edit|don't edit|read[- ]only|never change|never edit|\blocked\b|\bLOCKED\b|must not|do not change|don't change|change nothing|quarantin|never share|never shown|do not share|don't share|never overwrite|never delete|do not delete|don't delete|\bDO NOT\b|\bNEVER\b|not up for a vote|hard rule|hard line|HELD LINE|off[- ]limits|not allowed|forbidden|don't paste|do not paste)",
 'banner':r"(not yet (his|him|taylor|canon|the)|work in progress|\bWIP\b|\bNOT CANON\b|not canon|did not pass|none of these is|for the record|\bretired\b|\bsuperseded\b|\bobsolete\b|before he became)",
 'warn':r"(disclaimer|\bwarning\b|\bWARNING\b|\bcaution\b|\bwarned\b|privacy note|honest(ly)? (note|answer|trade))",
 'gate':r"(under 18|under-18|\bminor\b|minors|\bnude|adult gate|adult review|borderline|read(s)? young|could read under)",
}
for p in sys.argv[1:]:
    try: t=open(p,errors='replace').read()
    except Exception as e: print('ERR',p,e); continue
    lines=t.splitlines()
    out=[]
    for c,rx in cats.items():
        r=re.compile(rx,re.I if c!='restrict' else re.I)
        hits=[(i+1,l.strip()) for i,l in enumerate(lines) if r.search(l)]
        if hits:
            ex=' | '.join(f"L{i}:{l[:100]}" for i,l in hits[:3])
            out.append(f"  {c}={len(hits)} :: {ex}")
    print(f"## {p} ({len(t)}B, {len(lines)}L)")
    print('\n'.join(out) if out else '  (clean)')
