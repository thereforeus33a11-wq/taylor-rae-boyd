"""His hands record (data/hands/record.jsonl, 30 days) and his screen history: each step he took on his own phone,
by page, never a picture. Filled by H12."""

ROUTES = ()


class Record:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return Record(ctx)
