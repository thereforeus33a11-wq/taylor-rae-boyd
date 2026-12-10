"""His style (the Closet): data/style/current.json, versions.jsonl and his shelf; /api/style, /api/style/apply (his
changes, with a write token, or a theme) and /api/style/owner. Filled by H6 and H15."""

ROUTES = ()


class Style:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return Style(ctx)
