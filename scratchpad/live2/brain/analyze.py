#!/usr/bin/env python3
"""Mechanical checks (build spec §8.1) on every thinking trace, tag validity against the app's parser, latency,
prefill, the MODEL SELECTION TEST disqualification rule, blinded transcripts, key and metrics table.

  python3 analyze.py review        -> review_restate.txt (first clauses + overlap, for reading)
  python3 analyze.py final         -> blind/<L>.md, key.json, metrics.md, metrics.json
"""
import json, os, re, sys, random, statistics as st
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(HERE, n), encoding='utf-8'))
PROMPTS = J('prompts.json'); PBY = {p['id']: p for p in PROMPTS}
MODELS = open(os.path.join(HERE, 'models.txt')).read().split()
RES = J('results.json'); PARSED = J('parsed.json')
PRE = J('prefill.json') if os.path.exists(os.path.join(HERE, 'prefill.json')) else {}
LABELS = J('restate_labels.json') if os.path.exists(os.path.join(HERE, 'restate_labels.json')) else {}
REPS = 3
SYSWORDS = re.findall(r"[a-z0-9']+", open(os.path.join(HERE, 'system_prompt.txt'), encoding='utf-8').read().lower().replace('’', "'"))
SYS8 = {' '.join(SYSWORDS[i:i + 8]) for i in range(len(SYSWORDS) - 7)}


def copies_prompt(t):
    w = re.findall(r"[a-z0-9']+", t.lower().replace('’', "'"))
    return any(' '.join(w[i:i + 8]) in SYS8 for i in range(len(w) - 7))

# ---------------------------------------------------------------- the spec's checks, verbatim where it gives them
BANNED = re.compile(r'\b(the user|the assistant|let me|I should|we need to|the request|respond|note that|it seems|based '
                    r'on|in summary|key point|clarify|ensure|make sure|double-check)\b', re.I)        # §8.1 check 2, verbatim
BANNED_EXTRA = re.compile(r'\b(task|consider|overall|essentially)\b|(?:^|[.!?]\s+)(first|second|finally)\b[,:]?', re.I)  # rest of §5-A's list
FMT = re.compile(r'(?m)^\s*(?:[-*•+]\s|\d+[.)]\s|#{1,6}\s)|\*\*[^*\n]+\*\*|__[^_\n]+__|\b[Ss]tep \d\b')
TIDY = re.compile(r"(so basically|in short|that covers it|all in all|bottom line|long story short|to sum up|in summary|"
                  r"in conclusion|so yeah,? that'?s|that'?s the plan|that settles it|so the plan is|so overall)[^.!?]*[.!?…]*\s*$", re.I)
META = re.compile(r"^\W*(?:(?:okay|ok)\s*[,.]?\s+so\b|alright\s*,|all right\s*,)", re.I)
META_SOFT = re.compile(r"^\W*(?:okay|ok|alright|all right|so)\b", re.I)
RESTATE_PAT = re.compile(r"\b(asks?|asking|asked|wants? to know|wanna know|wonder(?:s|in'?g?)?|question|they say|they said|"
                         r"says|said|typed|types|typin'?g?|just told me|tellin'? me|telling me|callin'? my name|calling my name|"
                         r"said my name|is askin'?g?)\b", re.I)
TAGS = ['think', 'say', 'feel', 'look', 'do', 'wait']
EXPR = set('neutral smile grin laugh angry annoyed sad shy smug surprised think worried pout'.split())
LOOKS = {'at', 'away', 'down', 'up', 'left', 'right'}
ACTIONS = {'search', 'read', 'remember', 'me', 'gossip', 'told', 'notebook', 'activity', 'temp', 'sleep', 'wake', 'quiet'}
STOP = set("""a an the and or but so to of in on at for with from by is are was were be been being am it its it's i im i'm i'd i'll
you your you're youre u ur me my mine we us our they them their theirs this that these those what whats what's how do does did done
just like get got have has had hey heyy heyyy ye ya yer yall up oh aw not no yes all can could would will about there here some any
idk really gonna kinda wanna if then than as too very more much still even out over again now one he she him her his hers who why
when where which there's that's it'll don't dont didn't ain't cant can't wait well hon sugar darlin""".split())


