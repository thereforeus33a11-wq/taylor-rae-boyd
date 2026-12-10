# --- their business stays off the web -------------------------------------------------------------------------------
# The same rule as js/guards.js (tests/unit/life/test_server.py checks the word lists and the answers against it): a
# web search (a /api/chat call with web search on) or a page fetch never carries the owner's name, the names of their
# people, their work, their town or anything else memory.json holds about them, unless their latest words
# (stats.lastWords, at most ASK_WINDOW_MS old) asked for that lookup and carry every one of those terms. The page
# checks first; this is the second gate, at the last point before anything leaves the phone.
PRIV_FUNCTION_WORDS = '''a an the and or but so if then than to of in on at by for with from up down out about into
over after before is are was were be been being am do does did doing done have has had having i me my mine you your
yours he him his it its we us our ours they them their theirs this that these those there here what which who whom
whose when where why how all any some no not just very really can could would should will shall may might must im ive
id ill youre theyre hes thats theres dont doesnt didnt cant wont isnt arent wasnt werent gonna wanna gotta oh hey hi
hello yeah yes ok okay lol um uh like get got go going goes went gone now too also as much more most such only own
same other another again ever still even well near outside inside around through across along off onto upon via per'''
PRIV_RELATION_WORDS = '''mom mother mama momma dad father daddy papa pa ma sister sis brother bro aunt auntie uncle
cousin cousins grandma grandmother grandpa grandfather granny nana gramps wife husband son daughter partner boyfriend
fiance fiancee ex roommate neighbor neighbour boss coworker coworkers parents parent sibling siblings twin stepmom
stepdad kid kids baby family friend friends bestie mr mrs ms dr miss sir madam'''
PRIV_GENERAL_WORDS = '''one two three four five six seven eight nine ten first second third last next new old good
bad big small little long short high low great best better worse worst nice fine sure real right left back home house
place town city street road lane drive avenue area part side end way day days night week weekend month year time today
tonight tomorrow yesterday morning afternoon evening noon midnight hour minute early late always never often sometimes
usually maybe probably lot bit thing stuff something nothing anything everything someone somebody anyone anybody
everyone everybody people person folks guy man men child children pet dog cat work worked working job shift lives live
lived living moved move moving born raised grew grow stay stayed staying likes liked loves loved love hates hated hate
wants wanted want needs needed need met meet meets said says told tells tell asked asks ask makes made make takes took take gives
gave give comes came come plays played play drives drove reads read watches watched watch listens listened listen
eats ate eat drinks drank drink sleeps slept sleep wears wore wear thinks thought think feels felt feel looks looked
look seems seemed seem keeps kept keep starts started start finished finish tried try trying called call named name
school college class office store shop company car truck phone money rent bill food dinner lunch breakfast coffee
music song show movie game book news weather sport team church county state country center department downtown
uptown local nearby north south east west northern southern eastern western usa america american texas california
florida ohio georgia carolina virginia washington oregon arizona nevada utah colorado kansas oklahoma louisiana
arkansas missouri tennessee kentucky alabama mississippi michigan illinois indiana wisconsin minnesota iowa nebraska
dakota montana idaho wyoming alaska hawaii maine vermont massachusetts connecticut jersey pennsylvania maryland
delaware mexico canada england britain france germany italy spain japan china india january february march april
june july august september october november december monday tuesday wednesday thursday friday saturday sunday'''
PRIV_NAME_WORDS = '''will bill mark rose grace hope faith joy june april may summer autumn dawn rich frank pat sue art
bob rob ray jack nick sky river storm star angel crystal amber ruby pearl jade ivy holly daisy lily iris violet ginger
penny sunny chase hunter carter mason taylor page harper hazel cash king'''
_PF, _PR, _PG, _PN = (frozenset(s.split()) for s in (PRIV_FUNCTION_WORDS, PRIV_RELATION_WORDS, PRIV_GENERAL_WORDS,
                                                     PRIV_NAME_WORDS))
_PRIV_APOS = re.compile('[‘’ʼ`´]')
_PRIV_TOK = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)*'?")
_PRIV_TASTE = re.compile(r"\b(?:likes?|liked|loves?|loved|hates?|hated|into|enjoys?|enjoyed|prefers?|preferred|"
                         r"favou?rites?|fan\s+of|obsessed|wears?|wore|listens?\s+to|collects?)\b", re.I | re.A)
