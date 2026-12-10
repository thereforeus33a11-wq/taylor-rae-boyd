"""The owner's pairing: python serve.py --pair writes a hashed six-word code to data/owner/pair_code.json, the page
posts it to /api/pair and gets the owner's cookie; owner_ok(handler) reads data/owner/pair.json. Filled by H1a."""

ROUTES = ()


class Pair:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return Pair(ctx)
