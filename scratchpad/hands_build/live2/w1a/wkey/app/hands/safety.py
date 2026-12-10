"""The Safety items for his hands, read only through here: on(key), master() and cap(), each through serve.py's
safety_master, safety_on and breaker_cap (a missing item reads ON). Filled by H1a."""

ROUTES = ()


class Safety:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return Safety(ctx)
