#!/usr/bin/env python3
"""Lanes for the hands build: each package builds in its own copy of W and merges back by the files it owns.

  python3 lane.py new <pkg>                 copy W to HB/lanes/<pkg>/app and record its starting checksums
  python3 lane.py status <pkg>              list files the lane changed, added or deleted since it started
  python3 lane.py merge <pkg> [--apply]     check and (with --apply) copy the lane's changes into W
  python3 lane.py drop <pkg>                delete HB/lanes/<pkg> (only after a merge was applied)

Ownership: HB/lanes/<pkg>/own.txt lists the package's files, one glob per line (relative to the app root, '#' comments).
A merge refuses when a changed path matches no glob, when W changed that file since the lane started (someone else
merged it), or when a target would resolve outside W. Never follows the vendor engine links. Merges take a lock.
"""
import fcntl, fnmatch, hashlib, json, os, shutil, sys, time

HB = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build'
W = os.path.join(HB, 'work', 'app')
LANES = os.path.join(HB, 'lanes')
LOG = os.path.join(HB, 'notes', 'merges.log')
SKIP_DIRS = {'__pycache__', 'node_modules', '.git'}
SKIP_TOP = {'data'}
SKIP_NAMES = {'venice_key.txt'}


def files(root):
    out = {}
    for dp, dns, fns in os.walk(root, followlinks=False):
        rel_dir = os.path.relpath(dp, root)
        top = rel_dir.split(os.sep)[0]
        if top in SKIP_TOP:
            dns[:] = []
            continue
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not os.path.islink(os.path.join(dp, d))]
        for f in fns:
            p = os.path.join(dp, f)
            if f in SKIP_NAMES or f.endswith('.pyc') or os.path.islink(p):
                continue
            rel = os.path.normpath(os.path.join(rel_dir, f))
            with open(p, 'rb') as fh:
                out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


def lane_dir(pkg):
    if not pkg or '/' in pkg or pkg.startswith('.'):
        sys.exit(f'bad package name: {pkg!r}')
    return os.path.join(LANES, pkg)


def owned(pkg):
    p = os.path.join(lane_dir(pkg), 'own.txt')
    if not os.path.exists(p):
        sys.exit(f'{p} is missing: write the package\'s owned files (globs) there first')
    return [l.strip() for l in open(p) if l.strip() and not l.strip().startswith('#')]


def diff(pkg):
    ld = lane_dir(pkg)
    start = json.load(open(os.path.join(ld, 'start.json')))
    now = files(os.path.join(ld, 'app'))
    changed = sorted(k for k in now if k in start and now[k] != start[k])
    added = sorted(k for k in now if k not in start)
    deleted = sorted(k for k in start if k not in now)
    return start, now, changed, added, deleted


def inside_w(rel):
    target = os.path.realpath(os.path.join(W, rel))
    return target == os.path.realpath(W) or target.startswith(os.path.realpath(W) + os.sep)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, pkg = sys.argv[1], sys.argv[2]
    ld = lane_dir(pkg)
    if cmd == 'new':
        if os.path.exists(ld):
            sys.exit(f'{ld} exists; drop it first or keep using it')
        os.makedirs(ld)
        with open(os.path.join(HB, 'work', '.merge.lock'), 'a') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            shutil.copytree(W, os.path.join(ld, 'app'), symlinks=True,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc', 'venice_key.txt'))
            json.dump(files(os.path.join(ld, 'app')), open(os.path.join(ld, 'start.json'), 'w'), indent=0, sort_keys=True)
        os.makedirs(os.path.join(ld, 'live2'), exist_ok=True)
        print(f'lane {pkg}: {ld}/app (from W at {time.strftime("%H:%M:%S")}); test scratch {ld}/live2')
        print(f'export TAYLOR_LIVE2={ld}/live2 PYTHONPYCACHEPREFIX={ld}/live2/pycache')
        return
    if cmd == 'status':
        _, _, ch, ad, de = diff(pkg)
        print(json.dumps({'changed': ch, 'added': ad, 'deleted': de}, indent=1))
        return
    if cmd == 'merge':
        apply = '--apply' in sys.argv
        globs = owned(pkg)
        with open(os.path.join(HB, 'work', '.merge.lock'), 'a') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            start, now, ch, ad, de = diff(pkg)
            wnow = files(W)
            problems = []
            for rel in ch + ad + de:
                if not any(fnmatch.fnmatch(rel, g) for g in globs):
                    problems.append(f'not owned by {pkg}: {rel}')
                if not inside_w(rel):
                    problems.append(f'resolves outside W: {rel}')
                if rel in start and wnow.get(rel) != start[rel]:
                    problems.append(f'W changed since the lane started (merge conflict): {rel}')
                if rel not in start and rel in wnow and wnow[rel] != now.get(rel):
                    problems.append(f'W already has a different new file: {rel}')
            report = {'pkg': pkg, 'changed': ch, 'added': ad, 'deleted': de, 'problems': problems}
            print(json.dumps(report, indent=1))
            if problems:
                sys.exit(2)
            if not apply:
                print('dry run: add --apply to copy into W')
                return
            src = os.path.join(ld, 'app')
            for rel in ch + ad:
                dst = os.path.join(W, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(os.path.join(src, rel), dst)
            for rel in de:
                os.remove(os.path.join(W, rel))
            with open(LOG, 'a') as fh:
                fh.write(json.dumps({'at': time.strftime('%Y-%m-%d %H:%M:%S'), **report}) + '\n')
            open(os.path.join(ld, 'MERGED'), 'w').write(time.strftime('%Y-%m-%d %H:%M:%S\n'))
            print(f'merged {len(ch)} changed, {len(ad)} added, {len(de)} deleted into W')
        return
    if cmd == 'drop':
        if not os.path.exists(os.path.join(ld, 'MERGED')) and '--force' not in sys.argv:
            sys.exit(f'{pkg} was not merged; add --force to drop it anyway')
        shutil.rmtree(ld)
        print(f'dropped {ld}')
        return
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
