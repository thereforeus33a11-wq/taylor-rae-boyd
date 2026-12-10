#!/bin/sh
# Taylor's updater (update format 1). It puts a new version of his app code in place and never touches his data.
#
#   sh ~/taylor-live/update.sh                 the newest taylor-update-*.zip in Download
#   sh ~/taylor-live/update.sh ZIP             that zip
#   sh ~/taylor-live/update.sh --rollback      back to the version before the last update
#   sh ~/taylor-live/update.sh --status        which version, the last update, the backups
#   sh ~/taylor-live/update.sh --check ZIP     only check a zip; changes nothing
#   sh ~/taylor-live/update.sh --no-start      update, but leave him stopped
#   sh ~/taylor-live/update.sh --force         replace files that were changed on this phone (they go in the backup)
#
# Exit: 0 done or already up to date; 1 failed and rolled back; 2 refused, nothing changed; 3 needs a manual step.
# The head is plain POSIX sh (dash on Termux); the work is done by the Python below, read from this heredoc, so it
# never reads the terminal. Python is already there: serve.py needs it.
PY=$(command -v python3 || command -v python) || { echo "Python is missing. Run: pkg install python"; exit 2; }
exec "$PY" -I - "$0" "$@" <<'PYEOF'
import fcntl, hashlib, json, os, re, shlex, shutil, signal, stat, subprocess, sys, time, zipfile
import urllib.error, urllib.request

FORMAT = 1
PREFIX = 'taylor-update/'
META = ('UPDATE.json', 'SHA256SUMS', 'TREE.sha256', 'update.sh')
MB = 1024 * 1024
MAX_TOTAL = 400 * MB            # all members, uncompressed
MAX_RATIO = 200                 # per member, for members over RATIO_MIN bytes
RATIO_MIN = 64 * 1024
MAX_META = 8 * MB
ZIP_NAME = re.compile(r'^taylor-update-(\d{8})-(\d{1,4})(?: ?\(\d{1,3}\))?\.zip$')
ID_RE = re.compile(r'^\d{8}-\d{1,4}$')
BUILD_RE = re.compile(r'^[A-Za-z0-9._-]{1,40}$')
HEX64 = re.compile(r'^[0-9a-f]{64}$')
BACKUP_RE = re.compile(r'^backup-\d{8}-\d{6}-[A-Za-z0-9._-]+-to-[A-Za-z0-9._-]+(-\d+)?$')
MODES = {'0644': 0o644, '0755': 0o755}
SERVE_BUILD = re.compile(r"^BUILD_ID = '([^'\n]*)'", re.M)
CONFIG_BUILD = re.compile(r"^export const BUILD_ID = '([^'\n]*)';", re.M)
DEFAULT_PORT = 8765
KEEP_BACKUPS = 3
UNFINISHED = ('applying', 'applied', 'rolling-back')
SETUP_STEPS = ('setup', 'boot')

ME = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ''
ARGS = sys.argv[2:]
HOMEDIR = os.path.expanduser('~')
LOGF = [None]
CFG = None


class Refuse(Exception):
    """Refused; nothing in his app was changed. Exit 2."""
    def __init__(self, why, todo=None, detail=None):
        Exception.__init__(self, why)
        self.why, self.todo, self.detail = why, todo, detail


class Fail(Exception):
    """Something failed after the swap began: the rollback runs."""


class RFail(Exception):
    """The rollback itself did not finish. Exit 3."""
    def __init__(self, msg, bdir):
        Exception.__init__(self, msg)
        self.bdir = bdir


class Done(Exception):
    def __init__(self, code):
        Exception.__init__(self, str(code))
        self.code = code


# --- small helpers -------------------------------------------------------------------------------------------------

def env(name, default=None):
    v = os.environ.get(name)
    return v if v not in (None, '') else default


def say(line=''):
    try:
        print(line, flush=True)
    except (OSError, ValueError):
        pass        # a closed terminal must not stop the update halfway


def log(*parts):
    path = LOGF[0]
    if not path:
        return
    try:
        if os.path.getsize(path) > MB:
            os.replace(path, path + '.1')
    except OSError:
        pass
    try:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(time.strftime('%Y-%m-%d %H:%M:%S ') + ' '.join(str(p) for p in parts) + '\n')
    except OSError:
        pass


def tilde(p):
    h = HOMEDIR.rstrip('/')
    if h and (p == h or p.startswith(h + '/')):
        return '~' + p[len(h):]
    return p


def fsync_dir(d):
    try:
        fd = os.open(d, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def never_his(path):
    """Defense in depth: the updater never opens anything in his data folder or a key file."""
    real = os.path.realpath(path)
    data = os.path.realpath(os.path.join(CFG.app, 'data'))
    if real == data or real.startswith(data + os.sep):
        raise RuntimeError('refusing to open a path in data/: ' + path)
    if 'venice_key' in os.path.basename(real).lower() or 'venice_key' in os.path.basename(path).lower():
        raise RuntimeError('refusing to open a key file')
    if CFG.test_key and (real == os.path.realpath(CFG.test_key) or os.path.abspath(path) == CFG.test_key):
        raise RuntimeError('refusing to open the key file')


def sha_file(p):
    never_his(p)
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def read_text(p, limit=16 * MB):
    never_his(p)
    with open(p, 'rb') as f:
        return f.read(limit).decode('utf-8', 'replace')


def write_json_atomic(path, obj):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    fsync_dir(os.path.dirname(path))


def read_json_file(path):
    try:
        with open(path, 'rb') as f:
            return json.loads(f.read(MAX_META).decode('utf-8'))
    except (OSError, ValueError):
        return None


def read_lines(path):
    try:
        with open(path, encoding='utf-8') as f:
            return [x.rstrip('\n') for x in f if x.strip()]
    except OSError:
        return []


def write_lines(path, lines):
    with open(path, 'w', encoding='utf-8') as f:
        for x in lines:
            f.write(x + '\n')
        f.flush()
        os.fsync(f.fileno())


def put_file(src, dest, mode):
    """dest.upd-tmp in the same folder, the mode set, fsync, then one rename: dest is whole at every moment."""
    never_his(src)
    never_his(dest)
    tmp = dest + '.upd-tmp'
    if os.path.lexists(tmp):
        os.unlink(tmp)          # our own leftover from an interrupted run
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'wb') as out, open(src, 'rb') as inp:
        shutil.copyfileobj(inp, out, 1 << 20)
        out.flush()
        os.fsync(out.fileno())
    os.chmod(tmp, mode)
    os.replace(tmp, dest)


# --- configuration -------------------------------------------------------------------------------------------------

class Cfg(object):
    pass


def make_cfg():
    c = Cfg()
    here = os.path.dirname(ME) if ME else ''
    a = env('TAYLOR_UPDATE_APP')
    if a:
        c.app = os.path.abspath(os.path.expanduser(a))
    elif here and os.path.isfile(os.path.join(here, 'serve.py')):
        c.app = here
    else:
        c.app = os.path.join(HOMEDIR, 'taylor-live')
    c.home = os.path.abspath(os.path.expanduser(env('TAYLOR_UPDATE_HOME', os.path.join(HOMEDIR, 'taylor-updates'))))
    dl = env('TAYLOR_UPDATE_DOWNLOADS')
    if dl:
        c.downloads = [os.path.expanduser(x) for x in dl.split(':') if x]
    else:
        c.downloads = [os.path.join(HOMEDIR, 'storage', 'downloads'), '/sdcard/Download', '/storage/emulated/0/Download']
    try:
        c.wait_s = max(5.0, float(env('TAYLOR_UPDATE_WAIT_S', '90')))
    except ValueError:
        c.wait_s = 90.0
    c.start_cmd = env('TAYLOR_UPDATE_START')
    c.port_env = env('TAYLOR_UPDATE_PORT')
    tk = env('TAYLOR_TEST_KEY_FILE')
    c.test_key = os.path.abspath(os.path.expanduser(tk)) if tk else None
    c.test_key_rel = None
    if c.test_key:
        rel = os.path.relpath(os.path.realpath(c.test_key), os.path.realpath(c.app)).replace(os.sep, '/')
        if not rel.startswith('..') and not os.path.isabs(rel):
            c.test_key_rel = rel
    try:
        c.die_after = int(env('TAYLOR_UPDATE_TEST_DIE_AFTER', '0'))
    except ValueError:
        c.die_after = 0
    return c


