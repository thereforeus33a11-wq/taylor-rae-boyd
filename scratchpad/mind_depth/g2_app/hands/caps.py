"""His screen caps: DEFAULTS (the same numbers as js/config.js BUDGET) and effective(house, will_on), where an owner's
number in house.hands.caps is used as written and null is the house default that Free will multiplies. Filled by H1a."""

ROUTES = ()


class Caps:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return Caps(ctx)
