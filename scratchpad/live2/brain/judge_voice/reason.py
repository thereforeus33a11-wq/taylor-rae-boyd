import re
BL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/brain/blind/'
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/brain/judge_voice/'
SPEC = re.compile(r"\b(the user|the assistant|let me|I should|we need to|the request|respond|note that|it seems|based on|in summary|key point|clarify|ensure|make sure|double-check)\b", re.I)
LIST = re.compile(r"(^\s*([-*•]|\d+[.)])\s)|(^\s*#)|(\*\*)", re.M)
for L in 'ABCDEFGH':
    txt = open(BL+L+'.md').read()
    secs = re.split(r"\n## ", txt)[1:]
    n=0; spec=0; listy=0; words=[]; out=[]
    for s in secs:
        title = s.split('\n',1)[0]
        for m in re.finditer(r"### reply (\d+)(.*?)(?=### reply|\Z)", s, re.S):
            d = re.search(r"<details>.*?```\n(.*?)```\s*</details>", m.group(2), re.S)
            if d:
                r = d.group(1).strip(); n+=1
                words.append(len(r.split()))
                if SPEC.search(r): spec+=1
                if LIST.search(r): listy+=1
                out.append(f'#### {title} r{m.group(1)}\n{r}\n')
    open(OUT+L+'_reasoning.txt','w').write('\n'.join(out))
    words.sort()
    print(L, 'reasoning blocks', n, 'with spec-banned', spec, 'listy', listy, 'median words', words[len(words)//2] if words else 0)