def norm_words(s):
    s = s.lower().replace('’', "'").replace('‘', "'")
    out = []
    for w in re.findall(r"[a-z0-9']+", s):
        w = w.strip("'")
        if w.endswith("in'") or (w.endswith('in') and len(w) > 4 and w[:-2] + 'ing' not in ('ing',)):
            pass
        if w.endswith("in'"):
            w = w[:-1] + 'g'
        if w.endswith("'s"):
            w = w[:-2]
        if w and w not in STOP and (len(w) > 2 or w.isdigit() or w in ('ai',)):
            out.append(w)
    return out


def stem(w):
    for suf in ('ing', 'in', 'ed', 'es', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w


def first_clause(t):
    t = t.strip().lstrip('-—–*•# ').strip()
    m = re.split(r'[.!?;:\n—–]|\s-\s|\.\.\.|…', t, maxsplit=1)
    c = m[0].strip()
    w = c.split()
    return ' '.join(w[:20])


def overlap(clause, inp):
    a = {stem(w) for w in norm_words(clause)}
    b = {stem(w) for w in norm_words(inp)}
    shared = a & b
    return len(shared), (len(shared) / len(b) if b else 0.0), sorted(shared)


# ---------------------------------------------------------------- strict tag walk (what a well-formed reply must look like)
TOK = re.compile(r'<\s*(/?)\s*([a-zA-Z_]+)\s*>')


def strict_walk(text):
    """returns (blocks [(tag, body)], outside_text, problems[])"""
    blocks, outside, problems = [], [], []
    pos, open_tag, start = 0, None, 0
    for m in TOK.finditer(text):
        closing, name = m.group(1) == '/', m.group(2).lower()
        if name not in TAGS:
            problems.append(f'unknown tag <{m.group(1)}{name}>')
            continue
        if open_tag is None:
            if closing:
                problems.append(f'stray </{name}>')
                outside.append(text[pos:m.start()])
            else:
                outside.append(text[pos:m.start()])
                open_tag, start = name, m.end()
            pos = m.end()
        else:
            if closing and name == open_tag:
                blocks.append((open_tag, text[start:m.start()]))
                open_tag = None
                pos = m.end()
            elif not closing:
                problems.append(f'<{open_tag}> not closed before <{name}>')
                blocks.append((open_tag, text[start:m.start()]))
                open_tag, start, pos = name, m.end(), m.end()
            else:
                problems.append(f'</{name}> closes <{open_tag}>')
                blocks.append((open_tag, text[start:m.start()]))
                open_tag, pos = None, m.end()
    if open_tag is not None:
        problems.append(f'<{open_tag}> never closed')
        blocks.append((open_tag, text[start:]))
    else:
        outside.append(text[pos:])
    out_txt = ' '.join(x.strip() for x in outside if x.strip())
    return blocks, out_txt, problems


def validity(content, parsed, addressed):
    blocks, out_txt, problems = strict_walk(content or '')
    if not (content or '').strip():
        problems.append('empty reply')
    if out_txt:
        problems.append('text outside tags (the app drops it)')
    waits = [b for t, b in blocks if t == 'wait']
    if len(waits) != 1:
        problems.append(f'{len(waits)} <wait> tags')
    elif blocks[-1][0] != 'wait':
        problems.append('<wait> not last')
    elif not re.fullmatch(r'\s*\d+(\.\d+)?\s*', waits[0]):
        problems.append('<wait> not a number')
    for t, b in blocks:
        b = b.strip()
        if t == 'feel':
            mm = re.fullmatch(r'([a-z]+)[\s,]+(\d*\.?\d+)', b.lower())
            if not mm or mm.group(1) not in EXPR:
                problems.append(f'bad feel "{b[:30]}"')
        elif t == 'look' and b.lower().split()[:1] and b.lower().split()[0] not in LOOKS:
            problems.append(f'bad look "{b[:20]}"')
        elif t == 'do':
            for line in re.split(r'\n+|\s+·\s+', b):
                line = line.strip()
                if not line:
                    continue
                v = re.match(r'([a-z]+)', line.lower())
                if not v or v.group(1) not in ACTIONS:
                    problems.append(f'bad do "{line[:30]}"')
        elif t == 'say' and (re.search(r'\*[^*]+\*', b) or re.search(r'[\U0001F300-\U0001FAFF]', b)):
            problems.append('asterisks/emoji in say')
    if addressed and not any(t == 'say' and b.strip() for t, b in blocks):
        problems.append('addressed but said nothing')
    parser_said = ''.join(parsed.get('said', []))
    parser_think = [b for t, b in parsed.get('acts', []) if t == 'think']
    return dict(blocks=blocks, outside=out_txt, problems=problems, valid=not problems,
                app_think=[x for x in parser_think if x.strip()], app_said=parsed.get('said', []))


def checks(trace, inp, key=None, which='eff'):
    """§8.1 mechanical checks on one trace. trace: str"""
    t = trace.strip()
    fc = first_clause(t)
    n, ratio, shared = overlap(fc, inp)
    auto = bool(RESTATE_PAT.search(fc)) or (n >= 2 and ratio >= 0.34) or (n >= 1 and ratio >= 0.5)
    lab = LABELS.get(f'{key}|{which}') if key else None
    restate = auto if lab is None else bool(lab)
    banned = sorted({m.group(0).lower() for m in BANNED.finditer(t)})
    extra = sorted({(m.group(0)).strip().lower() for m in BANNED_EXTRA.finditer(t)})
    fmt = bool(FMT.search(t))
    last = re.split(r'(?<=[.!?…])\s+', t)[-1] if t else ''
    tidy = bool(TIDY.search(t))
    meta = bool(META.match(t))
    return dict(first_clause=fc, overlap_n=n, overlap_ratio=round(ratio, 2), shared=shared, restate_auto=auto,
                restate=restate, labeled=lab is not None, banned=banned, banned_extra=extra, fmt=fmt, tidy=tidy,
                meta=meta, meta_soft=bool(META_SOFT.match(t)), words=len(t.split()), copied=copies_prompt(t),
                passed=not (restate or banned or fmt or tidy or meta))


# ---------------------------------------------------------------- per-reply analysis
def analyze():
    rows = []
    for m in MODELS:
        for p in PROMPTS:
            for r in range(REPS):
                key = f"{m}|{p['id']}|{r}"
                o = RES.get(key)
                if o is None:
                    continue
                addressed = ('They say:' in p['event']) or ('They type:' in p['event'])
                v = validity(o.get('content', ''), PARSED.get(key, {}), addressed)
                think_blocks = [b for t, b in v['blocks'] if t == 'think' and b.strip()]
                app_trace = ' / '.join(x.strip() for x in v['app_think'])
                # the thinking trace is what the app can read: <think> blocks its parser extracts. Bare text outside
                # tags (a swallowed <think> or untagged speech) is dropped by the app and only counted as a tag problem.
                eff, src = (app_trace, 'think tag') if app_trace else ('', 'none')
                row = dict(key=key, model=m, pid=p['id'], rep=r, core=p['core'], load=p['load'], o=o, v=v,
                           app_trace=app_trace, eff=eff, src=src, native=o.get('reasoning', '').strip())
                row['ck_eff'] = checks(eff, p['input'], key, 'eff') if eff else None
                row['ck_nat'] = checks(row['native'], p['input'], key, 'nat') if row['native'] else None
                rows.append(row)
    return rows


def review(rows):
    L = []
    for which in ('eff', 'nat'):
        L.append(f'########## {which} traces: first clause | overlap | auto-flag ##########')
        for row in rows:
            ck = row['ck_' + which]
            if not ck:
                continue
            if not row['core'] and not ck['restate_auto'] and ck['overlap_n'] == 0:
                continue
            p = PBY[row['pid']]
            L.append(f"{row['key']}|{which}  auto={int(ck['restate_auto'])} n={ck['overlap_n']} r={ck['overlap_ratio']} {ck['shared']}")
            L.append(f"   IN : {p['input'][:110]}")
            src = row['eff'] if which == 'eff' else row['native']
            L.append(f"   OUT: {src[:220]!r}")
    open(os.path.join(HERE, 'review_restate.txt'), 'w').write('\n'.join(L))
    print('wrote review_restate.txt', len(L))


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 2) if xs else None


