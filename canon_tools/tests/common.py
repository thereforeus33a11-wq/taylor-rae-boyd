"""Shared test setup: canon_tools on the path, one synthetic rig built per test run (made-up shapes only)."""
import atexit
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

_CACHE = {}


def tmpdir():
    if 'tmp' not in _CACHE:
        _CACHE['tmp'] = tempfile.mkdtemp(prefix='canon_tools_test_')
    return _CACHE['tmp']


def synth_rig():
    """(rig dict, report, out_dir) of the synthetic test cut, built once."""
    if 'rig' not in _CACHE:
        import pipeline
        out = os.path.join(tmpdir(), 'synth')
        rig, rep = pipeline.synth_rig(out)
        _CACHE['rig'] = (rig, rep, out)
    rig, rep, out = _CACHE['rig']
    return copy.deepcopy(rig), rep, out


def limits():
    """R0's parsed limits.json (the rig2 core snapshot on this branch)."""
    import validate_rig2
    p = validate_rig2.find_limits()
    if p is None:
        raise RuntimeError('limits.json not found (expected _work/canon/rig2_core/js/rig2/limits.json)')
    return load_json(p)


def load_json(path):
    with open(path) as f:
        return json.load(f)


def node(script, *args, stdin=None):
    r = subprocess.run(['node', os.path.join(TOOLS, script)] + list(args), capture_output=True, text=True, input=stdin)
    if r.returncode not in (0, 1):
        raise RuntimeError(r.stderr)
    return r


def cleanup():
    if 'tmp' in _CACHE:
        shutil.rmtree(_CACHE['tmp'], ignore_errors=True)


atexit.register(cleanup)
