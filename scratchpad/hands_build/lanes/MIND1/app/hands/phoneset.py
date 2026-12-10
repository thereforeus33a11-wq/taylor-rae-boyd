"""The phone's settings within his reach (wallpaper, lock screen, brightness, music volume) through Termux:API, each
only while Hands is on and its tick in house.hands.phoneAllowed is on; what the phone had before is kept so the
owner can put it back. Filled by H9."""

ROUTES = ()


class PhoneSet:
    def __init__(self, ctx):
        self.ctx = ctx


def init(ctx):
    return PhoneSet(ctx)
