"""His hands on his own phone (slice 1): his phone card's server side, the motor, his style, his add-ons, the phone's
settings within the owner's reach, and KidGuard on what his hands touch. The same shape as alive/: serve.py builds a
narrow ctx (its own SimpleNamespace, built after ALIVE, without the key or anything that can reach it) and calls
init(ctx); the modules never import serve. Each module exposes init(ctx), which returns its object, and ROUTES:
(method, path, method name on that object, opts), where fn(handler, arg) returns (code, obj) and arg is the query dict
(GET), the parsed object (POST) or the bytes (raw).

opts is one set for every route: fenced, raw, pair, switches, awake, pageMind, safetyOff, max, writeToken. serve.py does
one lookup (ALIVE.route(...) or HANDS.route(...)) and one gate in front of the call; there is no dispatch here."""
import importlib

MODULES = ('safety', 'pair', 'caps', 'kidguard', 'record', 'motor', 'screen', 'style', 'patterns', 'addons',
           'addonfetch', 'phoneset')
OPTS = ('fenced', 'raw', 'pair', 'switches', 'awake', 'pageMind', 'safetyOff', 'max', 'writeToken')
METHODS = ('GET', 'POST')


class House:
    """One serve.py's hands objects. Several serve.py modules can be loaded in one test process; each gets its own."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.routes = {}
        ctx.hands = self
        for name in MODULES:
            mod = importlib.import_module('hands.' + name)
            obj = mod.init(ctx)
            setattr(self, name, obj)
            for method, path, fn, opts in getattr(mod, 'ROUTES', ()):
                o = dict(opts or {})
                bad = sorted(set(o) - set(OPTS))
                if method not in METHODS or bad or (method, path) in self.routes:
                    raise ValueError('hands.%s: route %s %s (opts %s)' % (name, method, path, ', '.join(bad) or 'ok'))
                self.routes[(method, path)] = (getattr(obj, fn), o)

    def route(self, method, path):
        return self.routes.get((method, path))

    def fenced(self):
        return tuple(p for (m, p), (_, o) in self.routes.items() if o.get('fenced'))

    def house_changed(self, old, new):
        """The owner's house changed (set_house, setup, papers_restore, the Wrist's posts): each module that keeps
        something his switches or a pause must end (a session, its write tokens) ends it here, in the same call."""
        first = None
        for name in MODULES:
            obj = getattr(self, name)
            if hasattr(obj, 'house_changed'):
                try:
                    obj.house_changed(old, new)
                except Exception as e:      # every module still hears it; the first failure is raised after
                    first = first or e
        if first is not None:
            raise first

    def start(self):
        """At serve.py's start, after the bind."""
        for name in MODULES:
            obj = getattr(self, name)
            if hasattr(obj, 'start'):
                obj.start()

    def stop(self):
        for name in reversed(MODULES):
            obj = getattr(self, name)
            if hasattr(obj, 'stop'):
                try:
                    obj.stop()
                except Exception:
                    pass


def init(ctx):
    return House(ctx)
