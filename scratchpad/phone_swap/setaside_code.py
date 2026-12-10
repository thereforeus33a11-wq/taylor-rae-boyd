

# --- D16: setting one era's records aside when a new self is accepted (moved, never deleted) ----------------------

def needs_set_aside(s, new_sha):
    rec = (s or {}).get('identity') or {}
    cur = rec.get('sha256')
    hist = {h.get('sha256') for h in rec.get('history') or [] if isinstance(h, dict)}
    return bool(cur) and new_sha not in HER_SHAS and new_sha != cur and \
        (cur in HER_SHAS or (bool(hist & HER_SHAS) and not (s or {}).get('setAside')))


def set_aside_root():
    return dp('set_aside')


def _aside_manifest(folder):
    m = read_json(os.path.join(folder, 'SET_ASIDE.json'))
    return m if isinstance(m, dict) and m.get('kind') == 'taylor-set-aside' else None


def set_aside_folders():
    """[(name, path, manifest)] for every folder under data/set_aside/ (one explicit directory, no patterns)."""
    root = set_aside_root()
    out = []
    try:
        names = sorted(os.listdir(root))
    except OSError:
        return out
    for name in names:
        p = os.path.join(root, name)
        if os.path.isdir(p):
            m = _aside_manifest(p)
            if m:
                out.append((name, p, m))
    return out


def set_aside_shas():
    return {m.get('from') for _, _, m in set_aside_folders() if isinstance(m.get('from'), str)}


SET_ASIDE_README = """This folder holds one era of Taylor's records, set aside when a new identity file was accepted over it.
Nothing here was deleted: the files were moved here as they were, and self.json and memory.json are byte copies
of how they stood just before. The app never loads anything in data/set_aside/.

SET_ASIDE.json lists what was moved (with checksums), what was kept for the new era, and which remembered facts were
held back because they were about the earlier Taylor rather than about you.

To bring this era back (stop serve.py first):
    python serve.py --put-back data/set_aside/%s
That sets the current era aside the same way, puts these files back and the earlier identity file with them.
"""


