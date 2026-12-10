"""Shared fixtures: synthetic figures (synth.py) built once per process, and a context loader."""
import atexit
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = os.path.dirname(HERE)
sys.path.insert(0, CHECKS)
sys.path.insert(1, os.path.dirname(CHECKS))

import synth  # noqa: E402
from ck_rig import load_rig, load_limits, load_drive_map  # noqa: E402
from ck_checks import Context, Settings  # noqa: E402

_ROOT = tempfile.mkdtemp(prefix='w0b_tests_')
atexit.register(shutil.rmtree, _ROOT, ignore_errors=True)
_BUILT = {}



def figure(fault=None):
    """Directory of a synthetic figure (rig2.json, limits.json, drives.json, poses.json, stacks.json, pages)."""
    key = fault or 'good'
    if key not in _BUILT:
        d = os.path.join(_ROOT, key)
        synth.build(d, fault)
        _BUILT[key] = d
    return _BUILT[key]


def context(fault=None, **settings):
    d = figure(fault)
    rig = load_rig(os.path.join(d, 'rig2.json'))
    lim = load_limits(os.path.join(d, 'limits.json'))
    dp = os.path.join(d, 'drives.json')
    dm = load_drive_map(dp) if os.path.exists(dp) else None
    hooks = settings.pop('hooks', 'auto')
    return Context(rig, lim, dm, Settings(**settings), 'auto', hooks)  # default settings unless a test overrides


def limits_doc(fault=None):
    with open(os.path.join(figure(fault), 'limits.json')) as f:
        return json.load(f)


def args(fault=None, *extra):
    d = figure(fault)
    dp = os.path.join(d, 'drives.json')
    return (['--rig', os.path.join(d, 'rig2.json'), '--limits', os.path.join(d, 'limits.json')]
            + (['--drives', dp] if os.path.exists(dp) else []) + ['--quiet'] + list(extra))


def fails(findings, check=None, kind=None):
    return [f for f in findings if f.get('level') != 'info' and (check is None or f['check'] == check)
            and (kind is None or f['kind'] == kind)]


def tmpfile(name, obj=None):
    p = os.path.join(_ROOT, name)
    if obj is not None:
        with open(p, 'w') as f:
            json.dump(obj, f)
    return p
