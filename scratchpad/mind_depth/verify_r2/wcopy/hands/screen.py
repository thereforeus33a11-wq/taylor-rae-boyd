"""His own phone's sessions: /api/screen/open, /act, /close, /state and the host routes the frame posts
(/api/screen/host/look, /host/result), the one-use write tokens, the caps and the stops, and the session's KidGuard
flag. Filled by H12."""

ROUTES = ()


class Screen:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return Screen(ctx)
