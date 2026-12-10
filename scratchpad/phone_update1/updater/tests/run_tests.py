#!/usr/bin/env python3
"""Rehearse update.sh on a simulated 9 Dec phone (RELEASE_PLAN §4.10). Run: python3 -I run_tests.py [group ...]

The sim: sim/home/taylor-live is a copy of LIVE's code (the 9 Dec zip's file set), vendor/ a link to an empty
sim/vendor_ro (so any vendor write would show), fake data, and a dummy key sentinel at test_key_sentinel.txt named by
TAYLOR_TEST_KEY_FILE (never a venice_key.txt, never a real key). Servers run with TAYLOR_NO_RUNNER=1,
TAYLOR_NO_SENSES=1 and TAYLOR_TEST_VENICE_URL on a dead local port, and no key: no Venice traffic is possible.
Every updater run goes through dash. LIVE is only read (its sha list is checked at the start and the end).
"""
import hashlib, json, os, re, shutil, signal, socket, stat, subprocess, sys, time, urllib.request, zipfile

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
P1 = S + '/phone_update1'
UPD_DIR = P1 + '/updater'
UPDATER = UPD_DIR + '/update.sh'
MAKER = UPD_DIR + '/make_update_zip.py'
LIVE = '/home/user/kyoko-agent/taylor/live'
LIVE_SHA = S + '/hands_build/notes/LIVE_sha_before.txt'
SIM = P1 + '/sim'
HOME = SIM + '/home'
APP = HOME + '/taylor-live'
UHOME = HOME + '/taylor-updates'
DL = SIM + '/Download'
GOLD = SIM + '/golden'
VRO = SIM + '/vendor_ro'
REL = SIM + '/release'
ZIPS = SIM + '/zips'
BAD = SIM + '/bad'
BTEST = SIM + '/btest'
SENT_NAME = 'test_key_sentinel.txt'
SENT = APP + '/' + SENT_NAME
RUNSTATE = {'mind.json', 'runner.token', 'reply.token', 'port', 'serve.lock', 'stopped', 'boot.log', 'boot.log.1'}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
RESULTS = []
LOG = []
VOLATILE = {'self.json'}     # compared apart from its clock (self_wo_clock)


def out(*a):
    line = ' '.join(str(x) for x in a)
    LOG.append(line)
    print(line, flush=True)


def check(name, ok, detail=''):
    RESULTS.append({'check': name, 'ok': bool(ok), 'detail': str(detail)[:600]})
    out(('PASS ' if ok else 'FAIL ') + name + (('  -- ' + str(detail)[:300]) if detail and not ok else ''))
    return ok


def rm_exact(path):
    """Delete only inside the sim, by its exact absolute path."""
    assert os.path.isabs(path) and path.startswith(SIM + '/') and '..' not in path, path
    if os.path.islink(path) or os.path.isfile(path):
        os.unlink(path)
    elif os.path.isdir(path):
        shutil.rmtree(path)


def sha(p):
    assert 'venice_key' not in os.path.basename(p).lower()
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def live_list():
    out_ = {}
    with open(LIVE_SHA) as f:
        for line in f:
            s, p = line.rstrip('\n').split('  ', 1)
            out_[p[2:] if p.startswith('./') else p] = s
    return out_


# --- the 9 Dec file set (build_zips_alive3.py's rules), copied from LIVE ------------------------------------------

def phone_file_set():
    res = []
    for p in sorted(live_list()):
        n = os.path.basename(p)
        if p.startswith(('data/', 'vendor/', 'tests/clips/', 'persona/archive/')) or p == 'tests/voice-cands.html':
            continue
        if 'venice_key' in n.lower() or 'canon' in n.lower() or re.search(r'(\.pyc|\.orig|\.log|\.DS_Store|~)$', n):
            continue
        res.append(p)
    return res


def copy_code(dst):
    os.makedirs(dst)
    for p in phone_file_set():
        d = os.path.join(dst, p)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(os.path.join(LIVE, p), d)
    os.makedirs(os.path.join(dst, 'data'), exist_ok=True)


def code_snapshot(app):
    """{path: (sha, mode)} for every file outside data/ (vendor is a link; the sentinel is left unread)."""
    res = {}
    for root, dirs, files in os.walk(app):
        rel = os.path.relpath(root, app)
        if rel == '.':
            dirs[:] = [d for d in dirs if d not in ('data',)]
        for n in files:
            p = os.path.join(root, n)
            r = os.path.relpath(p, app)
            if r == SENT_NAME or os.path.islink(p):
                continue
            res[r] = (sha(p), stat.S_IMODE(os.lstat(p).st_mode))
    return res


def data_snapshot(app):
    res = {}
    d = os.path.join(app, 'data')
    for root, dirs, files in os.walk(d):
        for n in files:
            p = os.path.join(root, n)
            res[os.path.relpath(p, d)] = sha(p)
        for n in dirs:
            res[os.path.relpath(os.path.join(root, n), d) + '/'] = 'dir'
    return res


def self_wo_clock(app):
    with open(os.path.join(app, 'data', 'self.json'), encoding='utf-8') as f:
        s = json.load(f)
    s.pop('clock', None)
    return s


def records_same(a, b, app_a_self=None, app_b_self=None):
    """His records: every data file except run state (and the files a plain start rewrites, compared below)."""
    keys = sorted(set(a) | set(b))
    diff = [k for k in keys if a.get(k) != b.get(k) and k.split('/')[0] not in RUNSTATE and not k.startswith('tmp/')
            and k not in VOLATILE]
    return diff


def sentinel_reset():
    st = os.stat(SENT)
    os.utime(SENT, ns=(1_000_000_000, st.st_mtime_ns))


def sentinel_ok(label, want_sha):
    st = os.stat(SENT)
    check(label + ': key sentinel never read (atime unchanged)', st.st_atime_ns == 1_000_000_000, st.st_atime_ns)
    check(label + ': key sentinel byte-identical', sha(SENT) == want_sha)
    sentinel_reset()        # that hash was the test's own read