_PRIV_PLACE = re.compile(r"\b(?:lives?|living|lived|moved|grew\s+up|born|raised|from|based|hometown|address|apartment|"
                         r"neighbou?rhood|street|road|avenue|town|city)\b", re.I | re.A)
_PRIV_WORK = re.compile(r"\b(?:works?|working|worked|job|jobs|employed|employer|shifts?|boss|office|career|clocks?\s+in)\b",
                        re.I | re.A)
_PRIV_PLACE_CUE = frozenset(('in', 'at', 'near', 'from', 'outside', 'on', 'to'))
_PRIV_WORK_CUE = frozenset(('at', 'for'))
_PRIV_DET = frozenset(('a', 'an', 'the', 'my', 'your', 'our', 'their', 'his', 'this', 'that'))
LOOKUP_ASK = re.compile(r"\b(?:look(?:\s+[\w']+){0,3}\s+up|look\s+(?:into|for)|lookup|search|google|googling|"
                        r"find\s+(?:out|me|us|the|where|what|when|who|how|if|whether)|"
                        r"check\s+(?:online|the\s+(?:web|internet|news)|out|if|whether|what|when|where|who|how)|research|"
                        r"read\s+(?:up|this|that|it|the|about)|pull\s+up|dig\s+up|on\s+the\s+(?:web|internet|news)|online|"
                        r"internet|what(?:'s|\s+is|\s+are)\s+the\s+(?:weather|forecast|news|score|hours|address|time|"
                        r"traffic|price|prices)|(?:weather|forecast)\s+(?:in|for))\b", re.I | re.A)
ASK_WINDOW_MS = 10 * 60_000


def _priv_plain(s):
    s = unicodedata.normalize('NFKD', _PRIV_APOS.sub("'", str(s if s is not None else '')))
    return re.sub('[̀-ͯ]', '', s)


def _priv_stem(w):
    x = re.sub(r"'s$|'$", '', w.lower())
    if len(x) > 4 and x.endswith('s') and not x.endswith('ss'):
        x = x[:-1]
    return x


def _priv_tokens(s):
    out = []
    for m in _PRIV_TOK.finditer(_priv_plain(s)):
        raw = m.group(0)
        out.append({'raw': raw, 'low': re.sub(r"'s$|'$", '', raw.lower()), 'stem': _priv_stem(raw),
                    'cap': 'A' <= raw[0] <= 'Z', 'poss': bool(re.search(r"'s?$", raw, re.I))})
    return out


def _priv_common(t):
    return any(w in _PF or w in _PR or w in _PG for w in (t['low'], t['stem']))


def _priv_distinct(t):
    return len(t['low']) >= 3 and not t['low'].isdigit() and not _priv_common(t)


def _priv_show(t):
    return re.sub(r"'s?$", '', t['raw'], flags=re.I)


def owner_model(mem):
    """What memory.json holds about them, as words a search can carry (js/guards.js ownerModel)."""
    m = mem if isinstance(mem, dict) else {}
    names, singles, facts = [], [], []

    def add_name(s):
        for t in _priv_tokens(s):
            low = t['low']
            if len(low) < 2 or low.isdigit() or (low in _PF and low not in _PN) or low in _PR:
                continue
            names.append({'term': t['stem'], 'show': _priv_show(t), 'soft': len(low) <= 2 or low in _PG or low in _PN})

    def add_fact(f):
        text = _priv_plain(f)
        if not text.strip() or _PRIV_TASTE.search(text):
            return
        ts = _priv_tokens(text)
        words = []
        for t in ts:
            if _priv_distinct(t) and t['stem'] not in words:
                words.append(t['stem'])
        for t in ts:
            if t['cap'] and _priv_distinct(t):
                singles.append({'term': t['stem'], 'show': _priv_show(t), 'cased': True})
        place, work = bool(_PRIV_PLACE.search(text)), bool(_PRIV_WORK.search(text))
        for k, c in enumerate(ts):
            if not ((place and c['low'] in _PRIV_PLACE_CUE) or (work and c['low'] in _PRIV_WORK_CUE)):
                continue
            j = k + 1
            while j < len(ts) and ts[j]['low'] in _PRIV_DET:
                j += 1
            run = []
            while j < len(ts) and len(run) < 3:
                if ts[j]['low'] in _PF or ts[j]['low'] in _PRIV_PLACE_CUE:
                    break
                run.append(ts[j])
                j += 1
            if not run:
                continue
            head = run[-1]
            if _priv_distinct(head):
                singles.append({'term': head['stem'], 'show': _priv_show(head)})
            elif place and not work:
                for t in run[:-1]:
                    if _priv_distinct(t):
                        singles.append({'term': t['stem'], 'show': _priv_show(t)})
        if len(words) >= 2:
            facts.append({'words': words, 'show': text.strip()})

    them = m.get('them') if isinstance(m.get('them'), dict) else {}
    if isinstance(them.get('name'), str):
        add_name(them['name'])
    for f in them.get('facts') if isinstance(them.get('facts'), list) else []:
        if isinstance(f, str):
            add_fact(f)
    people = m.get('people') if isinstance(m.get('people'), dict) else {}
    for who, lst in people.items():
        add_name(who)
        for f in lst if isinstance(lst, list) else []:
            if isinstance(f, str):
                add_fact(f)
    return {'names': names, 'singles': singles, 'facts': facts}


