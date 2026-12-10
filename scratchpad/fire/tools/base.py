"""Attitude study (fire/): point the reused A-D and E tools (read-only) at the CLOSED-FLY base, and make every
write go only under fire/ (or /dev/shm/fire/). Import this module first; it patches canon.CANON, canon._check_path
in memory (nothing in adult_cues/ or adult_femme/ is edited, and no bytecode is written there)."""
import os, sys
os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')
sys.dont_write_bytecode = True
SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
FIRE = SCR + '/fire'
AF = FIRE  # some reused modules read base.AF as "the study folder"
for p in (FIRE + '/tools', SCR + '/adult_femme/tools', SCR + '/adult_cues/tools'):
    if p in sys.path:
        sys.path.remove(p)
sys.path.insert(0, SCR + '/adult_cues/tools')
sys.path.insert(0, SCR + '/adult_femme/tools')
sys.path.insert(0, FIRE + '/tools')
sys.modules.setdefault('base', sys.modules[__name__])
import canon as C

BASE_IMG = {'front': SCR + '/fly_closed/final/clothed_front.png',
            'hisleft': SCR + '/fly_closed/final/clothed_hisleft.png'}
C.CANON = dict(BASE_IMG)
OFF = [SCR + '/venice_help', SCR + '/chest_swell', SCR + '/fly_closed', SCR + '/rig_him',
       '/home/user/kyoko-agent/taylor/live', SCR + '/adult_cues', SCR + '/adult_femme']
OFF = [os.path.realpath(p) for p in OFF]


def _check_path(path):
    rp = os.path.realpath(os.path.abspath(path))
    for bad in OFF:
        if rp == bad or rp.startswith(bad.rstrip('/') + '/'):
            raise PermissionError('refusing to write inside off-limits folder: ' + rp)
    if not (rp.startswith(os.path.realpath(FIRE) + '/') or rp.startswith('/dev/shm/fire/')):
        raise PermissionError('refusing to write outside fire/ (or /dev/shm/fire): ' + rp)
    return rp


C._check_path = _check_path


def load_base(view):
    return C.load(BASE_IMG[view])
