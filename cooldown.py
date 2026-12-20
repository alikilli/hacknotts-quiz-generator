from math import ceil
from time import monotonic


class Cooldown:
    def __init__(self, seconds, clock=monotonic):
        self.seconds = seconds
        self.clock = clock
        self.expiry = {}

    def check(self, host: str) -> int:
        now = self.clock()
        if host in self.expiry and self.expiry[host] > now:
            return ceil(self.expiry[host] - now)

        # remove old timers
        for ip in list(self.expiry):
            if self.expiry[ip] <= now:
                del self.expiry[ip]

        self.expiry[host] = now + self.seconds
        return 0
