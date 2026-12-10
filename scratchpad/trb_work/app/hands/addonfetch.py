"""An add-on's fetch: /api/addons/fetch through ctx.fetch_text, only while the Safety item addons is off, every
answer read whole by KidGuard before the add-on gets it. Filled by H19."""

ROUTES = ()


class AddonFetch:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return AddonFetch(ctx)