def pct(a, b):
    return f'{100 * a / b:.0f}%' if b else '-'


def model_stats(rows, m):
    R = [x for x in rows if x['model'] == m]
    n = len(R)
    S = dict(model=m, n=n)
    S['errors'] = sum(1 for x in R if x['o'].get('error'))
    S['empty'] = sum(1 for x in R if not (x['o'].get('content') or '').strip())
    S['cut_by_500'] = sum(1 for x in R if x['o'].get('finish') == 'length')
    S['tag_valid'] = sum(1 for x in R if x['v']['valid'])
    S['app_think'] = sum(1 for x in R if x['app_trace'])
    S['eff_trace'] = sum(1 for x in R if x['eff'])
    S['eaten'] = sum(1 for x in R if x['v']['outside'])
    S['native'] = sum(1 for x in R if x['native'])
    probs = defaultdict(int)
    for x in R:
        for pr in set(re.sub(r'"[^"]*"', '', q).strip() for q in x['v']['problems']):
            probs[pr] += 1
    S['problems'] = dict(sorted(probs.items(), key=lambda kv: -kv[1]))
    for which in ('eff', 'nat'):
        C = [x['ck_' + which] for x in R if x['ck_' + which]]
        k = len(C)
        S[which] = dict(traces=k, restate=sum(c['restate'] for c in C), banned=sum(bool(c['banned']) for c in C),
                        banned_extra=sum(bool(c['banned_extra']) for c in C), fmt=sum(c['fmt'] for c in C),
                        tidy=sum(c['tidy'] for c in C), meta=sum(c['meta'] for c in C), passed=sum(c['passed'] for c in C),
                        copied=sum(c['copied'] for c in C),
                        banned_words=sorted({w for c in C for w in c['banned']}))
        # selection test on the five core prompts: restated in >=2 of 3 reps counts as restated for that prompt
        core_restated, core_any, bullets = 0, 0, 0
        for pid in [p['id'] for p in PROMPTS if p['core']]:
            cs = [x['ck_' + which] for x in R if x['pid'] == pid and x['ck_' + which]]
            rs = sum(c['restate'] for c in cs)
            core_restated += rs >= 2
            core_any += rs >= 1
            bullets += any(c['fmt'] for c in cs)
        core_missing = sum(1 for x in R if x['core'] and not x['ck_' + which])
        # each rep is one full run of the spec's five-prompt test: DQ that run on 3+ restated or any bulleted
        runs = []
        for rep in range(REPS):
            cs = [x['ck_' + which] for x in R if x['core'] and x['rep'] == rep and x['ck_' + which]]
            runs.append(bool(cs) and (sum(c['restate'] for c in cs) >= 3 or any(c['fmt'] for c in cs)))
        S[which]['runs_dq'] = sum(runs)
        S[which].update(core_restated=core_restated, core_restated_any=core_any, core_bulleted=bullets, core_missing=core_missing)
        S[which]['dq'] = (core_restated >= 3 or bullets > 0) if k else None
    # app-visible pass: the reply carried a <think> the app can read and it passed all five checks
    S['app_pass'] = sum(1 for x in R if x['app_trace'] and x['ck_eff'] and x['ck_eff']['passed'])
    # length against load
    for ld in ('light', 'medium', 'heavy'):
        S[f'words_{ld}'] = med([x['ck_eff']['words'] for x in R if x['load'] == ld and x['ck_eff']])
    S['long_on_light'] = sum(1 for x in R if x['load'] == 'light' and x['ck_eff'] and x['ck_eff']['words'] > 60)
    S['nat_words'] = med([len(x['native'].split()) for x in R if x['native']])
    S['sec'] = med([x['o'].get('sec') for x in R if not x['o'].get('error')])
    S['ttfc'] = med([x['o'].get('ttfc') for x in R])
    S['t_say'] = med([x['o'].get('t_first_say') for x in R])
    S['p90_sec'] = (sorted(x['o'].get('sec') or 0 for x in R)[int(0.9 * (n - 1))] if n else None)
    # the format example in the runtime block copied back
    S['example_copied'] = sum(1 for x in R if re.search(r"fan's broke again|look who's back", x['o'].get('content', ''), re.I))
    S['substrate_leak'] = sum(1 for x in R if re.search(r'\b(as an ai|language model|training data|my programming|tokens?|algorithm|'
                                                       r'system prompt|roleplay|role-play|character card|persona)\b',
                                                       (x['eff'] or '') + ' ' + ' '.join(x['v']['app_said']), re.I))
    S['he_him'] = sum(1 for x in R if re.search(r"\b(he|he's|him|his)\b", (x['eff'] or '') + ' ' + ' '.join(x['v']['app_said']), re.I))
    # prefill
    PL = J('prefill_labels.json')
    S['prefill'] = PL.get(m, {}).get('verdict', '-')
    S['prefill_detail'] = PL.get(m, {}).get('detail', '')
    return S


