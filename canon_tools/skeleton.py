"""skeleton.py: the 53 body bones of ARTICULATION_SPEC §2.14, by name, with parents.

_R = his right (image left in the front view), _L = his left (image right). skeleton.mjs holds the same list;
tests/test_parity.py checks they agree."""

TRUNK = [('pelvis', None), ('lumbar', 'pelvis'), ('chest', 'lumbar'), ('neckLow', 'chest'), ('head', 'neckLow')]
ARM = [('clav', 'chest'), ('upperArm', 'clav'), ('forearm', 'upperArm'), ('hand', 'forearm'), ('palmArch', 'hand')]
for f, root in (('index', 'hand'), ('middle', 'hand'), ('ring', 'palmArch'), ('little', 'palmArch'), ('thumb', 'hand')):
    ARM += [(f + '1', root), (f + '2', f + '1'), (f + '3', f + '2')]
LEG = [('thigh', 'pelvis'), ('shin', 'thigh'), ('foot', 'shin'), ('toes', 'foot')]
SIDED = {n for n, _ in ARM + LEG}


def _side(name, s):
    return name + '_' + s if name in SIDED else name


def body_bones():
    """[(id, parent)] in a parent-first order."""
    out = list(TRUNK)
    for s in ('R', 'L'):
        out += [(_side(n, s), _side(p, s)) for n, p in ARM]
        out += [(_side(n, s), _side(p, s)) for n, p in LEG]
    return out


BODY = dict(body_bones())
BREATH = ['breathBelly', 'breathRibs', 'breathChest', 'breathClav']
assert len(BODY) == 53, len(BODY)


def is_body(name):
    return name in BODY


def adjacent(a, b, parents):
    """True if a is b's parent or b is a's parent (parents: id -> parent id)."""
    return parents.get(a) == b or parents.get(b) == a


def mirror(name):
    if name.endswith('_R'):
        return name[:-2] + '_L'
    if name.endswith('_L'):
        return name[:-2] + '_R'
    return name
