"""Test-only: the api names SEC1 adds to serve.py _alive_init for alive/secret.py (SECRET_SPEC §2.1, §9), built from a
loaded serve module, so the unit tests run the module against serve.py's real kid functions. SEC1 writes the same names
into _alive_init itself; load_memory is written here as SEC1 will write it (memory.json's stats, history and summaries).

    api = api_extra.build(serve_module)       # a SimpleNamespace like _alive_init's, plus the seven names
"""
import os
from types import SimpleNamespace


def load_memory_from(mod):
    def load_memory():
        m = mod.read_json(mod.dp('memory.json'))
        m = m if isinstance(m, dict) else {}
        st = m.get('stats') if isinstance(m.get('stats'), dict) else {}
        hist = m.get('history') if isinstance(m.get('history'), list) else []
        sums = m.get('summaries') if isinstance(m.get('summaries'), list) else []
        return {'stats': st, 'history': hist, 'summaries': sums}
    return load_memory


def build(mod, **over):
    """serve's own functions by name (the ones _alive_init gives alive/), plus load_people, web_search_on, kid_join,
    kid_tail, KID_JOIN, load_memory and their_words. Keyword arguments stand in for any of them."""
    api = SimpleNamespace(
        kid_hit=mod.kid_hit, kid_sexual=mod.kid_sexual, minor_here=mod.minor_here, minor_age=mod.minor_age,
        kid_state=mod.kid_state, kid_stop=mod.kid_stop, flag_minor=mod.flag_minor, diary=mod.diary,
        broadcast=mod.broadcast, now_ms=mod.now_ms, read_json=mod.read_json, write_json=mod.write_json,
        LOCK=mod.LOCK, ROOT=mod.ROOT, owner_ok=lambda h: mod.owner_ok(h), CFG=mod.CFG, dp=mod.dp, iso=mod.iso,
        # the seven SEC1 adds
        load_people=mod.load_people, web_search_on=mod.web_search_on, kid_join=mod.kid_join, kid_tail=mod.kid_tail,
        KID_JOIN=mod.KID_JOIN, load_memory=load_memory_from(mod), their_words=mod.their_words)
    for k, v in over.items():
        setattr(api, k, v)
    return api


def root_of(mod):
    return os.path.dirname(os.path.abspath(mod.__file__))
