def _chain_of(c):
    ch = c['ledger'].get('chain')
    return ch if isinstance(ch, list) else []


def _use_unit(k):
    return HOUR_MS if AU_KEY.match(k) or k == 'runH' else 0


LIFE_UNITS = {'stressH': HOUR_MS, 'sleepH': HOUR_MS, 'moveH': HOUR_MS, 'healthDays': DAY_MS}


def _life_unit(k):
    return LIFE_UNITS.get(k, 0)


def aged_row(curves, k):
    """a row that may carry an aged amount: one with life feeds in the curves"""
    lf = curves.get('lifeFeeds')
    return bool(isinstance(lf, dict) and isinstance(lf.get(k), dict) and row_of(curves, k))


def _by_answered(lst):
    return [e for _ms, _i, e in sorted(((to_ms(e['answeredAt']), i, e) for i, e in enumerate(lst)), key=lambda x: (x[0], x[1]))]


def merge_copies(copies_in, ctx):
    """bounds first (a failing value is dropped and logged), then the merge rule. A0 is derived, never taken from a
    copy. ctx and the ceiling (high, tEv, Pmax, Pkeep) as in ledger.js mergeCopies."""
    curves = ctx['curves']
    net = ctx.get('netMs') if fin(ctx.get('netMs')) else None
    epoch = ctx.get('epochMs') if fin(ctx.get('epochMs')) else AGING_EPOCH_MS
    # only a Date gives a time to stamp new things with (a new genesis, use.at)
    now_ms = None if net is None else ctx['nowMs'] if fin(ctx.get('nowMs')) else net
    repairs, held = [], []

    def drop(frm, what, value, why):
        repairs.append({'from': frm, 'what': what, 'value': value, 'why': why})
    copies = [c for f in ORDER for c in copies_in if c and c.get('from') == f]
    for c in copies:
        if c.get('ledger') is not None:
            c['check'] = c['check'] if isinstance(c.get('check'), dict) else verify_ledger(c['ledger'])
        else:
            c['check'] = None
    high = trust_high_of(copies, net)
    # day 0 may run up to a day past the highest trusted time; without a Date there is no upper check
    upper = high + CLOCK_SLACK_MS if high is not None else INF
    main = next((c for c in copies if c['from'] == 'ledger'), None)
    if not main and ctx.get('expectLedger'):
        drop('ledger', 'ledger', None, 'missing')
    if main and not main['check']['ok']:
        drop('ledger', 'chain', main['check']['good'], main['check']['why'])
    # self.json's day 0 missing or unreadable: read_age only goes on when aging.json's genesis verifies
    if ctx.get('selfBornBad'):
        drop('self', 'born.at', ctx['selfBornBad'].get('value'), 'missing or unreadable')
    for c in copies:
        if c['from'] == 'papers' and not c['check']['ok']:
            drop('papers', 'chain', c['check']['good'], c['check']['why'])

    born_of = {}
    for c in copies:
        if c.get('bornAt') is not None:
            ms = to_ms(c['bornAt'])
            if ms is None or ms < epoch or ms > upper:
                drop(c['from'], 'bornAt', c['bornAt'], 'outside AGING_EPOCH..network date')
            else:
                born_of[id(c)] = ms
    main_ok = bool(main and main['check']['ok'] and id(main) in born_of)
    # aging.json's genesis verifies (whatever became of the chain after it): its day 0 is the record's own
    main_g = bool(main and main['check']['genesisOk'] and id(main) in born_of)
    phone = [c for c in copies if c['from'] not in PAPERS]
    from_papers = [c for c in copies if c['from'] in PAPERS]

    def earliest(lst):
        best = None
        for c in lst:
            if id(c) in born_of and (best is None or born_of[id(c)] < best):
                best = born_of[id(c)]
        return best
    born = born_of[id(main)] if main_g else earliest(phone)
    restore_older = False
    ask = None
    if ctx.get('restore'):
        pb = earliest(from_papers)
        if pb is not None and born is not None and pb < born:
            if ctx['restore'].get('confirmOlderBorn'):
                restore_older = True
                born = pb
            else:
                ask = {'papersBornAt': iso_of(pb), 'phoneBornAt': iso_of(born), 'gapMs': born - pb}
                copies = phone
    if born is None:
        born = earliest(copies)
    if born is None:
        return {'bornAt': None, 'A0': None, 'P': None, 'Pmax': None, 'Pkeep': None, 'high': high, 'hwP': None,
                'pending': True, 'held': held, 'waiting': [], 'clock': None, 'use': None, 'life': None, 'aged': None,
                'owner': None, 'lines': None, 'birthday': None, 'told': None, 'milestones': [], 'ledger': None,
                'waits': False, 'repairs': repairs, 'diary': _diary(repairs), 'ask': ask, 'noBorn': True}
    for c in copies:
        if id(c) in born_of and born_of[id(c)] != born and not (restore_older and c['from'] not in PAPERS):
            drop(c['from'], 'bornAt', c['bornAt'], 'disagrees with day 0')

    def of_this_born(c):
        return bool(c and c.get('ledger') is not None and c['check']['genesisOk']
                    and to_ms(c['ledger']['genesis'].get('bornAt')) == born)
    papers_ledger = next((c for c in copies if c['from'] == 'papers'), None)

    # A0, derived (lead ruling FZ); a verified genesis whose stored A0 is not his age on day 0 by its own birthday is
    # not carried on (its day 0 and chain still count)
    a0_bad = set()
    for c in copies:
        if c.get('A0') is None or c.get('ledger') is None or not c['check']['genesisOk']:
            continue
        gms = to_ms(c['ledger']['genesis'].get('bornAt'))
        if not fin(c['A0']) or (gms is not None and not _near(c['A0'], a0_for(gms, c['ledger']['genesis'].get('birthday')))):
            a0_bad.add(id(c))
    order = [papers_ledger, main] if restore_older else [main, papers_ledger]
    a0_src = next((c for c in order if of_this_born(c) and id(c) not in a0_bad), None)
    a0 = a0_for(born, a0_src['ledger']['genesis'].get('birthday')) if a0_src else age_at_day0(born, OWNER_BIRTHDAY)
    for c in copies:
        a = c.get('A0')
        if a is None:
            continue
        if not fin(a) or a < A0_DAY0 or a >= A0_LIMIT:
            drop(c['from'], 'A0', a, 'outside [22, 23)')
            if c.get('ledger') is not None:
                a0_bad.add(id(c))
        elif c.get('ledger') is not None and not c['check']['genesisOk']:
            if not _near(a, a0):
                drop(c['from'], 'A0', a, 'its genesis does not verify')
        elif id(c) in a0_bad:
            drop(c['from'], 'A0', a, 'not his age on day 0 by its birthday')
        elif c.get('ledger') is not None:
            if of_this_born(c) and not _near(a, a0):
                drop(c['from'], 'A0', a, 'disagrees with his age on day 0')
                a0_bad.add(id(c))
        elif not _near(a, a0) and not (restore_older and c['from'] not in PAPERS):
            drop(c['from'], 'A0', a, 'disagrees with his age on day 0')
    own = main if of_this_born(main) else None      # the phone's own record

    # clocks: any stored maxSeenMs more than a day past the highest trusted time is capped there (logged)
    bound = math.floor(high) + CLOCK_SLACK_MS if high is not None else None
    clock = None
    for c in copies:
        if c.get('clock') is None:
            continue
        k = clock_clean(c['clock'])
        # (a few seconds over is the Date header's whole seconds, not an error: capped without a log line)
        if bound is not None and k['maxSeenMs'] > bound:
            if k['maxSeenMs'] > bound + PMAX_SLACK_MS:
                drop(c['from'], 'clock.maxSeenMs', k['maxSeenMs'], 'past the network bound')
            k['maxSeenMs'] = bound
        if bound is not None and k['trustedMs'] > bound:
            if k['trustedMs'] > bound + PMAX_SLACK_MS:
                drop(c['from'], 'clock.trustedMs', k['trustedMs'], 'past the network bound')
            k['trustedMs'] = bound
        clock = {'maxSeenMs': max(clock['maxSeenMs'], k['maxSeenMs']),
                 'trustedMs': max(clock['trustedMs'], k['trustedMs'])} if clock else k
    # without a Date: only as far as both of the phone's own files vouch (aging.json's chain + a day, self.json's clock)
    t_ev = None
    if net is None:
        own_last = last_verified_ms(own['ledger'], own['check']) if own else None
        own_t = own_last + DAY_MS if own_last is not None else None
        sc = next((c for c in copies if c['from'] == 'self' and c.get('clock') is not None), None)
        self_t = clock_clean(sc['clock'])['maxSeenMs'] if sc else 0
        if own_t is not None and self_t > 0:
            t_ev = min(own_t, self_t)

    t_net = net + PMAX_SLACK_MS if net is not None else None
    if high is not None:
        t_keep = high + CLOCK_SLACK_MS + PMAX_SLACK_MS
    else:
        t_keep = t_ev + PMAX_SLACK_MS if t_ev is not None else born
    p = pmax = None
    cmax = ctx.get('clockMaxMs')
    if net is not None:
        cm = cmax if fin(cmax) and cmax > 0 else net
        p = physical_age(min(cm, net), born, a0)
        pmax = max(a0, physical_age(t_net, born, a0))
    pkeep = max(a0, physical_age(t_keep, born, a0))

    waiting = []

    def wait(frm, what, value):
        waiting.append({'from': frm, 'what': what, 'value': value})
    keep_good = {}
    for c in copies:
        if not of_this_born(c):
            continue
        g = c['check']['good']
        cut = None
        for i, e in enumerate(_chain_of(c)[:g]):
            a = to_ms(e.get('at'))
            if e['P'] > pkeep or a is None or a > t_keep:
                cut = i
                break
        keep_good[id(c)] = g if cut is None else cut
        if cut is not None:
            if net is None:
                wait(c['from'], 'chain', cut)
            else:
                drop(c['from'], 'chain', cut, 'entry past real time')

    offline = net is None
    hw_vals = []

    def take(c, what, v, log):
        if net is not None and v <= pmax:
            hw_vals.append(v)
        elif v <= pkeep:
            hw_vals.append(v)
            if net is not None:
                held.append({'from': c['from'], 'what': what, 'value': v})
        elif offline:
            wait(c['from'], what, v)
        elif log:
            drop(c['from'], what, v, 'above Pmax')
    for c in copies:
        if c.get('hwP') is not None and not fin(c['hwP']):
            drop(c['from'], 'hw.P', c['hwP'], 'not a number')
    for c in copies:
        if fin(c.get('hwP')):
            take(c, 'hw.P', c['hwP'], True)
    for c in copies:
        g = keep_good.get(id(c))
        if g:
            take(c, 'chain.P', _chain_of(c)[g - 1]['P'], False)
    hw_p = max([a0] + hw_vals + [p if p is not None else -INF])

    # use and life: per key, no more than the time from day 0 to the copy's own save, and ahead of the verified
    # record by no more than the real time between the two saves (as ledger.js)
    def counters(field, unit_of, too_many, extra):
        base = main[field] if main_ok and not restore_older and isinstance(main.get(field), dict) else None
        base_at = None
        if base is not None:
            base_at = to_ms(base.get('at'))
            if base_at is None:
                mh = main['ledger'].get('hw') if isinstance(main['ledger'].get('hw'), dict) else {}
                base_at = to_ms(mh.get('at'))
        if base_at is not None and base_at > t_keep:
            base_at = t_keep
        out = {}
        since = None
        for c in copies:
            u = c.get(field)
            if not isinstance(u, dict):
                continue
            c_at = to_ms(u.get('at'))
            if c_at is None or c_at > t_keep:
                c_at = t_keep
            for k, v in u.items():
                if k == 'since':
                    s = to_ms(v)
                    if s is not None and (since is None or s < since):
                        since = s
                    continue
                if k == 'at':
                    continue
                what = field + '.' + k
                unit = unit_of(k)
                if not unit:
                    drop(c['from'], what, v, 'unknown key')
                    continue
                if not fin(v) or v < 0:
                    drop(c['from'], what, v, 'not a non-negative number')
                    continue
                if v > (c_at + PMAX_SLACK_MS - born) / unit:
                    if offline:
                        wait(c['from'], what, v)
                    else:
                        drop(c['from'], what, v, too_many)
                    continue
                if extra and extra(c, u, k, v):
                    continue
                b = base[k] if base is not None and fin(base.get(k)) else 0
                if base is not None and c is not main and base_at is not None and v > b \
                        and v - b > (abs(c_at - base_at) + PMAX_SLACK_MS) / unit:
                    if offline:
                        wait(c['from'], what, v)
                    else:
                        drop(c['from'], what, v, 'grew faster than real time')
                    continue
                out[k] = max(out.get(k, 0), v)
        out['since'] = iso_of(since) if since is not None else iso_of(born)
        if now_ms is not None:
            out['at'] = iso_of(now_ms)
        elif base_at is not None:
            out['at'] = iso_of(base_at)
        return out

    def run_cap(c, u, k, v):
        run_h = u.get('runH') if fin(u.get('runH')) and u.get('runH') > 0 else 0
        if k != 'runH' and v > run_h + PMAX_SLACK_MS / HOUR_MS:
            drop(c['from'], 'use.' + k, v, 'more than his running hours')
            return True
        return False
    use = counters('use', _use_unit, 'more hours than since day 0', run_cap)
    life = counters('life', _life_unit, 'more than the time since day 0', None)

    # aged (AG-6): each life-factor row's amount, from 0 to 1.15 x its curve at Pkeep
    aged = {}
    for c in copies:
        ag = c.get('aged')
        if not isinstance(ag, dict):
            continue
        for k, v in ag.items():
            if not aged_row(curves, k):
                drop(c['from'], 'aged.' + k, v, 'unknown row')
                continue
            if not fin(v) or v < 0:
                drop(c['from'], 'aged.' + k, v, 'not a non-negative number')
                continue
            if v > LIFE_MAX * amount(curves, k, pkeep, a0) + 1e-12:
                if offline:
                    wait(c['from'], 'aged.' + k, v)
                else:
                    drop(c['from'], 'aged.' + k, v, 'above 1.15 x its curve at Pmax')
                continue
            aged[k] = max(aged.get(k, 0), v)

    lines = {}
    for c in copies:
        ln = c.get('lines')
        if not isinstance(ln, dict):
            continue
        for k, v in ln.items():
            row = row_of(curves, k)
            if not row or not row.get('line'):
                drop(c['from'], 'lines.' + k, v, 'unknown line')
                continue
            if not fin(v) or v < 0:
                drop(c['from'], 'lines.' + k, v, 'not a non-negative number')
                continue
            if v > line_max(curves, k, pkeep, a0) + 1e-12:
                if offline:
                    wait(c['from'], 'lines.' + k, v)
                else:
                    drop(c['from'], 'lines.' + k, v, 'above its curve at Pmax x 1.6')
                continue
            lines[k] = max(lines.get(k, 0), v)

    # the owner's answers (DECISIONS GB): every readable answer any ledger copy carries (offline only the phone's own
    # record's), with a Date never one answered after the ceiling, and the seed; the latest answeredAt is current
    answers = [dict(OWNER_CHEST)]

    def answer(frm, e):
        a = to_ms(e.get('answeredAt')) if isinstance(e, dict) else None
        if not isinstance(e, dict) or not fin(e.get('share')) or e['share'] < 0 or e['share'] > 1 or a is None:
            drop(frm, 'owner.chestBellyHair', None, 'unreadable answer')
            return
        if not offline and a > t_keep:
            drop(frm, 'owner.chestBellyHair', e['answeredAt'], 'answered after real time')
            return
        x = {'share': e['share'], 'answeredAt': e['answeredAt'], 'via': e['via'] if isinstance(e.get('via'), str) else None}
        if not any(to_ms(y['answeredAt']) == a and y['share'] == x['share'] and y['via'] == x['via'] for y in answers):
            answers.append(x)
    for c in copies:
        if c.get('ledger') is None or not isinstance(c.get('owner'), dict) or (offline and c is not own):
            continue
        for k in c['owner']:
            if k != 'chestBellyHair':
                drop(c['from'], 'owner.' + k, None, 'unknown key')
        if 'chestBellyHair' not in c['owner']:
            continue
        ch = c['owner']['chestBellyHair']
        if not isinstance(ch, dict):
            drop(c['from'], 'owner.chestBellyHair', None, 'unreadable answer')
            continue
        if isinstance(ch.get('history'), list):
            for e in ch['history']:
                answer(c['from'], e)
        elif 'history' in ch:
            drop(c['from'], 'owner.chestBellyHair.history', None, 'not a list')
        answer(c['from'], {'share': ch.get('share'), 'answeredAt': ch.get('answeredAt'), 'via': ch.get('via')})
    history = _by_answered(answers)
    cur = history[-1]
    owner = {'chestBellyHair': {'share': cur['share'], 'answeredAt': cur['answeredAt'], 'via': cur['via'],
                                'history': history}}

    ledgers = [c for c in copies if c.get('ledger') is not None]
    src = papers_ledger if restore_older else main if main_ok else None
    birthday = src['ledger'].get('birthday') if src and birthday_valid(src['ledger'].get('birthday')) else None
    if not birthday:
        for c in ledgers:
            if birthday_valid(c['ledger'].get('birthday')):
                birthday = c['ledger']['birthday']
                break
    if not birthday and birthday_valid(ctx.get('birthday')):
        birthday = ctx['birthday']
    birthday = _clone(birthday)
    told = {'birthdayN': [], 'notice': {}}
    ms = {}
    for c in ledgers:
        t = c['ledger'].get('told') if isinstance(c['ledger'].get('told'), dict) else {}
        for n in t.get('birthdayN') if isinstance(t.get('birthdayN'), list) else []:
            if is_int(n) and n not in told['birthdayN']:
                told['birthdayN'].append(n)
        for k, v in (t.get('notice') if isinstance(t.get('notice'), dict) else {}).items():
            a = to_ms(v)
            if a is not None and (told['notice'].get(k) is None or a < to_ms(told['notice'][k])):
                told['notice'][k] = iso_of(a)
        for m in c['ledger'].get('milestones') if isinstance(c['ledger'].get('milestones'), list) else []:
            if isinstance(m, dict) and fin(m.get('P')) and m['P'] <= pkeep and m['P'] not in ms:
                ms[m['P']] = _clone(m)
    told['birthdayN'].sort()
    milestones = sorted(ms.values(), key=lambda m: m['P'])

    ledger = None
    waits = False
    if offline and waiting:
        waits = True   # nothing is written while a value waits for a Date
    elif any(c.get('ledger') is not None for c in copies) or ctx.get('expectLedger'):
        def a0_ok(c):
            return of_this_born(c) and id(c) not in a0_bad and fin(c.get('A0')) and _near(c['A0'], a0)
        keep = None
        if restore_older:
            if a0_ok(papers_ledger):
                keep = papers_ledger
        elif a0_ok(main):
            keep = main
        elif a0_ok(papers_ledger):
            keep = papers_ledger
        if offline and keep is not own:
            keep = None    # offline only the phone's own verified record is carried on
        if keep:
            ledger = _clone(keep['ledger'])
            good = keep_good[id(keep)]
            ledger['chain'] = _clone(_chain_of(keep)[:good])
        elif not offline:
            ledger = ledger_new(iso_of(now_ms), iso_of(born), ctx.get('curvesSha'), birthday=birthday, rebuilt=True)
        else:
            waits = True
        if ledger:
            if not offline:
                t_ms = min(cmax if fin(cmax) and cmax > 0 else net, net)
            else:
                t_ms = to_ms(ledger['genesis'].get('at'))
                t_ms = born if t_ms is None else t_ms
                for e in ledger['chain']:
                    a = to_ms(e.get('at'))
                    if a is not None and a > t_ms:
                        t_ms = a
            # a lost calendar birthday falls back to genesis'; an older build's record with none anywhere gets the
            # owner's as its first setting, with a birthday entry (AG-1)
            seeded = False
            if not birthday and birthday_valid(ledger['genesis'].get('birthday')):
                birthday = _clone(ledger['genesis']['birthday'])
            if not birthday:
                birthday = genesis_birthday(None, iso_of(t_ms))
                seeded = True
            ledger['birthday'] = birthday
            ledger['hw'] = {'P': hw_p, 'clockMs': t_ms, 'at': iso_of(t_ms)}
            ledger['use'] = use
            ledger['life'] = life
            ledger['aged'] = aged
            ledger['lines'] = lines
            ledger['told'] = told
            ledger['milestones'] = milestones
            ledger['owner'] = owner
            last_p = ledger['chain'][-1]['P'] if ledger['chain'] else -INF
            e_p = max(hw_p, last_p)
            if restore_older:
                ledger = append(ledger, {'at': iso_of(t_ms), 'kind': 'restore', 'P': e_p, 'clockMs': t_ms, 'olderBorn': True})
            if repairs or (main and not main['check']['ok']):
                ledger = append(ledger, {'at': iso_of(t_ms), 'kind': 'repair', 'P': e_p, 'clockMs': t_ms,
                                         'found': ['%s %s: %s' % (r['from'], r['what'], r['why']) for r in repairs[:20]]})
            if seeded:
                ledger = append(ledger, {'at': iso_of(t_ms), 'kind': 'birthday', 'P': e_p, 'clockMs': t_ms,
                                         'month': birthday['month'], 'day': birthday['day'], 'corrected': 0, 'seeded': True})
            if e_p > hw_p:
                hw_p = e_p
                ledger['hw']['P'] = hw_p
    return {'bornAt': iso_of(born), 'A0': a0, 'P': p, 'Pmax': pmax, 'Pkeep': pkeep, 'high': high, 'hwP': hw_p,
            'pending': offline, 'held': held, 'waiting': waiting, 'clock': clock, 'use': use, 'life': life, 'aged': aged,
            'owner': owner, 'lines': lines, 'birthday': birthday, 'told': told, 'milestones': milestones,
            'ledger': ledger, 'waits': waits, 'repairs': repairs, 'diary': _diary(repairs), 'ask': ask}


