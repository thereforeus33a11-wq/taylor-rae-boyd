"""His screen caps: DEFAULTS (the same numbers as js/config.js BUDGET), WILL (the same numbers with Free will on, as
js/config.js budgetFor gives them), RANGES (what the owner may set in house.hands.caps) and effective(house, will_on).

One rule, the Hourly cost breaker's: an owner's number in house.hands.caps is used as written (Free will doesn't
multiply it); null is the house default, which Free will raises. The two add-on fetch numbers are build choices the
owner can change like any other; Free will leaves them as they are.

serve.py imports the plain functions below for its house checks (valid, base); the hands modules read effective()."""

ROUTES = ()

KEYS = ('looksPerHour', 'looksPerDay', 'sessionLooks', 'sessionMinutes', 'fetchesPerHour', 'fetchKB')
DEFAULTS = {'looksPerHour': 40, 'looksPerDay': 240, 'sessionLooks': 40, 'sessionMinutes': 15, 'fetchesPerHour': 30,
            'fetchKB': 64}
WILL = {'looksPerHour': 60, 'looksPerDay': 400, 'sessionLooks': 60, 'sessionMinutes': 25, 'fetchesPerHour': 30,
        'fetchKB': 64}
RANGES = {'looksPerHour': (1, 200), 'looksPerDay': (1, 2000), 'sessionLooks': (5, 200), 'sessionMinutes': (5, 120),
          'fetchesPerHour': (1, 600), 'fetchKB': (16, 512)}
# the names js/config.js BUDGET gives the same numbers (the parity test reads them there)
JS_NAMES = {'looksPerHour': 'screenLooksPerHour', 'looksPerDay': 'screenLooksPerDay', 'sessionLooks': 'sessionLooks',
            'sessionMinutes': 'sessionMinutes', 'fetchesPerHour': 'addonFetchesPerHour', 'fetchKB': 'addonFetchKB'}


def fresh():
    """house.hands.caps as it starts: every number the house default."""
    return {k: None for k in KEYS}


def valid(key, v):
    """A number the owner may set for this cap: a whole number in its range (null is always fine: the default)."""
    if key not in RANGES or not isinstance(v, int) or isinstance(v, bool):
        return False
    lo, hi = RANGES[key]
    return lo <= v <= hi


def _owner(house, key):
    hp = house.get('hands') if isinstance(house, dict) else None
    c = hp.get('caps') if isinstance(hp, dict) else None
    v = c.get(key) if isinstance(c, dict) else None
    return v if valid(key, v) else None


def effective(house, will_on):
    """The caps in force: the owner's number as written, else the house default (Free will's when it is on)."""
    d = WILL if will_on else DEFAULTS
    out = {}
    for k in KEYS:
        v = _owner(house, k)
        out[k] = d[k] if v is None else v
    return out


def base(house):
    """The caps with Free will left out: what the direction rule compares (Free will is not the owner's pairing's
    business, so turning it on never counts as raising a cap)."""
    return effective(house, False)


class Caps:
    def __init__(self, ctx):
        self.ctx = ctx

    def now(self, house=None):
        """The caps in force for this house now (Free will as the house has it)."""
        h = self.ctx.load_house() if house is None else house
        sw = h.get('switches') if isinstance(h, dict) else None
        return effective(h, isinstance(sw, dict) and sw.get('will') == 'on')


def init(ctx):
    return Caps(ctx)
