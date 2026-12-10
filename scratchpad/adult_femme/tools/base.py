"""Adult-femme study: point the reused A-D tools (read-only) at the soft-chest base, and make every write go
only under adult_femme/. Import this module first; it patches canon.CANON, canon.save, canon.save_any and
canon._check_path in memory (nothing in adult_cues/ is edited)."""
import os, sys
os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')
sys.dont_write_bytecode = True
SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
AF = SCR + '/adult_femme'
sys.path.insert(0, AF + '/tools')
sys.path.insert(1, SCR + '/adult_cues/tools')
import canon as C

BASE_IMG = {'front': SCR + '/chest_swell/final/clothed_front.png',
            'hisleft': SCR + '/chest_swell/final/clothed_hisleft.png'}
C.CANON = dict(BASE_IMG)
OFF = [SCR + '/venice_help/turnaround/final', SCR + '/chest_swell', SCR + '/fly_closed', SCR + '/rig_him',
       '/home/user/kyoko-agent/taylor/live', SCR + '/adult_cues', SCR + '/venice_help/refs_excluded']
OFF = [os.path.realpath(p) for p in OFF]


def _check_path(path):
    rp = os.path.realpath(os.path.abspath(path))
    for bad in OFF:
        if rp == bad or rp.startswith(bad.rstrip('/') + '/'):
            raise PermissionError('refusing to write inside off-limits folder: ' + rp)
    if not (rp.startswith(os.path.realpath(AF) + '/') or rp.startswith('/dev/shm/af/')):
        raise PermissionError('refusing to write outside adult_femme/ (or /dev/shm/af): ' + rp)
    return rp


C._check_path = _check_path
_save, _save_any = C.save, C.save_any


def load_base(view):
    return C.load(BASE_IMG[view])
