"""The Safety items for his hands, read only through here: on(key), master() and cap(), each through serve.py's
safety_master, safety_on and breaker_cap on the house as it stands (or the house passed in). A missing item reads ON:
only the owner's exact 'off' turns one off, and the master off suspends every item.

The items his hands read: refusalStop (three refused moves close his phone), batteryStop (battery and heat),
phoneLimits (the phone-setting limits), captionFloor (readable captions on his style), addons (add-ons off the
internet), and alive3's handsLimits (his moves on their phone)."""

ROUTES = ()

HANDS_ITEMS = ('handsLimits', 'refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons')


class Safety:
    def __init__(self, ctx):
        self.ctx = ctx

    def _house(self, house):
        return self.ctx.load_house() if house is None else house

    def on(self, key, house=None):
        """One item's effective value: True unless the owner turned it (or the master) off."""
        return bool(self.ctx.safety_on(self._house(house), key))

    def master(self, house=None):
        return bool(self.ctx.safety_master(self._house(house)))

    def cap(self, house=None):
        """The Hourly cost breaker's cap: None (the house default), the owner's number, or inf with the breaker off."""
        return self.ctx.breaker_cap(self._house(house))


def init(ctx):
    return Safety(ctx)