def _priv_query_text(s):
    # a link is read as its words (js/guards.js queryText): + and %20 are spaces; one that won't decode whole still
    # gives up its plain escapes
    t = str(s if s is not None else '')
    if re.match(r'^\s*https?://', t, re.I):
        t = t.replace('+', ' ')
        if re.search(r'%(?![0-9A-Fa-f]{2})', t):
            return re.sub(r'%([0-7][0-9A-Fa-f])', lambda m: chr(int(m.group(1), 16)), t)
        try:
            t = urllib.parse.unquote(t, errors='strict')
        except UnicodeDecodeError:
            t = re.sub(r'%([0-7][0-9A-Fa-f])', lambda m: chr(int(m.group(1), 16)), t)
    return t


def private_hits(query, model):
    ts = _priv_tokens(_priv_query_text(query))

    def present(term):
        for t in ts:
            if t['stem'] == term or t['low'] == term or t['low'] == term + 's':
                return t
        return None

    hits, soft = [], []

    def add(term, show, why):
        if not any(h['term'] == term for h in hits):
            hits.append({'term': term, 'show': show, 'why': why})

    for n in model['names']:
        t = present(n['term'])
        if t:
            if n['soft']:
                soft.append((n, t))
            else:
                add(n['term'], n['show'], 'name')
    for s in model['singles']:
        t = present(s['term'])
        if t and (not s.get('cased') or t['cap']):
            add(s['term'], s['show'], 'fact')
    for f in model['facts']:
        inq = [w for w in f['words'] if present(w)]
        if len(inq) >= 2:
            for w in inq:
                add(w, w, 'fact')
    for n, t in soft:
        if (t['poss'] and t['cap']) or hits:
            add(n['term'], n['show'], 'name')
    return hits


def owner_asked(words, hits):
    w = _priv_plain(words)
    if not w.strip() or not LOOKUP_ASK.search(w):
        return False
    ts = _priv_tokens(w)
    return all(any(t['stem'] == h['term'] or t['low'] == h['term'] or t['low'] == h['term'] + 's' for t in ts)
               for h in hits)


def private_check(query, mem, last_words='', last_heard=0, now=None):
    """{'ok', 'hits', 'asked'}: the same answer js/guards.js privateCheck gives."""
    hits = private_hits(query, owner_model(mem))
    if not hits:
        return {'ok': True, 'hits': hits, 'asked': False}
    now = now_ms() if now is None else now
    try:
        lh = float(last_heard or 0)
    except (TypeError, ValueError):
        lh = 0
    if lh > 0 and now - lh <= ASK_WINDOW_MS and owner_asked(last_words or '', hits):
        return {'ok': True, 'hits': hits, 'asked': True}
    return {'ok': False, 'hits': hits, 'asked': False}


def private_block(text):
    """None when text may leave the phone; else the owner's terms it carries (their words, from memory.json)."""
    mem = read_json(dp('memory.json'))
    if not isinstance(mem, dict):
        return None
    st = mem.get('stats') if isinstance(mem.get('stats'), dict) else {}
    lw = st.get('lastWords') if isinstance(st.get('lastWords'), str) else ''
    res = private_check(text, mem, lw, st.get('lastHeard') or 0)
    return None if res['ok'] else [h['show'] for h in res['hits']]


def web_search_on(req):
    vp = req.get('venice_parameters') if isinstance(req, dict) else None
    v = vp.get('enable_web_search') if isinstance(vp, dict) else None
    return v not in (None, False, 'off', 'false', '')
