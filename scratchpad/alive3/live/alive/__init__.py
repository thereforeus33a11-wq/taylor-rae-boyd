"""The house side of his life with the app closed (PART A): one mind at a time, the runner's supervision, what he
costs, his texts out and the owner's replies in, what he feels through the phone, his hands on it, and the Permissions
page. serve.py builds `api` (a SimpleNamespace of its own functions) and calls init(api); the modules never import
serve (it runs as __main__). Each module exposes init(api), which returns its house object, and ROUTES:
(method, path, method name on that object, opts) with opts {fenced, token, max}: one dispatcher (dispatch below)."""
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