def set_aside_era(s, from_sha, to_sha, era=None):
    """Moves one era's records into data/set_aside/<era>-<stamp>-<sha8>/ (never deletes); resumable.
    Raises OSError on any failure; the caller then records nothing."""
    era = era or ('her' if from_sha in HER_SHAS else 'him')
    with LOCK:
        root = set_aside_root()
        os.makedirs(root, exist_ok=True)
        # 1. resume an in-progress folder for this era, else make a new one
        folder = man = None
        for name, p, m in set_aside_folders():
            if m.get('status') == 'in-progress' and m.get('from') == from_sha and m.get('to') == to_sha:
                folder, man = p, m
                break
        if folder is None:
            ms = now_ms()
            stamp = datetime.fromtimestamp(ms / 1000, timezone.utc).strftime('%Y%m%d-%H%M%S')
            name = '%s-%s-%s' % (era, stamp, (from_sha or 'none')[:8])
            folder = os.path.join(root, name)
            n = 1
            while os.path.exists(folder):
                n += 1
                folder = os.path.join(root, '%s-%d' % (name, n))
            os.makedirs(folder)
            man = {'kind': 'taylor-set-aside', 'version': 1, 'status': 'in-progress', 'era': era, 'at': iso(),
                   'from': from_sha, 'to': to_sha, 'copied': [], 'moved': [], 'kept': {},
                   'heldBack': {'facts': [], 'people': []}}
        name = os.path.basename(folder)
        rel = 'data/set_aside/' + name
        mpath = os.path.join(folder, 'SET_ASIDE.json')

        def save_man():
            write_json(mpath, man)
        save_man()
        # 2. byte copies of self.json and memory.json (never overwritten on resume)
        copied = {c.get('name') for c in man['copied']}
        for fn in ('self.json', 'memory.json'):
            src, dst = dp(fn), os.path.join(folder, fn)
            if fn in copied or os.path.exists(dst):
                if fn not in copied:
                    info, _ = file_info(dst)
                    man['copied'].append({'name': fn, 'sha256': info['sha256'], 'bytes': info['bytes']})
                continue
            info, b = file_info(src)
            if info is None:
                continue
            write_bytes(dst, b)
            man['copied'].append({'name': fn, 'sha256': info['sha256'], 'bytes': info['bytes']})
            save_man()
        # 3. moves: the era's own logs, then its identity copies (never the new self's)
        rec = (s or {}).get('identity') or {}
        hist = [h.get('sha256') for h in rec.get('history') or [] if isinstance(h, dict)]
        if era == 'her':
            shas = set(HER_SHAS) | {from_sha} | {h for h in hist if h in HER_SHAS}
        else:
            shas = {from_sha}
        shas = sorted(x for x in shas if isinstance(x, str) and re.fullmatch(r'[0-9a-f]{64}', x) and x != to_sha)
        todo = [(fn, dp(fn)) for fn in SET_ASIDE_FILES] + \
            [('identity/' + x + '.txt', dp('identity', x + '.txt')) for x in shas]
        done = {mv.get('name') for mv in man['moved']}
        os.makedirs(os.path.join(folder, 'identity'), exist_ok=True)
        for relname, src in todo:
            dst = os.path.join(folder, *relname.split('/'))
            if os.path.isfile(src):
                if os.path.exists(dst):     # resumed with a newer file of the same name: keep both
                    k = 2
                    while os.path.exists('%s.%d' % (dst, k)):
                        k += 1
                    dst = '%s.%d' % (dst, k)
                    relname = '%s.%d' % (relname, k)
                info, _ = file_info(src)
                os.replace(src, dst)
                man['moved'].append({'name': relname, 'sha256': info['sha256'], 'bytes': info['bytes']})
                done.add(relname)
                save_man()
            elif os.path.isfile(dst) and relname not in done:   # moved before a crash: counts as done
                info, _ = file_info(dst)
                man['moved'].append({'name': relname, 'sha256': info['sha256'], 'bytes': info['bytes']})
                done.add(relname)
                save_man()
        STATE['events_next_expiry'] = None
        # 4. the new era's records: what is about the owner stays, the rest starts over
        old_mem = read_json(os.path.join(folder, 'memory.json'))
        old_mem = old_mem if isinstance(old_mem, dict) else {}
        them = old_mem.get('them') if isinstance(old_mem.get('them'), dict) else {}
        facts_in = [f for f in (them.get('facts') or []) if isinstance(f, str)]
        kept_facts = [f for f in facts_in if not HELD_FACT.search(f.strip())]
        held_facts = [f for f in facts_in if HELD_FACT.search(f.strip())]
        people_in = old_mem.get('people') if isinstance(old_mem.get('people'), dict) else {}
        kept_people = {k: v for k, v in people_in.items() if str(k).strip().lower() != 'taylor'}
        held_people = [k for k in people_in if str(k).strip().lower() == 'taylor']
        mem = fresh_memory()
        mem['them'] = {'name': them.get('name'), 'facts': kept_facts}
        mem['people'] = kept_people
        write_json(dp('memory.json'), mem)
        man['heldBack'] = {'facts': held_facts, 'people': held_people}
        man['kept'] = {'name': bool(them.get('name')), 'facts': len(kept_facts), 'people': len(kept_people)}
        save_man()
        cur = self_or_default()
        new = default_self()
        for k in SELF_KEEP:
            if k in cur:
                new[k] = cur[k]
        entry = {'at': iso(), 'from': from_sha, 'to': to_sha, 'era': era, 'folder': rel, 'moved': len(man['moved']),
                 'kept': man['kept']}
        new['setAside'] = (list(cur.get('setAside')) if isinstance(cur.get('setAside'), list) else []) + [entry]
        save_self(new)
        # 5. a note for whoever opens the folder, then done
        write_bytes(os.path.join(folder, 'README.txt'), (SET_ASIDE_README % name).encode('utf-8'))
        man['status'] = 'done'
        man['doneAt'] = iso()
        save_man()
        return entry


def _aside_path(arg):
    """The set-aside folder an owner named on the command line, only if it really is under data/set_aside/."""
    root = os.path.realpath(set_aside_root())
    cands = [arg, os.path.join(ROOT, arg), os.path.join(root, os.path.basename(arg.rstrip('/\\\\')))]
    for c in cands:
        p = os.path.realpath(c)
        if os.path.isdir(p) and os.path.dirname(p) == root:
            return p
    return None