def no_key_names(label):
    bad = []
    for root, dirs, files in os.walk(SIM):
        for n in dirs + files:
            if 'venice_key' in n.lower():
                bad.append(os.path.join(root, n))
    check(label + ': no file or folder with a key name anywhere in the sim', not bad, bad)


def vendor_untouched(label):
    files = [os.path.join(r, n) for r, _, fs in os.walk(VRO) for n in fs]
    check(label + ': vendor (linked) never written', not files, files)


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def base_env(port=None):
    e = dict(os.environ)
    for k in list(e):
        if k.startswith('TAYLOR_') or k == 'VENICE_API_KEY':
            e.pop(k)
    e.update({'TAYLOR_NO_RUNNER': '1', 'TAYLOR_NO_SENSES': '1', 'TAYLOR_TEST_VENICE_URL': 'http://127.0.0.1:9/',
              'TAYLOR_TERMUX_TIMEOUT_S': '1', 'TAYLOR_TEST_KEY_FILE': SENT, 'TAYLOR_UPDATE_APP': APP,
              'TAYLOR_UPDATE_HOME': UHOME, 'TAYLOR_UPDATE_DOWNLOADS': DL, 'TAYLOR_UPDATE_WAIT_S': '150'})
    return e


def get(port, path, timeout=10):
    try:
        r = OPENER.open('http://127.0.0.1:%d%s' % (port, path), timeout=timeout)
        return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b''
    except Exception:
        return None, b''


def getj(port, path):
    st, b = get(port, path)
    if st != 200:
        return None
    try:
        return json.loads(b.decode('utf-8'))
    except ValueError:
        return None


def sim_procs():
    """serve.py processes of the sim app (only ever started by this test or by the updater under test)."""
    res = []
    for pid in os.listdir('/proc'):
        if not pid.isdigit():
            continue
        try:
            with open('/proc/%s/cmdline' % pid, 'rb') as f:
                args = [a.decode('utf-8', 'replace') for a in f.read().split(b'\0') if a]
            cwd = os.readlink('/proc/%s/cwd' % pid)
        except OSError:
            continue
        if len(args) >= 2 and os.path.basename(args[0]).startswith('python') and any(
                os.path.basename(a) == 'serve.py' and os.path.realpath(os.path.join(cwd, a)) == APP + '/serve.py'
                for a in args[1:]):
            res.append(int(pid))
    return res


def start_server(port, wait=180):
    subprocess.run(['sh', '-c', 'nohup python3 serve.py --port %d >> data/boot.log 2>&1 &' % port], cwd=APP,
                   env=base_env(), stdin=subprocess.DEVNULL, timeout=30, start_new_session=True)
    end = time.time() + wait
    while time.time() < end:
        b = getj(port, '/api/boot')
        if isinstance(b, dict):
            return b
        time.sleep(0.5)
    return None


def stop_server(wait=30):
    pids = sim_procs()
    for p in pids:
        os.kill(p, signal.SIGTERM)
    end = time.time() + wait
    while time.time() < end and sim_procs():
        time.sleep(0.3)
    left = sim_procs()
    for p in left:
        os.kill(p, signal.SIGKILL)
    return pids


def run_upd(args, env=None, script=None, timeout=600):
    t = time.time()
    cmd = ['dash', script or os.path.join(APP, 'update.sh')] + list(args)
    r = subprocess.run(cmd, env=env or base_env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=timeout)
    text = r.stdout.decode('utf-8', 'replace')
    out('  $ %s  (exit %d, %.1fs)' % (' '.join(['dash', os.path.basename(cmd[1])] + list(args)), r.returncode,
                                       time.time() - t))
    for line in text.splitlines():
        out('    | ' + line)
    return r.returncode, text


def fresh_app():
    if sim_procs():
        stop_server()
    for p in (APP, UHOME):
        if os.path.lexists(p):
            rm_exact(p)
    subprocess.run(['cp', '-a', GOLD + '/taylor-live', APP], check=True)
    os.makedirs(UHOME)


# --- release trees and zips ----------------------------------------------------------------------------------------

def edit(path, old, new, count=1):
    with open(path, encoding='utf-8') as f:
        s = f.read()
    assert s.count(old) == count, (path, old)
    s = s.replace(old, new)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(s)
    shutil.copymode(path, tmp)
    os.replace(tmp, path)


def append(path, text):
    with open(path, 'a', encoding='utf-8') as f:
        f.write(text)


def set_build(tree, b):
    edit(tree + '/serve.py', "BUILD_ID = 'alive3-a'", "BUILD_ID = '%s'" % b)
    edit(tree + '/js/config.js', "export const BUILD_ID = 'alive3-a';", "export const BUILD_ID = '%s';" % b)


