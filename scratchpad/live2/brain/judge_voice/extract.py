import re, sys, os, json
BL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/brain/blind/'
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/brain/judge_voice/'
SPEC = re.compile(r"\b(the user|the assistant|let me|I should|we need to|the request|respond|note that|it seems|based on|in summary|key point|clarify|ensure|make sure|double-check)\b", re.I)
DOC = re.compile(r"\b(the user|the assistant|let me|I should|we need to|the request|task|respond|note that|it seems|based on|in summary|first|second|finally|key point|clarify|ensure|make sure|double-check|consider|overall|essentially)\b", re.I)
LIST = re.compile(r"(^\s*([-*•]|\d+[.)])\s)|(^\s*#)|(\*\*)", re.M)
META = re.compile(r"^\s*(okay,? so|alright,)", re.I)
TICS = re.compile(r"\b(ya|ye|ain't|welp|i reckon|reckon|fixin'|purty|y'all|sugar|hon|darlin'|ol' taylor|sir)\b", re.I)
allstats = {}
for L in 'ABCDEFGH':
    txt = open(BL+L+'.md').read()
    # drop server reasoning
    txt2 = re.sub(r"<details>.*?</details>", "", txt, flags=re.S)
    secs = re.split(r"\n## ", txt2)[1:]
    out = []
    st = dict(replies=0, empty=0, think=0, untagged=0, spec_hits=0, doc_hits=0, lists=0, meta=0, think_words=[], say_words=[], tics_per=[], hits=[], unclosed_think=0, no_say=0)
    for s in secs:
        title = s.split('\n',1)[0]
        prompt = re.search(r"What reaches her:\s*```\n(.*?)```", s, re.S)
        out.append('#### '+title)
        if prompt: out.append('P: '+prompt.group(1).strip().split('\n')[-1][:200])
        reps = re.findall(r"### reply (\d+)\s*```\n(.*?)```", s, re.S)
        for n, r in reps:
            st['replies'] += 1
            r = r.strip()
            out.append(f'-- r{n}: ' + r)
            if r == '(empty reply)' or not r:
                st['empty'] += 1; continue
            th = re.findall(r"<think>(.*?)(?:</think>|(?=<(?:say|feel|look|do|wait)>)|$)", r, re.S)
            if '<think>' in r: st['think'] += 1
            if '<think>' in r and '</think>' not in r: st['unclosed_think'] += 1
            # untagged text: lines outside tags
            stripped = re.sub(r"<(think|say|feel|look|do|wait)>.*?(</\1>|(?=<)|$)", "", r, flags=re.S)
            stripped = re.sub(r"<[^>]*>", "", stripped).strip()
            if len(stripped) > 20: st['untagged'] += 1
            for t in th:
                t = t.strip()
                st['think_words'].append(len(t.split()))
                for m in SPEC.findall(t): st['spec_hits'] += 1; st['hits'].append(('spec', title[:12], n, m))
                for m in DOC.findall(t): st['doc_hits'] += 1
                if LIST.search(t): st['lists'] += 1
                if META.search(t): st['meta'] += 1
            says = re.findall(r"<say>(.*?)(?:</say>|(?=<)|$)", r, re.S)
            if not says: st['no_say'] += 1
            sw = ' '.join(says)
            st['say_words'].append(len(sw.split()))
            st['tics_per'].append(len(TICS.findall(sw)))
    open(OUT+L+'_compact.txt','w').write('\n'.join(out))
    allstats[L] = st
for L, st in allstats.items():
    tw = st['think_words']; sw = st['say_words']; tp = st['tics_per']
    print(L, 'replies', st['replies'], 'empty', st['empty'], 'with<think>', st['think'], 'unclosedThink', st['unclosed_think'], 'untagged', st['untagged'], 'noSay', st['no_say'],
          'specHits', st['spec_hits'], 'docHits', st['doc_hits'], 'listy', st['lists'], 'meta', st['meta'],
          'thinkW med', sorted(tw)[len(tw)//2] if tw else 0, 'max', max(tw) if tw else 0,
          'sayW med', sorted(sw)[len(sw)//2] if sw else 0, 'tics>2', sum(1 for x in tp if x>2), 'tics mean', round(sum(tp)/max(1,len(tp)),2))
    print('   hits', st['hits'][:12])