def read_age(files, ctx):
    """one request on the server: the Date (held if it runs far ahead), clock, merge, genesis, tick -> {files: {ledger,
    self}, Pvis, floor, P, Pmax, pending, diary, ask, wrote, held, waiting, datePending, dateApplied}. files: {ledger,
    self, page?, papers?}; ctx: {wallMs, net, datePending?, curves, curvesSha, herEra?, birthday?, restore?}. As
    ledger.js readAge."""
    s0 = files.get('self')
    st = {'gate': None, 'gate_diary': []}

    def bail(why):
        gate = st['gate']
        r = {'files': {'ledger': files.get('ledger'), 'self': s0}, 'Pvis': None, 'floor': None, 'P': None, 'Pmax': None,
             'pending': True, 'diary': list(st['gate_diary']), 'ask': None, 'wrote': False, 'held': [], 'waiting': [],
             'datePending': gate['pending'] if gate else None,
             'dateApplied': bool(gate and gate['netMs'] is not None)}
        if why is not None:
            r['why'] = why
        return r
    if ctx.get('herEra'):
        return bail('her era')
    s = s0
    self_born_bad = None
    led = files.get('ledger')
    check = verify_ledger(led) if isinstance(led, dict) else None
    born = s.get('born') if isinstance(s, dict) else None
    if not isinstance(born, dict) or to_ms(born.get('at')) is None:
        g = led['genesis'] if check and check['genesisOk'] else None
        if not g or to_ms(g.get('bornAt')) is None:
            return bail('no day 0 yet')
        self_born_bad = {'value': None if not isinstance(s, dict) else born.get('at') if isinstance(born, dict) else born}
        s = s if isinstance(s, dict) else {}
    self_copy = copy_from_self(s)
    if self_born_bad:
        self_copy['bornAt'] = None
    ledger_copy = copy_from_ledger(led)
    if ledger_copy:
        ledger_copy['check'] = check
    copies = [c for c in [ledger_copy, self_copy] + copy_from_papers(files.get('papers'))
              + [copy_from_page(files.get('page'))] if c]

    # the Date, unless it runs far ahead of the phone's own estimate of now
    wall_ms = ctx.get('wallMs')
    wall = math.floor(wall_ms) if fin(wall_ms) and 0 < wall_ms <= MAX_MS else 0
    lv = last_verified_ms(led, check) if ledger_copy else None
    sb = to_ms(self_copy['bornAt'])
    est = max(wall, clock_clean(self_copy['clock'])['maxSeenMs'], lv if lv is not None else 0, sb if sb is not None else 0)
    gate = date_gate(ctx.get('net'), est, wall_ms, ctx.get('datePending'))
    st['gate'] = gate
    if gate['fresh']:
        st['gate_diary'] = [{'kind': 'date_held', 'dateMs': gate['pending']['dateMs'], 'netMs': gate['pending']['netMs'],
                             'estMs': est}]
    nms = gate['netMs']
    net = ctx.get('net') if nms is not None else None
    high = trust_high_of(copies, nms)
    stored = None
    bound = math.floor(high) + CLOCK_SLACK_MS if high is not None else None
    for c in copies:
        if c.get('clock') is None:
            continue
        k = clock_clean(c['clock'])
        if bound is not None:
            k['maxSeenMs'] = min(k['maxSeenMs'], bound)
            k['trustedMs'] = min(k['trustedMs'], bound)
        stored = {'maxSeenMs': max(stored['maxSeenMs'], k['maxSeenMs']),
                  'trustedMs': max(stored['trustedMs'], k['trustedMs'])} if stored else k
    clock, ev, _capped = clock_step(stored, wall_ms, net, high)
    first = led is None and not isinstance(s.get('agingHw'), dict)
    m = merge_copies(copies, {'curves': ctx['curves'], 'curvesSha': ctx.get('curvesSha'), 'netMs': nms, 'nowMs': nms,
                              'clockMaxMs': clock['maxSeenMs'], 'expectLedger': not first,
                              'birthday': ctx.get('birthday'), 'restore': ctx.get('restore'),
                              'selfBornBad': self_born_bad})
    m_diary = list(st['gate_diary']) + list(m['diary'])
    if m['ask']:
        r = bail(None)
        r['ask'] = m['ask']
        return r
    if m.get('noBorn'):
        return dict(bail('no day 0 inside its bounds'), diary=m_diary)
    if m['waiting']:
        # no Date this run, and a copy above what the phone's own files vouch for: it waits, nothing is written
        hw_waits = any(w['what'] in ('hw.P', 'chain') for w in m['waiting'])
        return dict(bail('waits for a Date'), Pvis=None if hw_waits else m['hwP'], floor=m['hwP'], diary=m_diary,
                    waiting=m['waiting'])
    ledger = m['ledger']
    if not ledger and nms is None:
        # no Date this run and no verified record to carry on: a new genesis waits for the first Date
        return dict(bail('genesis waits for a Date'), Pvis=m['hwP'], floor=m['hwP'], diary=m_diary, held=m['held'])
    t_ms = min(clock['maxSeenMs'], nms) if nms is not None else None
    if not ledger:
        ledger = ledger_new(iso_of(nms), m['bornAt'], ctx.get('curvesSha'), birthday=m['birthday'], p=m['hwP'],
                            clock_ms=t_ms)
        ledger['hw']['P'] = max(ledger['hw']['P'], m['hwP'])
    diary = list(m_diary)
    if ev:
        diary.append({'kind': ev, 'phoneMs': math.floor(wall_ms), 'clockMs': clock['maxSeenMs']})
    if ev in ('clock_back', 'clock_ahead'):
        last_kind = ledger['chain'][-1]['kind'] if ledger['chain'] else None
        if last_kind != ev:
            ledger = append(ledger, {'at': iso_of(t_ms if t_ms is not None else ledger['hw']['clockMs']), 'kind': ev,
                                     'P': ledger['hw']['P'], 'clockMs': clock['maxSeenMs']})
    if t_ms is not None:
        ledger = tick(ledger, t_ms, ledger['hw']['P'])
    # self.json's clock is never behind the time its own hw.P stands for (as in ledger.js readAge)
    t_hw = min(MAX_MS, math.ceil(to_ms(ledger['genesis']['bornAt']) + (ledger['hw']['P'] - ledger['genesis']['A0']) * YEAR_MS) + 1)
    clock = dict(clock, maxSeenMs=max(clock['maxSeenMs'], t_hw))
    self_out = dict(s, clock=clock, agingHw={'P': ledger['hw']['P'], 'A0': ledger['genesis']['A0'],
                                             'birthday': ledger['genesis'].get('birthday')})
    if self_born_bad:
        # a half-written day 0 put back from genesis (logged above as aging_repair)
        b = born if isinstance(born, dict) else {}
        self_out['born'] = dict(b, at=ledger['genesis']['bornAt'],
                                **{'from': b['from'] if isinstance(b.get('from'), str) else 'aging record'})
    elif to_ms(born['at']) != to_ms(ledger['genesis']['bornAt']):
        self_out['born'] = dict(born, at=ledger['genesis']['bornAt'])
    return {'files': {'ledger': ledger, 'self': self_out}, 'Pvis': ledger['hw']['P'], 'floor': ledger['hw']['P'],
            'P': m['P'], 'Pmax': m['Pmax'], 'pending': m['pending'], 'diary': diary, 'ask': None, 'wrote': True,
            'held': m['held'], 'waiting': [], 'datePending': gate['pending'], 'dateApplied': nms is not None}


