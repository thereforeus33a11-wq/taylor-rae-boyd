"""The house side of his life with the app closed (PART A): one mind at a time, the runner's supervision, what he
costs, his texts out and the owner's replies in, what he feels through the phone, his hands on it, and the Permissions
page. serve.py builds `api` (a SimpleNamespace of its own functions) and calls init(api); the modules never import
serve (it runs as __main__). Each module exposes init(api), which returns its house object, and ROUTES:
(method, path, method name on that object, opts), where fn(handler, arg) returns (code, obj[, headers]) and arg is the
query dict (GET), the parsed object (POST) or the bytes (raw).

opts is the one set every route of alive/ and hands/ uses, checked by serve.py's one gate in this order:
  fenced     the lease fence (X-Taylor-Mind) on a POST; paths under FENCED_PREFIXES are fenced without it
  max        the most bytes the body may have (Content-Length, before it is read); else MAX_BODY
  pair       the owner's paired page only (403 {error: 'pair'})
  switches   every switch named must be 'on' (423 {error: 'off', switch})
  awake      423 {error: 'paused'} while his mind is paused, then 451 while he has stepped away (kid)
  pageMind   the request carries the epoch of a visible page's lease
  writeToken the one-use write token his completed tap carries (hands/screen.py takes it)
  safetyOff  the Safety item named must be off (423 {error: 'safety', item})
  raw        the body is passed as bytes, not parsed
serve.py looks a route up in alive/ first, then hands/ (route below); there is no dispatcher here."""
import importlib

MODULES = ('lease', 'spend', 'supervisor', 'notify', 'senses', 'phonehands', 'perms')


class House:
    """One serve.py's alive objects. Several serve.py modules can be loaded in one test process; each gets its own."""

    def __init__(self, api):
        self.api = api
        self.routes = {}
        api.alive = self
        for name in MODULES:
            mod = importlib.import_module('alive.' + name)
            obj = mod.init(api)
            setattr(self, name, obj)
            for method, path, fn, opts in getattr(mod, 'ROUTES', ()):
                self.routes[(method, path)] = (getattr(obj, fn), dict(opts or {}))

    def route(self, method, path):
        return self.routes.get((method, path))

    def fenced(self):
        return tuple(p for (m, p), (_, o) in self.routes.items() if o.get('fenced'))

    def start(self):
        """At serve.py's start, after the bind: the threads."""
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


def init(api):
    return House(api)
