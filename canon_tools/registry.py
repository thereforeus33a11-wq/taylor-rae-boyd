#!/usr/bin/env python3
"""registry.py: the piece registry (CANON_PLAN §8.3 registry/pieces.json). Every piece is keyed to the md5 of the
base it was cut from; when a base changes, every piece cut from it, and every piece that depends on one of those, is
flagged stale until it is re-cut and refreshed.

File format (JSON):
    {"v": 1,
     "bases":  {name: {"file", "md5"}},
     "pieces": {id: {"base": name, "baseMd5": md5, "md5": md5 of the piece's RGBA, "dependsOn": [piece ids],
                     "track": "W4", "stale": false, "why": ""}}}

    python3 registry.py REG.json add-base NAME FILE           (md5 of FILE; re-adding a changed file flags pieces)
    python3 registry.py REG.json add-piece ID BASE MD5 [--dep ID ...] [--track W4]
    python3 registry.py REG.json stale                          (prints the stale pieces; exit 1 if any)
    python3 registry.py REG.json refresh ID MD5                 (re-cut from the current base)
"""
import argparse
import hashlib
import json
import os
import sys


def md5_file(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


class Registry:
    def __init__(self, data=None):
        self.d = data or {'v': 1, 'bases': {}, 'pieces': {}}

    @classmethod
    def load(cls, path):
        if os.path.exists(path):
            with open(path) as f:
                return cls(json.load(f))
        return cls()

    def save(self, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w') as f:
            json.dump(self.d, f, indent=1, sort_keys=True)
            f.write('\n')

    # -------------------------------------------------------------------------------------- bases
    def set_base(self, name, md5, file=''):
        """Record a base's md5. If it changed, flag every piece cut from it and every piece depending on those.
        Returns the sorted list of newly flagged piece ids."""
        old = self.d['bases'].get(name)
        self.d['bases'][name] = {'file': file or (old or {}).get('file', ''), 'md5': md5}
        if old is None or old['md5'] == md5:
            return []
        direct = [pid for pid, p in self.d['pieces'].items() if p['base'] == name and p['baseMd5'] != md5]
        return self._flag(direct, 'base %s changed (%s -> %s)' % (name, old['md5'][:8], md5[:8]))

    def _dependents(self, ids):
        out = set(ids)
        frontier = list(ids)
        while frontier:
            cur = frontier.pop()
            for pid, p in self.d['pieces'].items():
                if cur in p.get('dependsOn', []) and pid not in out:
                    out.add(pid)
                    frontier.append(pid)
        return out

    def _flag(self, ids, why):
        flagged = []
        for pid in sorted(self._dependents(ids)):
            p = self.d['pieces'][pid]
            if not p.get('stale'):
                flagged.append(pid)
            p['stale'] = True
            p['why'] = why if pid in ids else 'depends on a stale piece (%s)' % why
        return flagged

    # -------------------------------------------------------------------------------------- pieces
    def add_piece(self, pid, base, md5, depends_on=(), track=''):
        if base not in self.d['bases']:
            raise KeyError('unknown base %s' % base)
        for dep in depends_on:
            if dep not in self.d['pieces']:
                raise KeyError('unknown piece %s' % dep)
        old = self.d['pieces'].get(pid)
        if old is not None and (old.get('stale') or old['baseMd5'] != self.d['bases'][old['base']]['md5']):
            raise ValueError('%s is stale; re-cut it and use refresh' % pid)
        self.d['pieces'][pid] = {'base': base, 'baseMd5': self.d['bases'][base]['md5'], 'md5': md5,
                                 'dependsOn': sorted(depends_on), 'track': track, 'stale': False, 'why': ''}
        if self._cycle(pid):
            if old is None:
                del self.d['pieces'][pid]
            else:
                self.d['pieces'][pid] = old
            raise ValueError('%s would depend on itself' % pid)
        stale_deps = [d for d in depends_on if self.d['pieces'][d].get('stale')]
        if stale_deps:
            # refresh order: a piece built on a stale piece is stale itself until both are re-cut
            self.d['pieces'][pid].update(stale=True, why='depends on a stale piece (%s)' % ', '.join(sorted(stale_deps)))
        # a piece whose pixels changed makes its dependents stale
        if old is not None and old['md5'] != md5:
            deps = self._dependents([pid]) - {pid}
            return self._flag(sorted(deps), 'piece %s changed' % pid) if deps else []
        return []

    def _cycle(self, start):
        seen = set()
        stack = list(self.d['pieces'][start].get('dependsOn', []))
        while stack:
            cur = stack.pop()
            if cur == start:
                return True
            if cur in seen or cur not in self.d['pieces']:
                continue
            seen.add(cur)
            stack += self.d['pieces'][cur].get('dependsOn', [])
        return False

    def refresh(self, pid, md5):
        """The piece was re-cut from its base's current md5. Pieces depending on it stay stale until refreshed;
        if its pixels changed they are (re)flagged."""
        p = self.d['pieces'][pid]
        stale_deps = [d for d in p.get('dependsOn', []) if self.d['pieces'][d].get('stale')]
        if stale_deps:
            raise ValueError('%s depends on stale %s; refresh those first' % (pid, ', '.join(stale_deps)))
        changed = p['md5'] != md5
        p.update(baseMd5=self.d['bases'][p['base']]['md5'], md5=md5, stale=False, why='')
        if changed:
            deps = self._dependents([pid]) - {pid}
            return self._flag(sorted(deps), 'piece %s changed' % pid) if deps else []
        return []

    def stale(self):
        """Every piece cut from an older base md5, or marked stale through a dependency."""
        out = []
        for pid, p in sorted(self.d['pieces'].items()):
            if p.get('stale') or p['baseMd5'] != self.d['bases'][p['base']]['md5']:
                out.append(pid)
        return out

    def check_rig(self, rig):
        """Pieces in a rig2 dict that disagree with the registry: not registered, stale, cut from another base,
        from another md5 of its base, or with other pixels (its own md5). Returns [(piece id, why)]."""
        bad = []
        st = set(self.stale())
        for p in rig['pieces']:
            r = self.d['pieces'].get(p['id'])
            if r is None:
                bad.append((p['id'], 'not registered'))
                continue
            if p['id'] in st:
                bad.append((p['id'], 'stale'))
            if r['base'] != p['base']['name']:
                bad.append((p['id'], 'piece base differs'))
            elif r['baseMd5'] != p['base']['md5']:
                bad.append((p['id'], 'base md5 differs from the registry'))
            if r['md5'] != p['md5']:
                bad.append((p['id'], 'piece md5 differs'))
        return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reg')
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('add-base'); a.add_argument('name'); a.add_argument('file')
    b = sub.add_parser('add-piece'); b.add_argument('id'); b.add_argument('base'); b.add_argument('md5')
    b.add_argument('--dep', action='append', default=[]); b.add_argument('--track', default='')
    sub.add_parser('stale')
    r = sub.add_parser('refresh'); r.add_argument('id'); r.add_argument('md5')
    o = ap.parse_args(argv)
    R = Registry.load(o.reg)
    if o.cmd == 'add-base':
        print(json.dumps({'flagged': R.set_base(o.name, md5_file(o.file), o.file)}))
    elif o.cmd == 'add-piece':
        print(json.dumps({'flagged': R.add_piece(o.id, o.base, o.md5, o.dep, o.track)}))
    elif o.cmd == 'refresh':
        print(json.dumps({'flagged': R.refresh(o.id, o.md5)}))
    elif o.cmd == 'stale':
        s = R.stale()
        print(json.dumps({'stale': s}))
        return 1 if s else 0
    R.save(o.reg)
    return 0


if __name__ == '__main__':
    sys.exit(main())
