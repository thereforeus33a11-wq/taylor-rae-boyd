import re,sys,os
RX=re.compile(r"(do not edit|don't edit|read[- ]only|change nothing|never change|never edit|do not change|don't change|\[LOCKED\]|\bLOCKED\b|\blocked\b|hard rule|hard line|HELD LINE|held line|not up for a vote|must not|quarantin|never share|never shown|do not share|don't share|never overwrite|never delete|do not delete|don't delete|do not paste|don't paste|\bRETIRED\b|\bretired\b|superseded|obsolete|not canon|NOT CANON|NOT USED|not yet his|work in progress|\bWIP\b|draft for your review|for the record|disclaimer|\bwarning|\bcaution|did not pass|not approved|not yet approved|needs your OK|adult gate|could read under|read(s)? young|borderline|nudes? (stay|stays|are) off|stays? off|on hold|not his look|withheld|do not use|don't use|never use|never reused|never fed|IMPORTANT|NOTE:)", re.I)
for p in sys.argv[1:]:
    try: lines=open(p,errors='replace').read().splitlines()
    except Exception as e: print('ERR',p,e); continue
    hits=[(i+1,l.strip()) for i,l in enumerate(lines) if RX.search(l)]
    print(f"## {p} ({len(lines)}L) hits={len(hits)}")
    for i,l in hits[:8]:
        m=RX.search(l); s=max(0,m.start()-70); print(f"   L{i}: ...{l[s:m.end()+90]}")