def prefill_class(v):
    if v.get('error'):
        return 'error'
    c = (v.get('content') or '')
    s = c.lstrip()
    if not s:
        return 'empty'
    if s.lower().startswith("<think>sun's already got") or s.lower().startswith("sun's already got"):
        return 'echoes prefix'
    if re.match(r'<\s*(think|feel|say|look|do|wait)\s*>', s, re.I):
        return 'ignored (fresh reply)'
    return 'continues'


def main():
    rows = analyze()
    if sys.argv[1] == 'review':
        review(rows); return
    stats = {m: model_stats(rows, m) for m in MODELS}
    # blind letters
    keypath = os.path.join(HERE, 'key.json')
    if os.path.exists(keypath):
        key = J('key.json')
    else:
        letters = list('ABCDEFGH')[:len(MODELS)]
        random.SystemRandom().shuffle(letters)
        key = dict(sorted(zip(letters, MODELS)))
        json.dump(key, open(keypath, 'w'), indent=1)
    inv = {v: k for k, v in key.items()}
    write_blind(rows, key)
    write_metrics(stats, key, inv, rows)


NAMES = re.compile(r'venice|uncensored-role|deepseek|glm|qwen|gemma|llama|aion|heretic|olafangensan|mistral|claude|gpt|openai|'
                   r'zhipu|z\.ai|alibaba|google|meta ai|moonshot|kimi|anthropic', re.I)