def put_back(arg):
    """CLI only, server stopped. Brings one set-aside era back; sets the current era aside the same way first.
    Refuses (changing nothing) unless every moved file still has its recorded checksum."""
    out = []
    folder = _aside_path(str(arg or ''))
    if not folder:
        return False, ['Not a set-aside folder under data/set_aside/: %s' % arg]
    man = _aside_manifest(folder)
    if not man or man.get('status') != 'done':
        return False, ['%s: its SET_ASIDE.json is missing or not finished (status %r); nothing changed.'
                       % (os.path.basename(folder), (man or {}).get('status'))]
    for mv in man.get('moved') or []:
        info, _ = file_info(os.path.join(folder, *mv['name'].split('/')))
        if not info or info['sha256'] != mv.get('sha256'):
            return False, ['%s: %s is missing or changed since it was set aside; nothing changed.'
                           % (os.path.basename(folder), mv['name'])]
    for fn in ('self.json', 'memory.json'):
        if not os.path.isfile(os.path.join(folder, fn)):
            return False, ['%s: the byte copy of %s is missing; nothing changed.' % (os.path.basename(folder), fn)]
    from_sha = man.get('from')
    _, doc = file_info(os.path.join(folder, 'identity', '%s.txt' % from_sha))
    if doc is None:
        return False, ['%s: there is no saved copy of that era\\'s identity file; nothing changed.' % os.path.basename(folder)]
    with LOCK:
        s = self_or_default()
        cur_rec = s.get('identity') if isinstance(s.get('identity'), dict) else {}
        cur_sha = cur_rec.get('sha256')
        mine = None
        if cur_sha and cur_sha != from_sha:
            mine = set_aside_era(s, cur_sha, from_sha, era='her' if cur_sha in HER_SHAS else 'him')
            out.append('Set the current records aside in %s (moved, not deleted).' % mine['folder'])
        # the era's files back where they were (never over a file that is there now)
        for mv in man.get('moved') or []:
            src = os.path.join(folder, *mv['name'].split('/'))
            base = re.sub(r'\\.\\d+$', '', mv['name']) if not mv['name'].endswith(('.jsonl', '.txt')) else mv['name']
            dst = os.path.join(CFG.data, *base.split('/'))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.exists(dst):
                os.replace(dst, '%s.replaced-%d' % (dst, now_ms() // 1000))
            os.replace(src, dst)
        with open(os.path.join(folder, 'memory.json'), 'rb') as f:
            write_bytes(dp('memory.json'), f.read())
        her_self = read_json(os.path.join(folder, 'self.json'))
        her_self = her_self if isinstance(her_self, dict) else default_self()
        now_self = self_or_default()
        hist = list(((now_self.get('identity') or {}).get('history')) or [])
        entry = {'at': iso(), 'sha256': from_sha, 'bytes': len(doc), 'how': 'house put back', 'by': 'house',
                 'replaces': {'file': persona_rel(), 'name': 'the identity on record before', 'sha256': cur_sha}}
        her_self['identity'] = {'file': persona_rel(), 'sha256': from_sha, 'bytes': len(doc), 'recordedAt': entry['at'],
                                'history': hist + [entry]}
        her_self['setAside'] = now_self.get('setAside') or []
        save_self(her_self)
        # the persona file: the current one goes to persona/archive/, the era's saved bytes come back
        cur, _ = file_info(CFG.persona)
        if cur:
            stem, ext = os.path.splitext(os.path.basename(CFG.persona))
            arch = os.path.join(persona_dir(), 'archive')
            os.makedirs(arch, exist_ok=True)
            moved = os.path.join(arch, '%s.replaced-%s-%d%s' % (stem, cur['sha256'][:8], now_ms() // 1000, ext or '.txt'))
            os.replace(CFG.persona, moved)
            out.append('Moved the current identity file to %s.' % os.path.relpath(moved, ROOT))
        os.makedirs(persona_dir(), exist_ok=True)
        write_bytes(CFG.persona, doc)
        man['status'] = 'put back'
        man['putBackAt'] = iso()
        write_json(os.path.join(folder, 'SET_ASIDE.json'), man)
    diary({'kind': 'put-back', 'by': 'house', 'folder': 'data/set_aside/' + os.path.basename(folder), 'sha256': from_sha,
           'setAsideNow': mine['folder'] if mine else None})
    out.append('Put back %d files from data/set_aside/%s and its identity file (%s). The copies of self.json and '
               'memory.json stay in that folder.' % (len(man.get('moved') or []), os.path.basename(folder), from_sha[:8]))
    out.append('Running that era exactly as it was also needs the app version it ran on.')
    return True, out
