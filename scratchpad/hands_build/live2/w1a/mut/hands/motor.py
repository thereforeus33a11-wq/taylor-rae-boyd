"""The motor: his move on a screenful turned into a plan with human timing (reach, press, drag, the thumb that
misses now and then). Filled by H4."""

ROUTES = ()


class Motor:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return Motor(ctx)