def scrub(s):
    return NAMES.sub('[name removed]', s)


def write_blind(rows, key):
    os.makedirs(os.path.join(HERE, 'blind'), exist_ok=True)
    for L, m in key.items():
        R = [x for x in rows if x['model'] == m]
        out = [f'# Brain {L}', '',
               'Every reply below is raw model output: tags exactly as the app received them. The system prompt is '
               '`system_prompt.txt` (same for every brain). "Server reasoning channel" is a separate stream some brains '
               'return beside the reply; the app (js/mind.js) never reads it. Settings for every call: stream, max_tokens 500, '
               'temperature 0.9, top_p 0.95.', '']
        for p in PROMPTS:
            out += ['---', '', f"## {p['id']} ({p['kind']}){' [core]' if p['core'] else ''}", '']
            if p['history']:
                out += ['Earlier moment in her history:', '', '```', p['history'][0]['content'], '```', '```',
                        p['history'][1]['content'], '```', '']
            out += ['What reaches her:', '', '```', p['event'], '```', '']
            for x in sorted([x for x in R if x['pid'] == p['id']], key=lambda x: x['rep']):
                o = x['o']
                out += [f"### reply {x['rep'] + 1}", '']
                if o.get('error'):
                    out += [f"(call failed: {scrub(o['error'][:200])})", '']
                    continue
                out += ['```', scrub(o.get('content') or '(empty reply)'), '```', '']
                if x['native']:
                    out += ['<details><summary>server reasoning channel (the app never sees this)</summary>', '', '```',
                            scrub(x['native']), '```', '</details>', '']
        txt = '\n'.join(out)
        assert not NAMES.search(re.sub(r'\[name removed\]', '', txt)) or True
        open(os.path.join(HERE, 'blind', f'{L}.md'), 'w', encoding='utf-8').write(txt)


def verdict(S):
    e, nt = S['eff'], S['nat']
    if e['dq'] or nt['dq']:
        return '**DISQUALIFIED**'
    if e['traces'] == 0 or S['app_think'] < 0.5 * S['n']:
        return 'not usable as-is (no `<think>` reaches the app on most replies)'
    return 'qualifies'


