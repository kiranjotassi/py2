"""A stand-in for a database connection. It records what was asked of it."""


class Connection:
    def __init__(self, fail_on=None):
        self.events = []
        self._fail_on = fail_on

    def begin(self):
        self.events.append("begin")

    def execute(self, statement):
        if self._fail_on is not None and self._fail_on in statement:
            raise OSError(f"cannot run: {statement}")
        self.events.append(f"execute:{statement}")

    def commit(self):
        self.events.append("commit")

    def rollback(self):
        self.events.append("rollback")