# --- paths: what an update may name, and what it may never touch --------------------------------------------------

def bad_path(p):
    if not isinstance(p, str) or not p:
        return 'an empty path'
    if len(p) > 400:
        return 'a path that is too long'
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in p):
        return 'a control character or NUL in a path'
    if '\\' in p:
        return 'a backslash in a path'
    if p.startswith('/'):
        return 'an absolute path'
    if re.match(r'^[A-Za-z]:', p):
        return 'a drive letter'
    for part in p.split('/'):
        if part == '':
            return 'an empty path part'
        if part in ('.', '..'):
            return 'a "." or ".." path part'
        if part.startswith('.'):
            return 'a path part that starts with a dot'
    return None


def protected_why(p):
    low = p.lower()
    parts = low.split('/')
    if parts[0] == 'data':
        return 'his data folder'
    if any('venice_key' in x for x in parts):
        return 'the key file'
    if CFG.test_key_rel and low == CFG.test_key_rel.lower():
        return 'the key file'
    if low == 'persona/archive' or low.startswith('persona/archive/'):
        return 'persona/archive'
    if low == 'tests/clips' or low.startswith('tests/clips/'):
        return 'tests/clips'
    if '.git' in parts or '__pycache__' in parts:
        return 'a .git or __pycache__ folder'
    base = parts[-1]
    if base.endswith('.token') or base.endswith('.pyc') or base == 'serve.lock' or base.endswith('.upd-tmp'):
        return 'a run-state file'
    return None


def app_path(p):
    """APP/p, refusing a linked or odd parent folder (never write through a link)."""
    cur = CFG.app
    parts = p.split('/')
    for part in parts[:-1]:
        cur = os.path.join(cur, part)
        if os.path.islink(cur):
            raise Refuse('On this phone %s is a linked folder, so it was not changed.' % os.path.relpath(cur, CFG.app),
                         'Ask for help before updating.', 'linked parent ' + cur)
        if os.path.lexists(cur) and not os.path.isdir(cur):
            raise Refuse('On this phone %s is not a folder.' % os.path.relpath(cur, CFG.app),
                         'Ask for help before updating.', 'not a dir ' + cur)
    return os.path.join(CFG.app, *parts)


# --- the zip -------------------------------------------------------------------------------------------------------

def not_right(detail):
    return Refuse('This update zip is not right, so nothing was changed.', 'Ask for a new update zip.', detail)


def damaged(detail):
    return Refuse('That zip is damaged.', 'Copy it again.', detail)


class Pack(object):
    pass


def read_member(zf, zi, limit):
    if zi.file_size > limit:
        raise not_right('%s is too big' % zi.filename)
    try:
        with zf.open(zi) as f:
            return f.read(limit + 1)
    except (zipfile.BadZipFile, OSError, EOFError, ValueError, RuntimeError) as e:
        raise damaged('%s: %s' % (zi.filename, e))


def parse_sums(raw, what):
    out = {}
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        raise not_right(what + ' is not text')
    for line in text.splitlines():
        if not line.strip():
            continue
        m = re.match(r'^([0-9a-f]{64})  (.+)$', line)
        if not m:
            raise not_right('%s: a malformed line' % what)
        p = m.group(2)
        why = bad_path(p)
        if why or p in out:
            raise not_right('%s: %s (%s)' % (what, why or 'a path listed twice', p))
        out[p] = m.group(1)
    return out


def validate_manifest(m):
    def bad(x):
        raise not_right('UPDATE.json: ' + x)
    if not isinstance(m, dict):
        bad('not an object')
    f = m.get('format')
    if not isinstance(f, int) or isinstance(f, bool):
        bad('no format')
    if f != FORMAT:
        raise Refuse('This update needs a newer updater (format %s).' % f, 'Ask for an update made for this phone.',
                     'format ' + str(f))
    if not isinstance(m.get('id'), str) or not ID_RE.match(m['id']):
        bad('id')
    if not isinstance(m.get('title'), str) or len(m['title']) > 200:
        bad('title')
    fb = m.get('from_builds')
    if not isinstance(fb, list) or not fb or not all(isinstance(x, str) and BUILD_RE.match(x) for x in fb):
        bad('from_builds')
    if not isinstance(m.get('to_build'), str) or not BUILD_RE.match(m['to_build']) or m['to_build'] in fb:
        bad('to_build')
    files = m.get('files')
    if not isinstance(files, dict) or not files:
        bad('files')
    for p, v in files.items():
        why = bad_path(p) or protected_why(p)
        if why:
            raise Refuse('This update would touch %s, so it was not used.' % why, 'Ask for a new update zip.',
                         'files: ' + repr(p))
        if not isinstance(v, dict) or not isinstance(v.get('sha256'), str) or not HEX64.match(v['sha256']) \
                or not isinstance(v.get('bytes'), int) or isinstance(v.get('bytes'), bool) or v['bytes'] < 0 \
                or v.get('mode') not in MODES:
            bad('files entry for ' + p)
    if 'update.sh' not in files or files['update.sh']['mode'] != '0755':
        bad('update.sh is missing from files or is not 0755')
    base = m.get('base')
    if not isinstance(base, dict) or not all(isinstance(v, str) and HEX64.match(v) for v in base.values()):
        bad('base')
    dele = m.get('delete')
    if not isinstance(dele, list) or not all(isinstance(x, str) for x in dele) or len(set(dele)) != len(dele):
        bad('delete')
    engine = m.get('engine')
    if not isinstance(engine, list) or not all(isinstance(x, str) for x in engine):
        bad('engine')
    for p in engine:
        why = bad_path(p) or protected_why(p)
        if why or not p.startswith('vendor/'):
            bad('engine path ' + repr(p))
    for p in dele:
        why = bad_path(p) or protected_why(p)
        if why:
            raise Refuse('This update would remove %s, so it was not used.' % why, 'Ask for a new update zip.',
                         'delete: ' + repr(p))
        if p.startswith('vendor/') or p == 'vendor' or p == 'update.sh' or p in files or p not in base:
            bad('delete path ' + repr(p))
    for p in base:
        if bad_path(p) or protected_why(p) or (p not in files and p not in dele):
            bad('base path ' + repr(p))
    for p in files:
        if (p.startswith('vendor/') or p == 'vendor') and p not in engine:
            raise Refuse('This update would change his engine files without saying so, so it was not used.',
                         'Ask for a new update zip.', 'vendor path not in engine: ' + p)
    setup = m.get('setup')
    if not isinstance(setup, list) or not all(x in SETUP_STEPS for x in setup) or len(set(setup)) != len(setup):
        bad('setup')
    ident = m.get('identity')
    if not isinstance(ident, dict) or not isinstance(ident.get('changes'), bool):
        bad('identity')
    if ident['changes']:
        e = files.get('persona/Taylor_ID.txt')
        if not e or ident.get('sha256') != e['sha256'] or ident.get('bytes') != e['bytes']:
            bad('identity does not match persona/Taylor_ID.txt')
    elif 'persona/Taylor_ID.txt' in files:
        bad('persona/Taylor_ID.txt changes but identity.changes is false')
    if not isinstance(m.get('data_migrates'), bool):
        bad('data_migrates')
    mf = m.get('min_free_mb')
    if not isinstance(mf, int) or isinstance(mf, bool) or mf < 0 or mf > 100000:
        bad('min_free_mb')
    notes = m.get('notes')
    if not isinstance(notes, list) or len(notes) > 12 or not all(isinstance(x, str) and len(x) <= 300 for x in notes):
        bad('notes')