def make(tree, uid, title, from_build='alive3-a', extra=()):
    r = subprocess.run([sys.executable, '-I', MAKER, '--new', tree, '--base-sums', LIVE_SHA, '--from-build', from_build,
                        '--id', uid, '--title', title, '--out', ZIPS] + list(extra),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    text = r.stdout.decode()
    for line in text.splitlines():
        out('    | ' + line)
    return r.returncode, os.path.join(ZIPS, 'taylor-update-%s.zip' % uid), text


def build_releases():
    out('== building release trees and zips')
    for p in (REL, ZIPS, BAD, BTEST):
        if os.path.lexists(p):
            rm_exact(p)
        os.makedirs(p)
    t1 = REL + '/t1'
    copy_code(t1)
    os.rmdir(t1 + '/data')
    set_build(t1, 'alive3-t1')
    old_doc = sha(t1 + '/persona/Taylor_ID.txt')
    append(t1 + '/persona/Taylor_ID.txt', '\n(updater test t1: this line exists only in the test release.)\n')
    edit(t1 + '/js/config.js', old_doc, sha(t1 + '/persona/Taylor_ID.txt'))
    append(t1 + '/js/mind.js', '\n// updater test t1\n')
    append(t1 + '/tools/taylor-reply.sh', '\n# updater test t1\n')
    with open(t1 + '/js/upd_t1_added.js', 'w') as f:
        f.write('export const UPD_T1 = 1;\n')
    os.makedirs(t1 + '/js/updtest')
    with open(t1 + '/js/updtest/new_dir_file.js', 'w') as f:
        f.write('export const UPD_T1_DIR = 2;\n')
    os.unlink(t1 + '/tests/asr-test.html')
    rc, za, txt = make(t1, '20261211-1', 'Updater test t1',
                       extra=['--note', 'Test note: his thoughts run deeper.', '--note', 'Tap Accept once for his updated file.'])
    check('maker: builds zip A (t1) from a modified LIVE copy', rc == 0 and os.path.isfile(za), txt[-300:])
    rc, zw, txt = make(t1, '20261211-4', 'Wrong base', from_build='alive3-zz')
    check('maker: builds zip W (from alive3-zz)', rc == 0)
    rc, zs, txt = make(t1, '20261211-5', 'Needs space', extra=['--min-free-mb', '100000'])
    check('maker: builds zip S (min_free_mb 100000)', rc == 0)
    rc, zx, txt = make(t1, '20261211-6', 'Same build again', from_build='alive3-t1')
    check('maker: refuses when the new tree still has the from build', rc == 2 and 'still has BUILD_ID' in txt, txt)

    tf = REL + '/tf'
    copy_code(tf)
    os.rmdir(tf + '/data')
    set_build(tf, 'alive3-tf')
    edit(tf + '/serve.py', "if __name__ == '__main__':\n    sys.exit(main() or 0)",
         "if __name__ == '__main__':\n    sys.exit(1)     # updater test: a valid serve.py that does not start")
    rc, zf, txt = make(tf, '20261211-2', 'Updater test tf (does not start)')
    check('maker: builds zip F (serve.py exits 1)', rc == 0)

    tj = REL + '/tj'
    copy_code(tj)
    os.rmdir(tj + '/data')
    set_build(tj, 'alive3-tj')
    append(tj + '/js/mind.js', '\nexport const = ;\n')
    rc, zj, txt = make(tj, '20261211-3', 'Updater test tj (a js syntax error)')
    check('maker: builds zip J (js syntax error)', rc == 0)

    # zip A's contents, as built
    with zipfile.ZipFile(za) as z:
        names = z.namelist()
        man = json.loads(z.read('taylor-update/UPDATE.json'))
        same_upd = z.read('taylor-update/update.sh') == z.read('taylor-update/files/update.sh')
        modes = {i.filename: (i.external_attr >> 16) for i in z.infolist()}
    check('zip A: only taylor-update/ entries; no data/, no key name, no vendor',
          all(n.startswith('taylor-update/') and '/data/' not in n and 'venice_key' not in n.lower()
              and '/vendor/' not in n for n in names), names)
    check('zip A: files = mind.js, config.js, serve.py, Taylor_ID.txt, taylor-reply.sh, 2 added js, update.sh',
          sorted(man['files']) == sorted(['js/config.js', 'js/mind.js', 'js/upd_t1_added.js',
                                           'js/updtest/new_dir_file.js', 'persona/Taylor_ID.txt', 'serve.py',
                                           'tools/taylor-reply.sh', 'update.sh']), sorted(man['files']))
    check('zip A: delete = tests/asr-test.html; base names every replaced/deleted file',
          man['delete'] == ['tests/asr-test.html'] and sorted(man['base']) == sorted(
              ['js/config.js', 'js/mind.js', 'persona/Taylor_ID.txt', 'serve.py', 'tools/taylor-reply.sh',
               'tests/asr-test.html']), (man['delete'], sorted(man['base'])))
    check('zip A: identity.changes with the new sha; from alive3-a to alive3-t1; setup none',
          man['identity']['changes'] and man['from_builds'] == ['alive3-a'] and man['to_build'] == 'alive3-t1'
          and man['setup'] == [], man['identity'])
    check('zip A: the two update.sh copies identical; modes 0755 for update.sh and taylor-reply.sh',
          same_upd and stat.S_IMODE(modes['taylor-update/files/update.sh']) == 0o755
          and stat.S_IMODE(modes['taylor-update/files/tools/taylor-reply.sh']) == 0o755
          and man['files']['tools/taylor-reply.sh']['mode'] == '0755')
    for t in (t1, tf, tj):
        rm_exact(t)
    return {'A': za, 'W': zw, 'S': zs, 'F': zf, 'J': zj}


def builder_refusals():
    out('== builder refusals')
    t = BTEST + '/tree'
    os.makedirs(t + '/js')
    os.makedirs(t + '/data')
    with open(t + '/serve.py', 'w') as f:
        f.write("BUILD_ID = 'alive3-b'\n")
    with open(t + '/js/config.js', 'w') as f:
        f.write("export const BUILD_ID = 'alive3-b';\n")
    with open(t + '/data/memory.json', 'w') as f:
        f.write('{"fake": true}\n')
    base = BTEST + '/base.sha'
    with open(base, 'w') as f:
        f.write('%s  ./serve.py\n' % ('0' * 64))
    def mk(extra, uid):
        r = subprocess.run([sys.executable, '-I', MAKER, '--new', t, '--base-sums', base, '--from-build', 'alive3-a',
                            '--id', uid, '--title', 'b', '--out', BTEST + '/out'] + extra,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        return r.returncode, r.stdout.decode()
    rc, txt = mk([], '20261211-1')
    check('maker: refuses a tree with a file under data/', rc == 2 and 'under data/' in txt, txt)
    rc, txt = mk(['--ignore-data'], '20261211-2')
    ok = rc == 0
    if ok:
        with zipfile.ZipFile(BTEST + '/out/taylor-update-20261211-2.zip') as z:
            ok = not any('data/' in n for n in z.namelist())
    check('maker: --ignore-data leaves data/ out of the zip', ok, txt)
    # a name holding "venice_key" (not venice_key.txt itself, which is never created): refused by name, never opened
    kn = t + '/js/dummy_venice_key_name.txt'
    with open(kn, 'w') as f:
        f.write('dummy, not a key\n')
    rc, txt = mk(['--ignore-data'], '20261211-3')
    check('maker: refuses a tree holding a key-named file', rc == 2 and 'key file' in txt, txt)
    rm_exact(kn)
    os.symlink('/etc/hostname', t + '/js/link.js')
    rc, txt = mk(['--ignore-data'], '20261211-4')
    check('maker: refuses a link outside vendor/', rc == 2 and 'links outside vendor' in txt, txt)
    rm_exact(t + '/js/link.js')
    os.makedirs(t + '/persona')
    with open(t + '/persona/Taylor_ID.txt', 'w') as f:
        f.write('a changed identity file\n')
    rc, txt = mk(['--ignore-data'], '20261211-5')
    check('maker: refuses a changed identity file whose sha is not in js/config.js', rc == 2 and 'sha256' in txt, txt)


def rezip(src, dst, mutate):
    """Copy zip A with a change, keeping it otherwise valid (UPDATE.json and SHA256SUMS recomputed unless told)."""
    with zipfile.ZipFile(src) as z:
        ents = [(i.filename, z.read(i.filename), i.external_attr) for i in z.infolist()]
    man = json.loads(dict((n, d) for n, d, _ in ents)['taylor-update/UPDATE.json'])
    ents, man, resum = mutate(ents, man)
    if resum:
        sums = {}
        for n, d, a in ents:
            if n.startswith('taylor-update/files/') or n == 'taylor-update/update.sh':
                sums[n[len('taylor-update/'):]] = hashlib.sha256(d).hexdigest()
        ents = [(n, d, a) for n, d, a in ents if n not in ('taylor-update/UPDATE.json', 'taylor-update/SHA256SUMS')]
        ents.append(('taylor-update/UPDATE.json', json.dumps(man).encode(), 0o100644 << 16))
        ents.append(('taylor-update/SHA256SUMS', ''.join('%s  %s\n' % (v, k) for k, v in sorted(sums.items())).encode(),
                     0o100644 << 16))
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, d, a in ents:
            zi = zipfile.ZipInfo(n, (2026, 12, 11, 12, 0, 0))
            zi.external_attr = a
            zi.create_system = 3
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, d)
    return dst


def add_file(path, data=b'dummy, not real\n', attr=0o100644 << 16, in_manifest=True):
    def m(ents, man):
        ents = ents + [('taylor-update/files/' + path, data, attr)]
        if in_manifest:
            man['files'][path] = {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data), 'mode': '0644'}
        return ents, man, True
    return m


