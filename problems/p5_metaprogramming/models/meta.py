"""Building blocks that write the repeated parts of a class for you.

Everything below is a placeholder so the tests can import it. PROBLEM.md says what
each one has to become.
"""


class Positive:
    def __init__(self):
        raise NotImplementedError


class Registered:
    def __init_subclass__(cls, **kwargs):
        raise NotImplementedError


class Proxy:
    def __init__(self, target):
        raise NotImplementedError


def auto_repr(cls):
    raise NotImplementedError