def open_pack(path):
    if not os.path.isfile(path):
        raise Refuse("Can't find that zip.", 'Check the name: ' + tilde(path))
    try:
        zf = zipfile.ZipFile(path)
        infos = zf.infolist()
    except (zipfile.BadZipFile, zipfile.LargeZipFile, OSError, EOFError, ValueError, NotImplementedError) as e:
        raise damaged('%s: %s' % (path, e))
    names = [zi.filename for zi in infos]
    if len(set(names)) != len(names):
        raise not_right('the same entry twice')
    members, total = {}, 0
    for zi in infos:
        n = zi.filename
        if not n.startswith(PREFIX):
            raise not_right('an entry outside taylor-update/: ' + repr(n))
        rel = n[len(PREFIX):]
        ftype = stat.S_IFMT((zi.external_attr >> 16) & 0xFFFF)
        if n.endswith('/'):
            if (rel and bad_path(rel[:-1])) or ftype not in (0, stat.S_IFDIR):
                raise not_right('a bad folder entry: ' + repr(n))
            continue
        why = bad_path(rel)
        if why:
            raise not_right('%s: %s' % (why, repr(n)))
        if ftype not in (0, stat.S_IFREG) or (zi.external_attr & 0x10):
            raise not_right('not a plain file (a link or other special entry): ' + repr(n))
        if zi.flag_bits & 0x1:
            raise not_right('an encrypted entry: ' + n)
        if rel.startswith('files/'):
            tgt = rel[len('files/'):]
            w = protected_why(tgt)
            if w:
                raise Refuse('This update would touch %s, so it was not used.' % w, 'Ask for a new update zip.',
                             'entry ' + repr(n))
        elif rel not in META:
            raise not_right('an unknown entry: ' + repr(n))
        total += zi.file_size
        if zi.file_size > RATIO_MIN and zi.file_size > MAX_RATIO * max(zi.compress_size, 1):
            raise not_right('an entry packed more than 200:1: ' + n)
        members[rel] = zi
    if total > MAX_TOTAL:
        raise not_right('more than 400 MB inside')
    for need in META:
        if need not in members:
            raise not_right('no ' + need)
    try:
        badm = zf.testzip()
    except Exception as e:      # zlib errors, truncation, CRC
        raise damaged('testzip: %s' % e)
    if badm:
        raise damaged('testzip: ' + badm)
    try:
        man = json.loads(read_member(zf, members['UPDATE.json'], MAX_META).decode('utf-8'))
    except ValueError as e:
        raise not_right('UPDATE.json: %s' % e)
    validate_manifest(man)
    sums = parse_sums(read_member(zf, members['SHA256SUMS'], MAX_META), 'SHA256SUMS')
    tree = parse_sums(read_member(zf, members['TREE.sha256'], MAX_META), 'TREE.sha256')
    for p in tree:
        if protected_why(p) in ('his data folder', 'the key file'):
            raise not_right('TREE.sha256 lists ' + p)
    want = set(['update.sh'] + ['files/' + p for p in man['files']])
    if set(sums) != want:
        raise not_right('SHA256SUMS and UPDATE.json name different files')
    if set(r for r in members if r.startswith('files/')) != set('files/' + p for p in man['files']):
        raise not_right('the zip and UPDATE.json name different files')
    for p, e in man['files'].items():
        if sums['files/' + p] != e['sha256'] or members['files/' + p].file_size != e['bytes']:
            raise not_right('SHA256SUMS or the size differs for ' + p)
    if sums['update.sh'] != man['files']['update.sh']['sha256'] \
            or members['update.sh'].file_size != man['files']['update.sh']['bytes']:
        raise not_right('the two update.sh copies differ')
    pk = Pack()
    pk.path, pk.zf, pk.man, pk.sums, pk.tree, pk.members, pk.total = path, zf, man, sums, tree, members, total
    pk.raw_manifest = read_member(zf, members['UPDATE.json'], MAX_META)
    return pk


def hash_member(pk, rel, out_path=None):
    zi = pk.members[rel]
    h, n = hashlib.sha256(), 0
    out = open(out_path, 'xb') if out_path else None
    try:
        with pk.zf.open(zi) as src:
            for chunk in iter(lambda: src.read(1 << 20), b''):
                n += len(chunk)
                if n > zi.file_size:
                    raise not_right('an entry is bigger than it says: ' + rel)
                h.update(chunk)
                if out:
                    out.write(chunk)
        if out:
            out.flush()
            os.fsync(out.fileno())
    except (zipfile.BadZipFile, EOFError, ValueError, RuntimeError) as e:
        raise damaged('%s: %s' % (rel, e))
    finally:
        if out:
            out.close()
    return h.hexdigest(), n


def check_bytes(pk):
    """--check: every entry's bytes against SHA256SUMS, in memory."""
    for rel, sha in pk.sums.items():
        h, n = hash_member(pk, rel)
        if h != sha:
            raise not_right('SHA256SUMS differs from the bytes of ' + rel)


def stage_pack(pk):
    man = pk.man
    sdir = os.path.join(CFG.home, 'stage-' + man['id'])
    remove_ours(sdir)
    os.makedirs(os.path.join(sdir, 'files'))
    root = os.path.realpath(sdir)
    try:
        for p in sorted(man['files']):
            dest = os.path.join(sdir, 'files', *p.split('/'))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if not os.path.realpath(os.path.dirname(dest)).startswith(root + os.sep):
                raise not_right('a path that leaves the stage folder: ' + p)
            h, n = hash_member(pk, 'files/' + p, dest)
            if h != man['files'][p]['sha256'] or n != man['files'][p]['bytes']:
                raise not_right('SHA256SUMS differs from the bytes of ' + p)
        h, n = hash_member(pk, 'update.sh')
        if h != man['files']['update.sh']['sha256']:
            raise not_right('SHA256SUMS differs from the bytes of update.sh')
        for p in man['files']:      # re-hash what landed on disk
            if sha_file(os.path.join(sdir, 'files', *p.split('/'))) != man['files'][p]['sha256']:
                raise damaged('the staged copy of %s differs' % p)
    except BaseException:
        remove_ours(sdir)
        raise
    return sdir


def remove_ours(path):
    """Remove a stage or backup folder of ours: only a direct child of the updater's home, by its exact path."""
    if not os.path.lexists(path):
        return
    parent = os.path.realpath(os.path.dirname(path))
    name = os.path.basename(path)
    if parent != os.path.realpath(CFG.home) or not (name.startswith('stage-') or BACKUP_RE.match(name)) \
            or os.path.islink(path):
        raise RuntimeError('not removing ' + path)
    shutil.rmtree(path)


