"""KidGuard on what his hands touch (FIXED, never a switch): page() over a whole page's words (a marker anywhere and
a sexual word anywhere stops it; a marker alone flags it), kept_line() for what he types, built on serve.py's own
tokenizer and table through ctx. Filled by H11."""

ROUTES = ()


class KidGuard:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return KidGuard(ctx)
