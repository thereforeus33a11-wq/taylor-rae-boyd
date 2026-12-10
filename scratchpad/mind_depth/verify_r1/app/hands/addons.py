"""His add-ons (the workshop): data/addons/index.json and each version's code, save and put up (with a write token),
and the owner's off, back, remove, restore, approve and decline. Filled by H7 and H16."""

ROUTES = ()


class Addons:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return Addons(ctx)