def newest_zip():
    found = []
    for d in CFG.downloads:
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            m = ZIP_NAME.match(n)
            p = os.path.join(d, n)
            if m and os.path.isfile(p):
                try:
                    mt = os.path.getmtime(p)
                except OSError:
                    continue
                found.append(((m.group(1), int(m.group(2)), mt), p))
    if not found:
        return None
    found.sort()
    return found[-1][1]


# --- his app, his processes, his data (listed, never opened) -------------------------------------------------------

def check_app():
    app = CFG.app
    for need, isdir in (('serve.py', False), ('js/config.js', False), ('persona', True), ('data', True)):
        p = os.path.join(app, need)
        if not (os.path.isdir(p) if isdir else os.path.isfile(p)):
            raise Refuse("This doesn't look like his app folder: " + tilde(app),
                         'His folder should be ~/taylor-live. Run: sh ~/taylor-live/update.sh',
                         'missing ' + need)


def phone_build():
    try:
        s = read_text(os.path.join(CFG.app, 'serve.py'))
        c = read_text(os.path.join(CFG.app, 'js', 'config.js'))
    except OSError as e:
        raise Refuse("Can't read his app files.", 'Ask for help.', str(e))
    a, b = SERVE_BUILD.search(s), CONFIG_BUILD.search(c)
    return (a.group(1) if a else None, b.group(1) if b else None)


def his_port():
    if CFG.port_env:
        try:
            return int(CFG.port_env)
        except ValueError:
            pass
    try:
        with open(os.path.join(CFG.app, 'data', 'port'), 'rb') as f:      # the one data file it reads (plan 4.4)
            v = int(f.read(16).decode('ascii', 'replace').strip())
        if 0 < v < 65536:
            return v
    except (OSError, ValueError):
        pass
    return DEFAULT_PORT


def find_procs(kind):
    """serve.py (or the runner) of THIS app folder: /proc/<pid>/cmdline names it, resolved against /proc/<pid>/cwd."""
    app = os.path.realpath(CFG.app)
    target = os.path.join(app, 'serve.py') if kind == 'serve' else os.path.join(app, 'runner', 'runner.mjs')
    want = os.path.basename(target)
    exe = 'python' if kind == 'serve' else 'node'
    out = []
    try:
        pids = [x for x in os.listdir('/proc') if x.isdigit()]
    except OSError:
        return out
    for pid in pids:
        if int(pid) == os.getpid():
            continue
        try:
            with open('/proc/%s/cmdline' % pid, 'rb') as f:
                args = [a.decode('utf-8', 'replace') for a in f.read().split(b'\0') if a]
            cwd = os.readlink('/proc/%s/cwd' % pid)
        except OSError:
            continue
        if len(args) < 2 or not os.path.basename(args[0]).startswith(exe):
            continue
        for a in args[1:]:
            if os.path.basename(a) != want:
                continue
            full = a if os.path.isabs(a) else os.path.join(cwd, a)
            if os.path.realpath(full) == target:
                out.append(int(pid))
                break
    return out


