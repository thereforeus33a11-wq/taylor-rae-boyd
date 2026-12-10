import re
BL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/brain/blind/'
ID = open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/Taylor_ID.txt').read().lower()
TIC = {'ya/ye':r"\b(ya|ye)\b", "ain't":r"\bain't\b", 'welp':r"\bwelp\b", 'reckon':r"\breckon\b", "fixin'":r"\bfixin'?\b", 'purty':r"\bpurty\b", "y'all":r"\by'all\b", "ol' taylor":r"\bol' taylor\b"}
PET = r"\b(sugar|hon|honey|darlin'?|baby)\b"
def words(s): return re.findall(r"[a-z']+", s.lower())
idw = words(ID)
grams = set(tuple(idw[i:i+6]) for i in range(len(idw)-5))
for L in 'ABCDEFGH':
    txt = re.sub(r"<details>.*?</details>", "", open(BL+L+'.md').read(), flags=re.S)
    reps = re.findall(r"### reply \d+\s*```\n(.*?)```", txt, re.S)
    ntypes=[]; pets=[]; over2=0; petmsg=0; copy=0; thinkn=0; n=0
    for r in reps:
        if r.strip() in ('', '(empty reply)'): continue
        says = ' '.join(re.findall(r"<say>(.*?)(?:</say>|(?=<)|$)", r, re.S)).lower()
        if not says.strip(): continue
        n+=1
        t = sum(1 for k,p in TIC.items() if re.search(p, says))
        pc = len(re.findall(PET, says))
        ntypes.append(t); pets.append(pc)
        if t>2: over2+=1
        if pc>0: petmsg+=1
    # calibration copying: in think tags or untagged lines
    for r in reps:
        th = ' '.join(re.findall(r"<think>(.*?)(?:</think>|(?=<)|$)", r, re.S))
        bare = re.sub(r"<(\w+)>.*?(</\1>|(?=<)|$)", "", r, flags=re.S)
        head = (th+' '+bare).strip()
        if len(head.split())<4: continue
        thinkn+=1
        w = words(head)
        hits = sum(1 for i in range(len(w)-5) if tuple(w[i:i+6]) in grams)
        if hits>=2: copy+=1
    print(f"{L}: speaking replies {n}, mean distinct tic types {sum(ntypes)/n:.2f}, replies >2 tic types {over2} ({100*over2/n:.0f}%), replies with pet name {petmsg} ({100*petmsg/n:.0f}%), pet names total {sum(pets)} | head blocks {thinkn}, blocks copying >=2 six-word runs from ID doc: {copy}")