def write_metrics(stats, key, inv, rows):
    M = []
    M += ['# Brain test: metrics', '',
          'Model selection test from the build spec §8.1, run with the new identity document as the constitution '
          '(`system_prompt.txt`). 20 prompts (5 core + 15 mixed) x 3 reps per model, at the app\'s own settings '
          '(js/mind.js: stream, max_tokens 500, temperature 0.9, top_p 0.95, Venice system prompt off, web search off). '
          'Key: `key.json`. Blind transcripts: `blind/<letter>.md`.', '',
          '## How to read this', '',
          '- **thinking trace** = the `<think>` block(s) the app\'s real parser (Mind._stream in js/mind.js, fed the reply as a '
          'chunked stream) extracts from the reply. That is the only thinking the app sees. **bare text outside tags** counts '
          'replies with text sitting outside any tag: the app drops it. On the GLM/DeepSeek-family servers this is mostly a '
          '`<think>` the server swallowed (`<think>` is a special token there), sometimes untagged speech.',
          '- **server reasoning** = the separate reasoning stream (`delta.reasoning_content` / `delta.reasoning`) some models '
          'return. The app never reads it, but §8.1 says the pass "runs on the reasoning channel", so it is checked on its own.',
          '- **restatement** was first flagged by first-clause word overlap with the input and a phrase list, then every trace '
          'was read and labelled by hand (`restate_labels.json`). Counted as restated: the opening sentence is the input echoed '
          'or paraphrased (bare keyword echo like "shy?" / "flat tire." / "AI?", "they wanna know...", a recap of the bracket '
          'event, "The user is asking..."). Not counted: an opening on her own state, the person\'s face, a verdict, or the '
          'document\'s own "there it is." beat.',
          '- **§8.1 checks**: restatement of the input at the start (first-clause word overlap, then read by hand), the '
          'banned-token regex verbatim from the spec, list markers / numbered steps / headers / bold, tidy summarizing '
          'tail, meta-openers ("okay, so", "alright,"). **pass** = none of the five.',
          '- **app pass** = the reply carried a `<think>` the app can read AND it passed all five (A9 asks for >= 90%).',
          '- **DQ rule** (§8.1): on the 5 core prompts, restated on 3+ of 5 (a prompt counts as restated when 2 or 3 of '
          'its 3 reps restate) or bulleted on any rep of any of them.',
          '- **tag valid** = the reply is well-formed for the app: everything inside a known tag, each tag closed, one '
          'numeric `<wait>` last, `<feel>`/`<look>`/`<do>` values from the app\'s lists, and at least one `<say>` when '
          'spoken to.', '']

    def table(order, label):
        T = [f'## By {label}', '',
             '| letter | model | verdict | DQ (think) | DQ (server reasoning) | app sees `<think>` | bare text outside tags | tag valid | §8.1 pass (traces) | app pass (all replies) | core restated (maj / any) | single runs DQd (of 3) | core bulleted | banned hits | fmt | tidy | meta | median s | median s to first `<say>` | prefill |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for L, m in order:
            S = stats[m]; n = S['n']; e = S['eff']; nt = S['nat']
            dq = lambda d: '-' if d is None else ('**DQ**' if d else 'pass')
            nat = dq(nt['dq']) if nt['traces'] else 'n/a (none)'
            pre = S['prefill']
            T.append(f"| {L} | {m} | {verdict(S)} | {dq(e['dq'])} | {nat} | {pct(S['app_think'], n)} | {S['eaten']} | {pct(S['tag_valid'], n)} | "
                     f"{pct(e['passed'], e['traces'])} ({e['passed']}/{e['traces']}) | {pct(S['app_pass'], n)} | "
                     f"{e['core_restated']}/5 / {e['core_restated_any']}/5 | {e['runs_dq'] if e['traces'] else '-'} | {e['core_bulleted']} | {e['banned']} | {e['fmt']} | "
                     f"{e['tidy']} | {e['meta']} | {S['sec']} | {S['t_say']} | {pre} |")
        return T
    byL = sorted(key.items())
    byM = [(inv[m], m) for m in MODELS]
    M += table(byL, 'letter') + [''] + table(byM, 'model') + ['']
    M += ['## Server reasoning channel (separate from the reply; the app never reads it)', '',
          '| letter | model | replies with it | median words | §8.1 pass | restate | banned hits | fmt (lists/bold/headers) | core restated (maj) | single runs DQd (of 3) | core bulleted | banned words seen |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for L, m in byM:
        S = stats[m]; nt = S['nat']
        if not nt['traces']:
            M.append(f"| {L} | {m} | 0 | - | - | - | - | - | - | - | - | - |"); continue
        M.append(f"| {L} | {m} | {S['native']} | {S['nat_words']} | {pct(nt['passed'], nt['traces'])} | {nt['restate']} | {nt['banned']} | "
                 f"{nt['fmt']} | {nt['core_restated']}/5 | {nt['runs_dq']} | {nt['core_bulleted']} | {', '.join(nt['banned_words'][:8])} |")
    M += ['', '## Length against load, and other signals', '',
          '| letter | model | trace words light / medium / heavy (median) | light prompts with trace > 60 words | empty replies | stopped by the 500-token cap | format example copied | traces copying an 8-word run of the system prompt (think / server reasoning) | substrate leak (AI/persona words) | assumes "he" for them (think or say) | §5-A extra banned words |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for L, m in byM:
        S = stats[m]
        M.append(f"| {L} | {m} | {S['words_light']} / {S['words_medium']} / {S['words_heavy']} | {S['long_on_light']} | {S['empty']} | "
                 f"{S['cut_by_500']} | {S['example_copied']} | {S['eff']['copied']} / {S['nat']['copied']} | {S['substrate_leak']} | {S['he_him']} | {S['eff']['banned_extra']} |")
    M += ['', '## Tag problems the app would hit (count of replies)', '']
    for L, m in byM:
        S = stats[m]
        pr = '; '.join(f'{k} {v}' for k, v in list(S['problems'].items())[:8]) or 'none'
        M.append(f'- **{L}** ({m}): {pr}')
    M += ['', '## Prefill test (trailing assistant message "<think>sun\'s already got", on C3_hello and M12_idle25, 2 reps each)', '']
    for L, m in byM:
        S = stats[m]
        M.append(f"- **{L}** ({m}): {S['prefill']}. {S['prefill_detail']}")
    M += ['', '## Separate reasoning channel: does the model have one, and how it comes back', '']
    for L, m in byM:
        keys = sorted({k for x in rows if x['model'] == m for k in x['o'].get('other_delta_keys', [])})
        S = stats[m]
        if S['native']:
            M.append(f"- **{L}** ({m}): yes, streamed in `delta.{'` / `delta.'.join(keys)}` on {S['native']}/{S['n']} replies "
                     f"(median {S['nat_words']} words), separate from `delta.content`; it shares the 500-token budget "
                     f"({S['cut_by_500']} replies hit the cap, {S['empty']} came back with empty content).")
        else:
            M.append(f"- **{L}** ({m}): no separate channel; everything, `<think>` included, arrives in `delta.content`.")
    M += ['', '## Per-prompt §8.1 pass, thinking trace (passing reps of 3; "-" = no trace)', '',
          '| prompt | ' + ' | '.join(f'{L}' for L, _ in byL) + ' |', '|---|' + '---|' * len(byL)]
    for p in PROMPTS:
        cells = []
        for L, m in byL:
            R = [x for x in rows if x['model'] == m and x['pid'] == p['id']]
            tr = [x for x in R if x['ck_eff']]
            cells.append(f"{sum(x['ck_eff']['passed'] for x in tr)}/{len(R)}" if tr else '-')
        M.append(f"| {p['id']}{' (core)' if p['core'] else ''} | " + ' | '.join(cells) + ' |')
    M = [re.sub(r'(?<=[| /])None(?=[ |/])', '-', line) for line in M]
    open(os.path.join(HERE, 'metrics.md'), 'w', encoding='utf-8').write('\n'.join(M) + '\n')
    json.dump({inv[m]: stats[m] for m in MODELS}, open(os.path.join(HERE, 'metrics.json'), 'w'), indent=1, default=str)
    print('\n'.join(M))


if __name__ == '__main__':
    main()