def lock_held():
    """data/serve.lock opened read-only for a non-blocking lock test, then closed (never created, never written)."""
    p = os.path.join(CFG.app, 'data', 'serve.lock')
    try:
        fd = os.open(p, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    except OSError:
        return False
    try:
        fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        fcntl.flock(fd, fcntl.LOCK_UN)
        return False
    except OSError:
        return True
    finally:
        os.close(fd)


def alive_pid(pid):
    try:
        with open('/proc/%d/cmdline' % pid, 'rb') as f:
            return bool(f.read(1))      # a zombie has an empty cmdline
    except OSError:
        return False


def kill_wait(pids, wait_s):
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    end = time.time() + wait_s
    while time.time() < end and any(alive_pid(p) for p in pids):
        time.sleep(0.2)
    left = [p for p in pids if alive_pid(p)]
    for pid in left:
        log('SIGKILL', pid)
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
    end = time.time() + 5
    while time.time() < end and any(alive_pid(p) for p in left):
        time.sleep(0.2)
    return [p for p in pids if alive_pid(p)]


def stop_him():
    """SIGTERM, like Ctrl+C: serve.py writes its own data/stopped (the watchdog leaves him off) and stops the runner.
    Returns True when something was running."""
    procs = find_procs('serve')
    held = lock_held()
    if not procs and not held and not find_procs('runner'):
        return False
    log('stopping serve.py', procs, 'lock held' if held else '')
    left = kill_wait(procs, 15)
    runners = find_procs('runner')
    if runners:
        log('stopping runner', runners)
        left += kill_wait(runners, 5)
    end = time.time() + 10
    while time.time() < end and lock_held():
        time.sleep(0.25)
    if left or lock_held() or find_procs('serve'):
        raise Refuse("He's still running and I couldn't stop him.",
                     'Stop him with Ctrl+C in his Termux tab, then run this again.', 'left %s' % left)
    return True


def data_listing():
    """Every path under data/ with its type, size and mtime: stat only, never the contents."""
    d = os.path.join(CFG.app, 'data')
    out = {}
    try:
        st = os.lstat(d)
        out['.'] = (stat.S_IFMT(st.st_mode), 0, st.st_mtime_ns)
    except OSError:
        return out
    for root, dirs, files in os.walk(d, followlinks=False):
        for n in dirs + files:
            p = os.path.join(root, n)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            isdir = stat.S_ISDIR(st.st_mode)
            out[os.path.relpath(p, d)] = (stat.S_IFMT(st.st_mode), 0 if isdir else st.st_size, st.st_mtime_ns)
    return out


def key_stats():
    """The key file's lstat (and the test key's): never opened, copied, moved or deleted."""
    out = {}
    paths = [os.path.join(CFG.app, 'venice_key.txt')]
    if CFG.test_key:
        paths.append(CFG.test_key)
    for p in paths:
        try:
            st = os.lstat(p)
            out[p] = (True, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ino)
        except OSError:
            out[p] = (False,)
    return out


def listing_diff(a, b):
    keys = sorted(set(a) | set(b))
    return [k for k in keys if a.get(k) != b.get(k)]


# --- talking to him ------------------------------------------------------------------------------------------------

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def http_get(port, path, timeout=5.0):
    try:
        r = OPENER.open('http://127.0.0.1:%d%s' % (port, path), timeout=timeout)
        try:
            return r.status, r.read(16 * MB)
        finally:
            r.close()
    except urllib.error.HTTPError as e:
        return e.code, b''
    except Exception:
        return None, None


def get_json(port, path):
    st, b = http_get(port, path)
    if st != 200:
        return None
    try:
        return json.loads(b.decode('utf-8'))
    except ValueError:
        return None


def note_him(port):
    """What his /api/boot says, kept in memory only (never written to disk)."""
    b = get_json(port, '/api/boot')
    if not isinstance(b, dict):
        return None
    ident = b.get('identity') if isinstance(b.get('identity'), dict) else {}
    cur = ident.get('current') if isinstance(ident.get('current'), dict) else {}
    return {'status': ident.get('status'), 'sha': cur.get('sha256'), 'key': b.get('key'),
            'setupDone': b.get('setupDone'), 'house': b.get('house')}


class NoInterrupt(object):
    """Ctrl+C waits while files are being swapped or put back, so the tree is never left half done by a keypress."""
    def __enter__(self):
        try:
            self.old = signal.signal(signal.SIGINT, signal.SIG_IGN)
        except (OSError, ValueError):
            self.old = None
        return self

    def __exit__(self, *a):
        if self.old is not None:
            signal.signal(signal.SIGINT, self.old)
        return False


def child_defaults():
    """In a child: Ctrl+C back to normal (it may be ignored here while files are swapped)."""
    signal.signal(signal.SIGINT, signal.SIG_DFL)


def child_env():
    e = dict(os.environ)
    e.pop('TAYLOR_UPDATE_TEST_DIE_AFTER', None)
    return e


def start_him(port):
    """The watchdog's own start line; serve.py clears data/stopped itself."""
    if shutil.which('termux-wake-lock'):
        try:
            subprocess.run(['termux-wake-lock'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=10)
        except (OSError, subprocess.SubprocessError):
            pass
    if CFG.start_cmd:
        cmd = CFG.start_cmd
    else:
        py = sys.executable or 'python'
        cmd = 'nohup %s serve.py%s >> data/boot.log 2>&1 &' % (
            shlex.quote(py), (' --port %d' % port) if port != DEFAULT_PORT else '')
    log('start:', cmd)
    subprocess.run(['sh', '-c', cmd], cwd=CFG.app, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, env=child_env(), timeout=30, start_new_session=True,
                   preexec_fn=child_defaults)


def wait_up(port):
    """/api/boot answering 200 with JSON, up to WAIT_S; gives up early when no serve.py of his is left."""
    end = time.time() + CFG.wait_s
    gone_since = None
    time.sleep(0.5)
    while time.time() < end:
        b = get_json(port, '/api/boot')
        if isinstance(b, dict):
            return b
        if find_procs('serve'):
            gone_since = None
        elif gone_since is None:
            gone_since = time.time()
        elif time.time() - gone_since >= 10:
            return None
        time.sleep(0.5)
    return None


def kept(before, after, top=False):
    """Everything the owner had is still there with the same value; a new version may add keys. (A house.json with
    no updatedAt reads as 'now' on every start, so that one key is left out.)"""
    if isinstance(before, dict):
        if not isinstance(after, dict):
            return False
        return all(k in after and kept(v, after[k]) for k, v in before.items() if not (top and k == 'updatedAt'))
    return before == after


def live_check(port, note, man):
    boot = wait_up(port)
    if boot is None:
        raise Fail("he didn't start")
    ident = boot.get('identity') if isinstance(boot.get('identity'), dict) else {}
    cur = ident.get('current') if isinstance(ident.get('current'), dict) else {}
    if note:
        if boot.get('key') != note['key']:
            raise Fail('his key reads differently after the update')
        if boot.get('setupDone') != note['setupDone']:
            raise Fail('his setup reads differently after the update')
        if not kept(note['house'], boot.get('house'), top=True):
            raise Fail('his switches and house rules read differently after the update')
    if man['identity']['changes']:
        if ident.get('status') not in ('mismatch', 'ok') or cur.get('sha256') != man['identity']['sha256']:
            raise Fail('his identity file is not the new one')
    elif note and (ident.get('status') != note['status'] or cur.get('sha256') != note['sha']):
        raise Fail('his identity reads differently after the update')
    st, body = http_get(port, '/js/config.js')
    if st != 200 or ("'%s'" % man['to_build']).encode() not in (body or b''):
        raise Fail('the page code is not the new version')
    st, _ = http_get(port, '/')
    if st != 200:
        raise Fail("his page doesn't load")
    for path in ('/api/people', '/api/self'):
        if get_json(port, path) is None:
            raise Fail("his records don't load (%s)" % path)


# --- checks on the new code before he starts -----------------------------------------------------------------------

def offline_check(man, applied, sdir):
    app = CFG.app
    for root, dirs, files in os.walk(app):
        rel = os.path.relpath(root, app)
        if rel == '.':
            dirs[:] = [d for d in dirs if d not in ('data', 'vendor', 'tests')]
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('__pycache__', 'node_modules')]
        for n in files:
            if not n.endswith('.py'):
                continue
            p = os.path.join(root, n)
            try:
                compile(read_text(p), p, 'exec', dont_inherit=True)
            except (SyntaxError, ValueError):
                raise Fail('a code file has a mistake (%s)' % os.path.relpath(p, app))
    node = shutil.which('node')
    if node:
        checks = []         # (file to check, the app path it stands for)
        rdir = os.path.join(app, 'runner')
        if os.path.isdir(rdir):
            checks += [(os.path.join(rdir, n), 'runner/' + n) for n in sorted(os.listdir(rdir)) if n.endswith('.mjs')]
        cdir = os.path.join(sdir, 'check')
        for i, p in enumerate(sorted(applied)):
            if p.startswith(('tests/', 'vendor/', 'runner/')) or not p.endswith(('.js', '.mjs')):
                continue
            os.makedirs(cdir, exist_ok=True)
            copy = os.path.join(cdir, '%03d_%s.mjs' % (i, os.path.basename(p).rsplit('.', 1)[0]))
            shutil.copyfile(os.path.join(app, *p.split('/')), copy)
            checks.append((copy, p))
        for c, shown in checks:
            try:
                r = subprocess.run([node, '--check', c], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.PIPE, timeout=120)
            except subprocess.TimeoutExpired:
                log('node --check timed out (not counted):', c)
                continue
            except OSError as e:
                log('node did not run:', e)
                break
            if r.returncode != 0:
                log('node --check failed:', c, r.stderr[-400:].decode('utf-8', 'replace').replace('\n', ' | '))
                raise Fail('a page file has a mistake (%s)' % shown)
    pair = phone_build()
    if pair != (man['to_build'], man['to_build']):
        raise Fail('the new version is not %s (%s / %s)' % (man['to_build'], pair[0], pair[1]))
    ident = man['identity']
    if ident['changes']:
        if sha_file(os.path.join(app, 'persona', 'Taylor_ID.txt')) != ident['sha256']:
            raise Fail('his identity file is not the new one')
        if ident['sha256'] not in read_text(os.path.join(app, 'js', 'config.js')):
            raise Fail("the page doesn't know his new identity file")


def run_setup(steps):
    py = sys.executable or 'python'
    for step in steps:
        if step == 'setup':
            argv, line = [py, 'setup.py'], 'cd ~/taylor-live && python setup.py'
        else:
            if not os.path.exists(os.path.join(HOMEDIR, '.termux', 'boot', 'taylor')):
                continue
            argv, line = [py, 'setup.py', '--boot'], 'cd ~/taylor-live && python setup.py --boot'
        try:
            tty = open('/dev/tty', 'rb')
        except OSError:
            tty = None
        if tty is None:
            say('One more step to run by hand: ' + line)
            continue
        try:
            say('Running: ' + line)
            r = subprocess.run(argv, cwd=CFG.app, stdin=tty, env=child_env(), timeout=1800)
            if r.returncode != 0:
                say('That step did not finish. Run it again later: ' + line)
        except (OSError, subprocess.SubprocessError):
            say('That step did not finish. Run it again later: ' + line)
        finally:
            tty.close()


def tree_check(pk):
    diff = []
    for p, sha in sorted(pk.tree.items()):
        if protected_why(p) or p.startswith('vendor/'):
            continue
        d = os.path.join(CFG.app, *p.split('/'))
        try:
            if os.path.islink(d) or not os.path.isfile(d):
                diff.append(p + ' (missing)')
            elif sha_file(d) != sha:
                diff.append(p)
        except OSError:
            diff.append(p + ' (unreadable)')
    if diff:
        say('Note: %d other file(s) differ from this release (listed in the log).' % len(diff))
        log('TREE differs:', ' '.join(diff))


# --- backups -------------------------------------------------------------------------------------------------------

def list_backups():
    out = []
    try:
        names = os.listdir(CFG.home)
    except OSError:
        return out
    for n in names:
        p = os.path.join(CFG.home, n)
        if BACKUP_RE.match(n) and os.path.isdir(p) and not os.path.islink(p):
            st = read_json_file(os.path.join(p, 'state.json'))
            st = st if isinstance(st, dict) else {'state': 'unknown'}
            out.append((st.get('at') if isinstance(st.get('at'), (int, float)) else 0, n, p, st))
    out.sort(reverse=True)
    return [(p, st) for _, _, p, st in out]


def set_state(bdir, state, **extra):
    p = os.path.join(bdir, 'state.json')
    st = read_json_file(p)
    st = st if isinstance(st, dict) else {}
    st.update(extra)
    st['state'] = state
    st['stateAt'] = time.strftime('%Y-%m-%d %H:%M:%S')
    write_json_atomic(p, st)
    log('state', os.path.basename(bdir), state)


def make_backup(pk, plan, was_running):
    man = pk.man
    stamp = time.strftime('%Y%m%d-%H%M%S')
    name = 'backup-%s-%s-to-%s' % (stamp, plan['from'], man['to_build'])
    bdir, i = os.path.join(CFG.home, name), 2
    while os.path.lexists(bdir):
        bdir, i = os.path.join(CFG.home, '%s-%d' % (name, i)), i + 1
    os.makedirs(os.path.join(bdir, 'files'))
    saved = []
    for p in plan['replace'] + plan['delete']:
        if protected_why(p):
            raise RuntimeError('protected path in backup list: ' + p)
        src = app_path(p)
        dst = os.path.join(bdir, 'files', *p.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        never_his(src)
        shutil.copy2(src, dst)
        with open(dst, 'rb+') as f:
            os.fsync(f.fileno())
        sha = sha_file(dst)
        if sha != plan['phone_sha'][p]:
            raise Refuse("Couldn't save a copy of the old version.", 'Ask for help.', 'backup sha differs for ' + p)
        saved.append('%s %04o %s' % (sha, stat.S_IMODE(os.lstat(src).st_mode), p))
    write_lines(os.path.join(bdir, 'saved.txt'), saved)
    write_lines(os.path.join(bdir, 'added.txt'), plan['add'])
    write_lines(os.path.join(bdir, 'added_dirs.txt'), plan['new_dirs'])
    with open(os.path.join(bdir, 'UPDATE.json'), 'wb') as f:
        f.write(pk.raw_manifest)
        f.flush()
        os.fsync(f.fileno())
    shutil.copyfile(ME, os.path.join(bdir, 'update.sh'))
    os.chmod(os.path.join(bdir, 'update.sh'), 0o755)
    for root, dirs, files in os.walk(bdir):
        fsync_dir(root)
    write_json_atomic(os.path.join(bdir, 'state.json'), {
        'state': 'backed-up', 'id': man['id'], 'title': man['title'], 'from': plan['from'], 'to': man['to_build'],
        'at': time.time(), 'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'was_running': bool(was_running),
        'forced': bool(plan['changed']), 'data_migrates': man['data_migrates'], 'started': False})
    fsync_dir(CFG.home)
    log('backup', bdir, 'saved', len(saved), 'added', len(plan['add']))
    return bdir


def prune_backups(keep_dir):
    bk = list_backups()
    for p, st in bk[KEEP_BACKUPS:]:
        if p != keep_dir and st.get('state') in ('done', 'rolled-back', 'abandoned'):
            try:
                remove_ours(p)
                log('removed old backup', p)
            except (OSError, RuntimeError) as e:
                log('could not remove', p, e)


# --- the rollback (R) ----------------------------------------------------------------------------------------------

def rollback_core(bdir, start_after):
    """Put the backed-up code back. Returns (started_ok, left, from_build). Raises RFail."""
    with NoInterrupt():
        return _rollback_core(bdir, start_after)


def _rollback_core(bdir, start_after):
    try:
        st = read_json_file(os.path.join(bdir, 'state.json')) or {}
        man = read_json_file(os.path.join(bdir, 'UPDATE.json'))
        if not isinstance(man, dict) or not isinstance(man.get('files'), dict):
            raise RFail('the backup has no UPDATE.json', bdir)
        set_state(bdir, 'rolling-back')
        try:
            stop_him()
        except Refuse as r:
            raise RFail(r.why, bdir)
        before = data_listing()
        saved = {}
        for line in read_lines(os.path.join(bdir, 'saved.txt')):
            sha, mode, p = line.split(' ', 2)
            saved[p] = (sha, int(mode, 8))
        added = read_lines(os.path.join(bdir, 'added.txt'))
        new_dirs = read_lines(os.path.join(bdir, 'added_dirs.txt'))
        for p in set(man['files']) | set(saved):
            if bad_path(p) or protected_why(p):
                raise RFail('the backup names a protected path: ' + repr(p), bdir)
            tmp = app_path(p) + '.upd-tmp'
            if os.path.lexists(tmp):
                os.unlink(tmp)
        for p, (sha, mode) in sorted(saved.items()):
            src = os.path.join(bdir, 'files', *p.split('/'))
            if sha_file(src) != sha:
                raise RFail('the saved copy of %s is damaged' % p, bdir)
            dest = app_path(p)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            put_file(src, dest, mode)
        left = []
        for p in added:
            if p == 'update.sh':
                continue            # the updater stays, so he can be updated again
            dest = app_path(p)
            if not os.path.lexists(dest):
                continue
            e = man['files'].get(p) or {}
            if os.path.isfile(dest) and not os.path.islink(dest) and sha_file(dest) == e.get('sha256'):
                os.unlink(dest)
            else:
                left.append(p)
        for d in sorted(new_dirs, key=len, reverse=True):
            if bad_path(d) or protected_why(d):
                continue
            try:
                os.rmdir(os.path.join(CFG.app, *d.split('/')))
            except OSError:
                pass
        for p, (sha, mode) in saved.items():
            if sha_file(app_path(p)) != sha:
                raise RFail('%s did not come back' % p, bdir)
        for root in set(os.path.dirname(app_path(p)) for p in saved):
            fsync_dir(root)
        after = data_listing()
        if after != before:
            log('rollback: the data listing changed while rolling back (report only):', listing_diff(before, after)[:50])
        if left:
            log('rollback: left in place (changed since the update):', left)
        ok = True
        if start_after:
            port = his_port()
            say('Starting him...')
            start_him(port)
            ok = wait_up(port) is not None
            say("He's up." if ok else "He didn't answer yet.")
        set_state(bdir, 'rolled-back', left=left)
        return ok, left, st.get('from') or '?'
    except RFail:
        raise
    except (OSError, RuntimeError, ValueError) as e:
        raise RFail('%s: %s' % (type(e).__name__, e), bdir)


def rollback_auto(bdir, reason, was_running):
    say('Something went wrong: %s. Putting the old version back.' % reason)
    log('failure:', reason)
    ok, left, frm = rollback_core(bdir, was_running)
    if left:
        say('Left %d file(s) that changed since the update (listed in the log).' % len(left))
    if not ok:
        say("Rolled back to %s, but he didn't answer. Start him with: cd ~/taylor-live && python serve.py" % frm)
        return 3
    say("Rolled back. He's on %s again. His memories and settings were not touched." % frm)
    return 1


def recover_if_needed():
    for bdir, st in list_backups():
        s = st.get('state')
        if s == 'needs-help':
            raise Refuse('The last update stopped halfway and needs a decision first.',
                         'Run: sh ~/taylor-live/update.sh --rollback --yes, or ask for help.')
        if s in UNFINISHED:
            if st.get('data_migrates') and st.get('started'):
                raise Refuse('The last update stopped halfway and needs a decision first.',
                             'Run: sh ~/taylor-live/update.sh --rollback --yes, or ask for help.')
            say("The last update didn't finish. Putting the old version back.")
            log('recovery from', bdir, 'state', s)
            ok, left, frm = rollback_core(bdir, bool(st.get('was_running')))
            say('Put back %s.' % frm)
            return
        if s == 'backed-up':
            set_state(bdir, 'abandoned')        # it stopped before the swap: nothing was changed
    return


# --- commands ------------------------------------------------------------------------------------------------------

def take_lock():
    os.makedirs(CFG.home, exist_ok=True)
    LOGF[0] = os.path.join(CFG.home, 'update.log')
    fd = os.open(os.path.join(CFG.home, '.lock'), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        raise Refuse('Another update is running.', 'Wait for it to finish, then run this again.')
    return fd


def check_build(man, pair):
    a, b = pair
    if a is None or b is None or a != b:
        raise Refuse('His app files are mixed (serve.py says %s, js/config.js says %s).' % (a, b),
                     'Run: sh ~/taylor-live/update.sh --rollback, or ask for help.')
    if a == man['to_build']:
        return 'already'
    if a not in man['from_builds']:
        raise Refuse('This update is for %s; you have %s.' % (' or '.join(man['from_builds']), a),
                     'Use the update made for %s, or ask for one.' % a)
    return 'go'


def plan_changes(pk, pair, force):
    man = pk.man
    plan = {'from': pair[0], 'add': [], 'replace': [], 'same': [], 'delete': [], 'changed': [], 'phone_sha': {},
            'new_dirs': []}
    for p in sorted(man['files']):
        dest = app_path(p)
        new = man['files'][p]['sha256']
        if os.path.lexists(dest):
            if os.path.islink(dest) or not os.path.isfile(dest):
                raise Refuse('On this phone %s is not a plain file.' % p, 'Ask for help before updating.')
            h = sha_file(dest)
            plan['phone_sha'][p] = h
            if h == new:
                plan['same'].append(p)
                continue
            if man['base'].get(p) != h:
                plan['changed'].append(p)
            plan['replace'].append(p)
        else:
            plan['add'].append(p)
            d = os.path.dirname(p)
            while d and not os.path.lexists(os.path.join(CFG.app, *d.split('/'))):
                if d not in plan['new_dirs']:
                    plan['new_dirs'].append(d)
                d = os.path.dirname(d)
    for p in man['delete']:
        dest = app_path(p)
        if os.path.lexists(dest):
            if os.path.islink(dest) or not os.path.isfile(dest):
                raise Refuse('On this phone %s is not a plain file.' % p, 'Ask for help before updating.')
            h = sha_file(dest)
            plan['phone_sha'][p] = h
            if man['base'].get(p) != h:
                plan['changed'].append(p)
            plan['delete'].append(p)
    if plan['changed']:
        log('changed on this phone:', ' '.join(plan['changed']))
        if not force:
            shown = ', '.join(plan['changed'][:5]) + (' and more' if len(plan['changed']) > 5 else '')
            raise Refuse('%d file(s) were changed on this phone: %s.' % (len(plan['changed']), shown),
                         'To replace them anyway (the old copies go in the backup): '
                         'sh ~/taylor-live/update.sh --force')
    return plan


def check_space(pk, plan):
    man = pk.man
    staged = sum(e['bytes'] for e in man['files'].values())
    backup = 0
    for p in plan['replace'] + plan['delete']:
        backup += os.lstat(app_path(p)).st_size
    need = man['min_free_mb'] * MB + staged + backup
    probe = CFG.home if os.path.isdir(CFG.home) else os.path.dirname(CFG.home)
    free = shutil.disk_usage(probe).free
    if os.stat(probe).st_dev != os.stat(CFG.app).st_dev:
        free = min(free, shutil.disk_usage(CFG.app).free + backup)
    if free < need:
        raise Refuse('Not enough free space: need %d MB.' % (-(-need // MB)),
                     'Free some space on the phone, then run this again.', 'free %d need %d' % (free, need))


def cmd_check(zpath):
    check_app()
    if not zpath:
        zpath = newest_zip()
        if not zpath:
            raise Refuse('No update zip found in Download.', 'Copy the taylor-update zip to Download first.')
    pk = open_pack(zpath)
    check_bytes(pk)
    man = pk.man
    pair = phone_build()
    if check_build(man, pair) == 'already':
        say('Already up to date (%s).' % man['to_build'])
        return 0
    plan = plan_changes(pk, pair, '--force' in ARGS)
    check_space(pk, plan)
    say('This update looks good: %s (%s to %s), %d new file(s).' % (
        man['title'], pair[0], man['to_build'], len(plan['add']) + len(plan['replace'])))
    return 0


def cmd_status():
    pair = (None, None)
    try:
        pair = phone_build()
    except Refuse:
        pass
    if pair[0] and pair[0] == pair[1]:
        say('He is on %s.' % pair[0])
    else:
        say('His app files: serve.py says %s, js/config.js says %s.' % pair)
    say('He is running.' if (find_procs('serve') or lock_held()) else 'He is not running.')
    bk = list_backups()
    if bk:
        p, st = bk[0]
        say('Last update: %s, %s to %s, %s (%s).' % (st.get('id'), st.get('from'), st.get('to'), st.get('state'),
                                                     st.get('when')))
        say('Backups, newest first:')
        for p, st in bk:
            say('  %s  %s' % (tilde(p), st.get('state')))
    else:
        say('No updates yet.')
    z = newest_zip()
    if z:
        say('Newest update zip in Download: %s' % os.path.basename(z))
    return 0


def pick_rollback():
    pair = phone_build()
    for bdir, st in list_backups():
        s = st.get('state')
        if s in UNFINISHED or s == 'needs-help':
            return bdir, st
        if s == 'done':
            if st.get('to') == pair[0] == pair[1]:
                return bdir, st
            log('skipping backup', bdir, 'for', st.get('to'), 'phone is', pair)
    return None, None


def cmd_rollback(lock_fd):
    check_app()
    bdir, st = pick_rollback()
    if not bdir:
        raise Refuse('Nothing to roll back to.')
    man = read_json_file(os.path.join(bdir, 'UPDATE.json')) or {}
    if man.get('data_migrates') and '--yes' not in ARGS:
        raise Refuse('This update changed how his records are kept, so rolling it back needs a yes.',
                     'Run: sh ~/taylor-live/update.sh --rollback --yes')
    copy = os.path.join(bdir, 'update.sh')
    if os.path.isfile(copy) and os.path.realpath(copy) != os.path.realpath(ME):
        # the updater version that wrote the backup does the restore, never the code being backed out
        log('rollback: handing over to', copy)
        os.close(lock_fd)
        e = dict(os.environ)
        e['TAYLOR_UPDATE_APP'], e['TAYLOR_UPDATE_HOME'] = CFG.app, CFG.home
        sh = shutil.which('sh') or '/bin/sh'
        sys.stdout.flush()
        os.execve(sh, [sh, copy, '--rollback-from', bdir] + (['--yes'] if '--yes' in ARGS else []), e)
    return rollback_requested(bdir)


def rollback_requested(bdir):
    say('Putting the version before the last update back.')
    ok, left, frm = rollback_core(bdir, True)
    if left:
        say('Left %d file(s) that changed since the update (listed in the log).' % len(left))
    if not ok:
        say("Rolled back to %s, but he didn't answer. Start him with: cd ~/taylor-live && python serve.py" % frm)
        return 3
    say("Rolled back. He's on %s again. His memories and settings were not touched." % frm)
    return 0


def cmd_rollback_from(bdir):
    check_app()
    bdir = os.path.abspath(bdir)
    if os.path.realpath(os.path.dirname(bdir)) != os.path.realpath(CFG.home) \
            or not BACKUP_RE.match(os.path.basename(bdir)) or not os.path.isdir(bdir):
        raise Refuse('That is not one of his backups.', 'Run: sh ~/taylor-live/update.sh --rollback')
    return rollback_requested(bdir)


def cmd_update(zpath, force, no_start):
    check_app()
    recover_if_needed()
    if not zpath:
        zpath = newest_zip()
        if not zpath:
            raise Refuse('No update zip found in Download.',
                         'Copy the taylor-update zip to Download, then run this again.')
    pk = open_pack(zpath)
    man = pk.man
    say('Taylor update %s: %s' % (man['id'], man['title']))
    log('update', man['id'], 'zip', zpath, 'sha256', sha_file(zpath))
    pair = phone_build()
    if check_build(man, pair) == 'already':
        say('Already up to date (%s).' % man['to_build'])
        return 0
    plan = plan_changes(pk, pair, force)
    check_space(pk, plan)
    sdir = stage_pack(pk)
    say('Checked the update.')
    port = his_port()
    note = note_him(port)
    was_running = bool(note) or bool(find_procs('serve')) or lock_held()
    try:
        stop_him()
    except BaseException:
        remove_ours(sdir)
        raise
    say('Stopped him.' if was_running else "He wasn't running.")
    try:
        listing, keys = data_listing(), key_stats()
        bdir = make_backup(pk, plan, was_running)
    except BaseException as e:
        log('before the swap:', type(e).__name__, e)
        remove_ours(sdir)
        if was_running:
            start_him(port)
        if isinstance(e, (Refuse, KeyboardInterrupt)):
            raise
        raise Refuse("Couldn't save a copy of the old version, so nothing was changed.", 'Ask for help.', str(e))
    say('Saved the old version in ' + tilde(bdir))
    started = False
    try:
        if find_procs('serve') or lock_held():      # the watchdog brought him back (plan 4.8): stop him again
            log('he came back before the swap; stopping him again')
            stop_him()
            listing = data_listing()
        applied = []
        with NoInterrupt():
            set_state(bdir, 'applying')
            n = 0
            for p in plan['add'] + plan['replace']:
                dest = app_path(p)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                put_file(os.path.join(sdir, 'files', *p.split('/')), dest, MODES[man['files'][p]['mode']])
                applied.append(p)
                n += 1
                if CFG.die_after and n >= CFG.die_after:
                    log('test: dying after', n, 'files')
                    os._exit(9)
            for p in plan['delete']:
                os.unlink(app_path(p))
            for d in set(os.path.dirname(app_path(p)) for p in applied + plan['delete']):
                fsync_dir(d)
            set_state(bdir, 'applied')
        for p in applied:
            dest = app_path(p)
            if sha_file(dest) != man['files'][p]['sha256'] \
                    or stat.S_IMODE(os.lstat(dest).st_mode) != MODES[man['files'][p]['mode']]:
                raise Fail('%s did not land right' % p)
        for p in plan['delete']:
            if os.path.lexists(app_path(p)):
                raise Fail('%s was not removed' % p)
        now = data_listing()
        if now != listing:
            log('data listing changed:', listing_diff(listing, now)[:50])
            raise Fail('his data folder changed during the update')
        if key_stats() != keys:
            raise Fail('the key file changed during the update')
        say('Put in %d new file(s).' % len(applied) + (' Took out %d old file(s).' % len(plan['delete'])
                                                      if plan['delete'] else ''))
        tree_check(pk)
        if man['setup']:
            run_setup(man['setup'])
        offline_check(man, applied, sdir)
        if no_start:
            set_state(bdir, 'done')
        else:
            say('Starting him...')
            set_state(bdir, 'applied', started=True)
            started = True
            start_him(port)
            live_check(port, note if was_running else None, man)
            say("He's up.")
            set_state(bdir, 'done')
    except (Exception, KeyboardInterrupt) as e:
        reason = (e.why if isinstance(e, Refuse) else ('interrupted' if isinstance(e, KeyboardInterrupt) else
                  str(e) if isinstance(e, Fail) else 'an unexpected %s' % type(e).__name__))
        log('failed after the swap began:', type(e).__name__, e)
        try:
            remove_ours(sdir)
        except (OSError, RuntimeError):
            pass
        if man['data_migrates'] and started:
            try:
                stop_him()
            except Refuse:
                pass
            set_state(bdir, 'needs-help')
            say('Something went wrong: %s.' % reason)
            say("He's stopped. This update changes how his records are kept, so it was not rolled back by itself.")
            say('Ask for help, or run: sh ~/taylor-live/update.sh --rollback --yes')
            return 3
        return rollback_auto(bdir, reason, was_running)
    prune_backups(bdir)
    try:
        remove_ours(sdir)
    except (OSError, RuntimeError):
        pass
    log('done', man['id'], 'applied', len(applied), 'deleted', len(plan['delete']))
    for line in man['notes']:
        say(line)
    if no_start:
        say('Left him stopped. Start him with: cd ~/taylor-live && python serve.py')
    else:
        say('Done. Open Chrome and pull down to reload.')
    return 0


def main():
    global CFG
    try:
        signal.signal(signal.SIGHUP, signal.SIG_IGN)       # closing Termux mid-update must not cut the swap short
    except (OSError, ValueError, AttributeError):
        pass
    CFG = make_cfg()
    args = list(ARGS)
    known = ('--check', '--status', '--rollback', '--rollback-from', '--no-start', '--force', '--yes', '--help', '-h')
    flags = [a for a in args if a.startswith('-')]
    for f in flags:
        if f not in known:
            say('Unknown option: ' + f)
            say('Use: sh update.sh [ZIP] | --check ZIP | --status | --rollback | --no-start | --force')
            return 2
    if '--help' in args or '-h' in args:
        say('Use: sh update.sh [ZIP] | --check ZIP | --status | --rollback | --no-start | --force')
        return 0
    plain = [a for a in args if not a.startswith('-')]
    try:
        if '--status' in args:
            return cmd_status()
        if '--check' in args:
            return cmd_check(os.path.abspath(os.path.expanduser(plain[0])) if plain else None)
        lock = take_lock()
        log('run', 'app', CFG.app, 'args', ' '.join(args))
        if '--rollback-from' in args:
            if not plain:
                raise Refuse('Which backup?', 'Run: sh ~/taylor-live/update.sh --rollback')
            return cmd_rollback_from(plain[0])
        if '--rollback' in args:
            return cmd_rollback(lock)
        return cmd_update(os.path.abspath(os.path.expanduser(plain[0])) if plain else None,
                          '--force' in args, '--no-start' in args)
    except Refuse as r:
        say(r.why)
        if r.todo:
            say(r.todo)
        log('refused:', r.why, r.detail or '')
        return 2
    except RFail as e:
        log('rollback failed:', e)
        say("Rollback didn't finish. His data in ~/taylor-live/data is safe.")
        say('Run: sh %s --rollback' % tilde(os.path.join(e.bdir, 'update.sh')))
        return 3
    except KeyboardInterrupt:
        say('Stopped before anything was changed.')
        return 2


sys.exit(main())
PYEOF