def bad_zips(Z):
    out('== bad zips (built in memory from zip A, dummy content)')
    za = Z['A']
    B = {}
    B['data entry'] = (rezip(za, BAD + '/b_data.zip', add_file('data/memory.json')), 'his data folder')
    B['venice_key.txt entry'] = (rezip(za, BAD + '/b_key1.zip', add_file('venice_key.txt')), 'key file')
    B['VENICE_KEY.TXT entry'] = (rezip(za, BAD + '/b_key2.zip', add_file('VENICE_KEY.TXT')), 'key file')
    B['js/venice_key.txt entry'] = (rezip(za, BAD + '/b_key3.zip', add_file('js/venice_key.txt')), 'key file')
    B['the TAYLOR_TEST_KEY_FILE path'] = (rezip(za, BAD + '/b_key4.zip', add_file(SENT_NAME)), 'key file')
    B['../x entry'] = (rezip(za, BAD + '/b_dotdot.zip', lambda e, m: (e + [('taylor-update/files/../x', b'x', 0o100644 << 16)], m, False)), '".." path part')
    B['/abs entry'] = (rezip(za, BAD + '/b_abs.zip', lambda e, m: (e + [('/abs/x', b'x', 0o100644 << 16)], m, False)), 'outside taylor-update')
    B['symlink entry'] = (rezip(za, BAD + '/b_link.zip', add_file('js/evil.js', b'mind.js', 0o120777 << 16)), 'not a plain file')
    with open(za, 'rb') as f:
        raw = f.read()
    with zipfile.ZipFile(za) as z:
        zi = z.getinfo('taylor-update/files/js/mind.js')
        off = zi.header_offset + 30 + len(zi.filename) + len(zi.extra) + zi.compress_size // 2
    cor = bytearray(raw)
    for i in range(off, off + 64):
        cor[i] ^= 0x5A
    with open(BAD + '/b_corrupt.zip', 'wb') as f:
        f.write(bytes(cor))
    B['corrupt zip'] = (BAD + '/b_corrupt.zip', 'testzip')
    with open(BAD + '/b_trunc.zip', 'wb') as f:
        f.write(raw[:len(raw) * 3 // 5])
    B['truncated zip'] = (BAD + '/b_trunc.zip', 'damaged')

    def sums_mismatch(ents, man):
        e2 = []
        for n, d, a in ents:
            if n == 'taylor-update/files/js/mind.js':
                d = d[:-2] + (b'X' if d[-2:-1] != b'X' else b'Y') + d[-1:]
            e2.append((n, d, a))
        return e2, man, False
    B['SHA256SUMS mismatch'] = (rezip(za, BAD + '/b_sums.zip', sums_mismatch), 'SHA256SUMS differs')
    B['wrong from_builds'] = (Z['W'], 'This update is for alive3-zz; you have alive3-a.')
    def vend(ents, man):
        ents, man, r = add_file('vendor/kokoro/x.bin')(ents, man)
        return ents, man, r
    B['vendor path not in engine'] = (rezip(za, BAD + '/b_vendor.zip', vend), 'vendor path not in engine')
    return B


# --- the groups ----------------------------------------------------------------------------------------------------

def group_setup():
    out('== setup: LIVE check, the sim, fake data, settle')
    ll = live_list()
    bad = [p for p, s in ll.items() if not os.path.isfile(os.path.join(LIVE, p)) or sha(os.path.join(LIVE, p)) != s]
    check('LIVE matches LIVE_sha_before.txt (start)', not bad, bad[:5])
    for p in (APP, UHOME, GOLD, VRO, DL):
        if os.path.lexists(p):
            rm_exact(p)
    for d in ('asr', 'kokoro', 'mediapipe', 'voice'):
        os.makedirs(os.path.join(VRO, d))
    os.makedirs(HOME, exist_ok=True)
    os.makedirs(DL)
    os.makedirs(UHOME)
    copy_code(APP)
    os.symlink(VRO, APP + '/vendor')
    os.makedirs(APP + '/persona/archive')
    with open(APP + '/persona/archive/taylor.md', 'w') as f:
        f.write('fake earlier identity file for the updater test\n')
    with open(SENT, 'w') as f:
        f.write('dummy-test-key-sentinel-not-a-key\n')
    cs = code_snapshot(APP)
    want = {p: s for p, s in ll.items() if p in set(phone_file_set())}
    check('sim code = the 9 Dec file set of LIVE, byte for byte (%d files)' % len(want),
          all(cs.get(p, (None,))[0] == s for p, s in want.items()))

    port = free_port()
    t = time.time()
    boot = start_server(port)
    check('old serve.py starts on an empty data folder (%.1fs)' % (time.time() - t), isinstance(boot, dict))
    people = getj(port, '/api/people')
    house = boot.get('house') if boot else None
    stop_server()
    rm_exact(APP + '/data')
    os.makedirs(APP + '/data')
    D = APP + '/data'
    now = int(time.time() * 1000)
    iso = time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(now / 1000 - 86400 * 3))
    doc = APP + '/persona/Taylor_ID.txt'
    dsha, dbytes = sha(doc), os.path.getsize(doc)

    def w(rel, obj, raw=False):
        p = os.path.join(D, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(obj if raw else json.dumps(obj, indent=1))
    w('memory.json', {'version': 3, 'created': now - 86400000 * 3,
                      'life': {'mood': {'valence': 0.3, 'arousal': 0.2}, 'needs': {'company': 0.6, 'rest': 0.4},
                               'felt': 'fake felt state for the updater test'},
                      'gossip': [], 'history': [{'role': 'user', 'content': 'hey (fake)', 'at': iso},
                                                {'role': 'assistant', 'content': 'hey yourself (fake)', 'at': iso}],
                      'summaries': [], 'stats': {'turns': 1, 'firstMet': iso, 'lastHeard': iso}})
    w('memory.rev', '5\n', raw=True)
    if isinstance(people, dict):
        try:
            people['people']['owner']['names'].append({'name': 'Sam Fakename', 'at': iso, 'from': 'they said'})
        except (KeyError, TypeError, AttributeError):
            pass
        people['rev'] = 3
    w('people.json', people or {'version': 1})
    w('self.json', {'version': 1, 'identity': {'file': 'persona/Taylor_ID.txt', 'sha256': dsha, 'bytes': dbytes,
                                               'recordedAt': iso, 'history': [{'sha256': dsha, 'at': iso,
                                                                               'how': 'first setup'}]},
                    'setup': {'done': True, 'at': iso, 'grants': {}}, 'born': {'at': iso, 'from': 'first words'},
                    'clock': {'maxSeenMs': 0, 'trustedMs': 0}, 'notes': ['fake note']})
    w('identity/%s.txt' % dsha, open(doc, encoding='utf-8').read(), raw=True)
    w('aging.json', {'version': 0, 'genesis': {'born': iso, 'note': 'fake aging ledger for the updater test'},
                     'entries': [{'at': iso, 'kind': 'fake'}]})
    w('diary.jsonl', json.dumps({'at': iso, 'kind': 'fake', 'text': 'fake diary line 1'}) + '\n' +
      json.dumps({'at': iso, 'kind': 'fake', 'text': 'fake diary line 2'}) + '\n', raw=True)
    w('autobiography.jsonl', json.dumps({'at': iso, 'text': 'fake: I got a new phone'}) + '\n', raw=True)
    w('settings.json', {'model': ''})
    if isinstance(house, dict):
        house['switches']['will'] = 'on'
        house['quietHours']['start'] = '22:30'
        house['updatedAt'] = now - 3600000
    w('house.json', house or {})
    w('set_aside/20261201-earlier/notes.txt', 'fake earlier era notes\n', raw=True)
    w('archive/memory_v1_original.json', {'fake': True})

    H = []
    for i in (1, 2):
        t = time.time()
        boot = start_server(port)
        ok = isinstance(boot, dict) and boot.get('identity', {}).get('status') == 'ok' and boot.get('setupDone')
        p2 = getj(port, '/api/people')
        getj(port, '/api/self')
        get(port, '/')
        check('settle run %d: old serve.py runs on the fake data, identity ok (%.1fs)' % (i, time.time() - t), ok,
              (boot or {}).get('identity', {}).get('status'))
        if i == 1:
            check('his people record loads (the fake name is there)', 'Sam Fakename' in json.dumps(p2), '')
        stop_server()
        H.append(data_snapshot(APP))
    vol = sorted(k for k in set(H[0]) | set(H[1]) if H[0].get(k) != H[1].get(k))
    out('  files a plain start/stop rewrites:', vol)
    VOLATILE.update(k for k in vol if k == 'self.json')
    other = [k for k in vol if k.split('/')[0] not in RUNSTATE and k != 'self.json']
    check('a plain start rewrites only run state and self.json (clock)', not other, other)
    os.makedirs(GOLD)
    subprocess.run(['cp', '-a', APP, GOLD + '/taylor-live'], check=True)
    return port


def group_refusals(Z, B):
    out('== refusals: bad zips, no space, wrong build, local change (him stopped)')
    fresh_app()
    c0, d0, s0 = code_snapshot(APP), data_snapshot(APP), sha(SENT)
    sentinel_reset()
    for name, (zp, expect) in B.items():
        rc, txt = run_upd([zp], script=UPDATER)
        logt = open(UHOME + '/update.log').read() if os.path.isfile(UHOME + '/update.log') else ''
        ok = rc == 2 and code_snapshot(APP) == c0 and data_snapshot(APP) == d0
        check('bad zip refused, nothing changed: ' + name, ok, 'rc=%s' % rc)
        check('  ...for the right reason: ' + name, expect in txt or expect in logt, expect)
        stages = [n for n in os.listdir(UHOME) if n.startswith('stage-')]
        check('  ...no stage folder left: ' + name, not stages, stages)
    no_key_names('bad zips')
    import fcntl
    fd = os.open(UHOME + '/.lock', os.O_RDWR | os.O_CREAT, 0o600)
    fcntl.flock(fd, fcntl.LOCK_EX)
    rc, txt = run_upd([Z['A']], script=UPDATER)
    os.close(fd)
    check('a second update while one runs: "Another update is running.", nothing changed',
          rc == 2 and 'Another update is running.' in txt and code_snapshot(APP) == c0)
    rc, txt = run_upd([], script=UPDATER)
    check('no zip in Download: refused, nothing changed', rc == 2 and 'No update zip found' in txt
          and code_snapshot(APP) == c0)
    rc, txt = run_upd([Z['S']], script=UPDATER)
    check('no space (min_free_mb 100000): refused, nothing changed',
          rc == 2 and 'Not enough free space' in txt and code_snapshot(APP) == c0 and data_snapshot(APP) == d0)
    rc, txt = run_upd(['--check', Z['A']], script=UPDATER)
    check('--check on zip A: looks good, changes nothing',
          rc == 0 and 'looks good' in txt and code_snapshot(APP) == c0 and data_snapshot(APP) == d0)
    # a local change on a file the update replaces
    append(APP + '/js/mind.js', '\n// changed on this phone\n')
    local = sha(APP + '/js/mind.js')
    c1 = code_snapshot(APP)
    rc, txt = run_upd([Z['A']], script=UPDATER)
    check('local change: refused, lists js/mind.js, nothing changed',
          rc == 2 and 'js/mind.js' in txt and '--force' in txt and code_snapshot(APP) == c1
          and data_snapshot(APP) == d0)
    rc, txt = run_upd([Z['A'], '--force', '--no-start'], script=UPDATER)
    bk = [n for n in os.listdir(UHOME) if n.startswith('backup-')]
    bsha = sha(os.path.join(UHOME, bk[0], 'files', 'js', 'mind.js')) if len(bk) == 1 else None
    check('--force applies; the backup holds the phone\'s own copy of js/mind.js',
          rc == 0 and bsha == local and sha(APP + '/js/mind.js') == json.loads(
              zipfile.ZipFile(Z['A']).read('taylor-update/UPDATE.json'))['files']['js/mind.js']['sha256'], (rc, bsha))
    check('--force --no-start: his whole data folder byte-identical (he never ran)', data_snapshot(APP) == d0)
    sentinel_ok('refusals', s0)
    vendor_untouched('refusals')


def group_happy(Z):
    out('== happy path from the first-time line, run twice, --rollback, old-on-new, --rollback again')
    fresh_app()
    port = free_port()
    t = time.time()
    boot0 = start_server(port)
    check('his old server is running before the update (%.1fs)' % (time.time() - t), isinstance(boot0, dict))
    c0, d0, s0 = code_snapshot(APP), data_snapshot(APP), sha(SENT)
    sentinel_reset()
    self0 = self_wo_clock(APP)
    shutil.copy2(Z['A'], DL + '/taylor-update-20261211-1.zip')
    shutil.copy2(Z['F'], DL + '/taylor-update-20261210-9.zip')     # older by name: must not be picked
    man = json.loads(zipfile.ZipFile(Z['A']).read('taylor-update/UPDATE.json'))
    first = 'cd %s && unzip -o -j %s taylor-update/update.sh && dash update.sh' % (APP, DL + '/taylor-update-20261211-1.zip')
    t = time.time()
    r = subprocess.run(['dash', '-c', first], env=base_env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=600)
    txt = r.stdout.decode('utf-8', 'replace')
    out('  $ dash -c "cd APP && unzip -o -j ZIP taylor-update/update.sh && dash update.sh"  (exit %d, %.1fs)'
        % (r.returncode, time.time() - t))
    for line in txt.splitlines():
        out('    | ' + line)
    check('first-time line under dash: exit 0, picks the newest zip by name', r.returncode == 0
          and 'Taylor update 20261211-1' in txt, r.returncode)
    for want in ('Checked the update.', 'Stopped him.', 'Saved the old version in', 'Put in 7 new file(s). Took out 1',
                 'Starting him...', "He's up.", 'Test note: his thoughts run deeper.', 'Done. Open Chrome'):
        check('  prints: ' + want, want in txt)
    c1 = code_snapshot(APP)
    okc = all(c1.get(p, (None,))[0] == e['sha256'] and c1[p][1] == int(e['mode'], 8) for p, e in man['files'].items())
    check('code changed: every file of the zip in place with its sha and mode', okc)
    check('the deleted file is gone; the new folder is there',
          'tests/asr-test.html' not in c1 and 'js/updtest/new_dir_file.js' in c1)
    untouched = [p for p in c0 if p not in man['files'] and p not in man['delete'] and c1.get(p) != c0[p]]
    check('every other code file untouched', not untouched, untouched[:5])
    d1 = data_snapshot(APP)
    diff = records_same(d0, d1)
    check('his records byte-identical (memory, people, day 0 via self, aging ledger, diary, settings, house, identity, '
          'set_aside, archive)', not diff, diff)
    check('self.json identical apart from his clock (born, identity, setup unchanged)', self_wo_clock(APP) == self0)
    sentinel_ok('happy path', s0)
    boot1 = getj(port, '/api/boot')
    check('the new server answers: identity mismatch with the new sha (waiting for Accept), same house and key',
          isinstance(boot1, dict) and boot1['identity']['status'] == 'mismatch'
          and boot1['identity']['current']['sha256'] == man['identity']['sha256']
          and boot1['key'] == boot0['key'] and boot1['setupDone'] == boot0['setupDone'],
          (boot1 or {}).get('identity', {}).get('status'))
    st, body = get(port, '/js/config.js')
    check('/js/config.js is alive3-t1', st == 200 and b"'alive3-t1'" in body)
    rc, txt = run_upd(['--status'])
    check('--status: on alive3-t1, running, last update done',
          rc == 0 and 'He is on alive3-t1.' in txt and 'He is running.' in txt
          and 'Last update: 20261211-1, alive3-a to alive3-t1, done' in txt)
    rc, txt = run_upd([])
    check('run twice: "Already up to date (alive3-t1)."; nothing changed',
          rc == 0 and 'Already up to date (alive3-t1).' in txt and code_snapshot(APP) == c1)
    for path in ('/api/boot', '/api/people', '/api/self', '/api/settings', '/api/memory', '/'):
        get(port, path)        # some new-build activity on his data
    rc, txt = run_upd(['--rollback'])
    check('--rollback (by the backup\'s own update.sh): exit 0, he is on alive3-a again',
          rc == 0 and "Rolled back. He's on alive3-a again." in txt, rc)
    c2 = code_snapshot(APP)
    exp = dict(c0)
    exp['update.sh'] = c1['update.sh']          # the updater stays so he can be updated again
    wrong = sorted(p for p in set(exp) | set(c2) if exp.get(p) != c2.get(p))
    check('after --rollback the code is the 9 Dec code exactly (plus update.sh), modes included', not wrong, wrong)
    check('the folder the update added is gone', not os.path.exists(APP + '/js/updtest'))
    d2 = data_snapshot(APP)
    check('after --rollback his records are byte-identical to before the update', not records_same(d0, d2),
          records_same(d0, d2))
    check('self.json identical apart from his clock', self_wo_clock(APP) == self0)
    b = getj(port, '/api/boot')
    check('old-on-new (G3): LIVE\'s serve.py serves /api/boot on the data the new build ran on (identity ok)',
          isinstance(b, dict) and b['identity']['status'] == 'ok')
    check('old-on-new (G3): /api/self and /api/people load (the fake name is there)',
          isinstance(getj(port, '/api/self'), dict) and 'Sam Fakename' in json.dumps(getj(port, '/api/people')))
    rc, txt = run_upd(['--rollback'])
    check('--rollback again: "Nothing to roll back to." exit 2, nothing changed',
          rc == 2 and 'Nothing to roll back to.' in txt and code_snapshot(APP) == c2)
    sentinel_ok('rollback', s0)
    stop_server()
    vendor_untouched('happy path')
    for n in os.listdir(DL):
        rm_exact(os.path.join(DL, n))


def group_interrupt(Z):
    out('== interrupted mid-swap, then recovered and applied (him stopped, --no-start)')
    fresh_app()
    c0, d0, s0 = code_snapshot(APP), data_snapshot(APP), sha(SENT)
    sentinel_reset()
    env = base_env()
    env['TAYLOR_UPDATE_TEST_DIE_AFTER'] = '3'
    rc, txt = run_upd([Z['A'], '--no-start'], env=env, script=UPDATER)
    bk = sorted(n for n in os.listdir(UHOME) if n.startswith('backup-'))
    st = json.load(open(os.path.join(UHOME, bk[0], 'state.json'))) if bk else {}
    c1 = code_snapshot(APP)
    changed = sorted(p for p in set(c0) | set(c1) if c0.get(p) != c1.get(p))
    check('died after 3 files: state "applying", the tree is mixed', rc == 9 and st.get('state') == 'applying'
          and len(changed) == 3, (rc, st.get('state'), changed))
    rc, txt = run_upd([Z['A'], '--no-start'], script=UPDATER)
    check('the next run says it is putting the old version back, then applies: exit 0',
          rc == 0 and "The last update didn't finish. Putting the old version back." in txt
          and 'Put in 7 new file(s).' in txt, rc)     # update.sh stayed through the recovery: already in place
    man = json.loads(zipfile.ZipFile(Z['A']).read('taylor-update/UPDATE.json'))
    c2 = code_snapshot(APP)
    check('code is the new version', all(c2.get(p, (None,))[0] == e['sha256'] for p, e in man['files'].items())
          and 'tests/asr-test.html' not in c2)
    states = sorted(json.load(open(os.path.join(UHOME, n, 'state.json')))['state']
                    for n in os.listdir(UHOME) if n.startswith('backup-'))
    check('backups: the interrupted one rolled-back, the new one done', states == ['done', 'rolled-back'], states)
    check('his whole data folder byte-identical, run state included (he never ran)', data_snapshot(APP) == d0)
    sentinel_ok('interrupted', s0)


def group_failures(Z):
    out('== the new server fails to start; then an offline-check failure (him running)')
    fresh_app()
    port = free_port()
    boot0 = start_server(port)
    check('his old server is running', isinstance(boot0, dict))
    c0, d0, s0 = code_snapshot(APP), data_snapshot(APP), sha(SENT)
    sentinel_reset()
    self0 = self_wo_clock(APP)
    rc, txt = run_upd([Z['F']], script=UPDATER)
    check('serve.py that exits 1: automatic rollback, exit 1',
          rc == 1 and "Something went wrong: he didn't start. Putting the old version back." in txt
          and "Rolled back. He's on alive3-a again. His memories and settings were not touched." in txt, rc)
    c1 = code_snapshot(APP)
    exp = dict(c0)
    exp['update.sh'] = c1.get('update.sh')
    wrong = sorted(p for p in set(exp) | set(c1) if exp.get(p) != c1.get(p))
    check('old code back exactly (update.sh kept)', not wrong and c1.get('update.sh'), wrong)
    check('records byte-identical; self.json apart from the clock',
          not records_same(d0, data_snapshot(APP)) and self_wo_clock(APP) == self0, records_same(d0, data_snapshot(APP)))
    b = getj(port, '/api/boot')
    check('he was restarted on the old code and answers (identity ok)', isinstance(b, dict)
          and b['identity']['status'] == 'ok')
    st, body = get(port, '/js/config.js')
    check('/js/config.js is alive3-a again', st == 200 and b"'alive3-a'" in body)
    rc, txt = run_upd([Z['J']])
    i_fail = txt.find('Something went wrong: a page file has a mistake')
    i_start = txt.find('Starting him...')
    check('js syntax error: rolled back before any start, exit 1',
          rc == 1 and i_fail >= 0 and (i_start == -1 or i_start > i_fail), (rc, i_fail, i_start))
    c2 = code_snapshot(APP)
    wrong = sorted(p for p in set(c1) | set(c2) if c1.get(p) != c2.get(p))
    check('old code back exactly', not wrong, wrong)
    check('records byte-identical; self.json apart from the clock',
          not records_same(d0, data_snapshot(APP)) and self_wo_clock(APP) == self0)
    b = getj(port, '/api/boot')
    check('he is running the old code again', isinstance(b, dict) and b['identity']['status'] == 'ok')
    states = sorted(json.load(open(os.path.join(UHOME, n, 'state.json')))['state']
                    for n in os.listdir(UHOME) if n.startswith('backup-'))
    check('both backups rolled-back', states == ['rolled-back', 'rolled-back'], states)
    rc, txt = run_upd(['--rollback'])
    check('--rollback with only rolled-back backups: "Nothing to roll back to."', rc == 2
          and 'Nothing to roll back to.' in txt)
    sentinel_ok('failures', s0)
    stop_server()
    vendor_untouched('failures')


def group_prune(Z):
    out('== backups: the newest 3 are kept (4 updates, each rolled back but the last)')
    fresh_app()
    d0, s0 = data_snapshot(APP), sha(SENT)
    sentinel_reset()
    names = []
    for i in range(4):
        rc, txt = run_upd([Z['A'], '--no-start'], script=UPDATER)
        names.append(sorted(n for n in os.listdir(UHOME) if n.startswith('backup-'))[-1])
        if i < 3:
            rc2, txt2 = run_upd(['--rollback'])
            stop_server()
            time.sleep(1.1)         # backup names carry the second
    left = sorted(n for n in os.listdir(UHOME) if n.startswith('backup-'))
    check('after 4 updates: 3 backups kept, the oldest removed', left == sorted(names[1:]), (left, names))
    check('records byte-identical after 4 updates and 3 rollbacks', not records_same(d0, data_snapshot(APP)))
    sentinel_ok('prune', s0)


def group_static():
    out('== static checks on update.sh')
    with open(UPDATER, encoding='utf-8') as f:
        s = f.read()
    head = s.split("<<'PYEOF'")[0]
    check('head is POSIX sh: no bash-isms ([[, function, source, $(( in the head)',
          not re.search(r'\[\[|\bfunction\b|\bsource\b|\$\(\(', head))
    r = subprocess.run(['dash', '-n', UPDATER], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    check('dash -n parses update.sh', r.returncode == 0, r.stdout)
    py = s.split("<<'PYEOF'\n", 1)[1].rsplit('PYEOF', 1)[0]
    check('the updater never calls unzip (Python zipfile only)', 'unzip' not in re.sub(r'#.*', '', py))
    check('/bin/sh here is dash', os.path.realpath('/bin/sh').endswith('dash'), os.path.realpath('/bin/sh'))


def main():
    groups = sys.argv[1:] or ['static', 'setup', 'build', 'refusals', 'happy', 'interrupt', 'failures', 'prune']
    t0 = time.time()
    try:
        if 'static' in groups:
            group_static()
        if 'setup' in groups:
            group_setup()
        Z = None
        if 'build' in groups:
            Z = build_releases()
            builder_refusals()
        if Z is None:
            Z = {k: os.path.join(ZIPS, 'taylor-update-%s.zip' % v) for k, v in
                 (('A', '20261211-1'), ('F', '20261211-2'), ('J', '20261211-3'), ('W', '20261211-4'),
                  ('S', '20261211-5'))}
        if 'refusals' in groups:
            group_refusals(Z, bad_zips(Z))
        if 'happy' in groups:
            group_happy(Z)
        if 'interrupt' in groups:
            group_interrupt(Z)
        if 'failures' in groups:
            group_failures(Z)
        if 'prune' in groups:
            group_prune(Z)
    finally:
        if sim_procs():
            stop_server()
        ll = live_list()
        bad = [p for p, s in ll.items() if not os.path.isfile(os.path.join(LIVE, p)) or sha(os.path.join(LIVE, p)) != s]
        check('LIVE matches LIVE_sha_before.txt (end)', not bad, bad[:5])
        no_key_names('end')
    n_ok = sum(r['ok'] for r in RESULTS)
    out('== %d/%d checks passed in %.0fs' % (n_ok, len(RESULTS), time.time() - t0))
    with open(os.path.join(UPD_DIR, 'tests', 'results.json'), 'w') as f:
        json.dump({'passed': n_ok, 'total': len(RESULTS), 'groups': groups, 'results': RESULTS,
                   'volatile_on_plain_start': sorted(VOLATILE)}, f, indent=1)
    with open(os.path.join(UPD_DIR, 'tests', 'results.log'), 'w') as f:
        f.write('\n'.join(LOG) + '\n')
    return 0 if n_ok == len(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
