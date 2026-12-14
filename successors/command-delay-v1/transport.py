"""Causal delayed transport for the synthetic command edge."""

from bisect import bisect_right
from collections import deque


class DelayedCommand:
    def __init__(self, lag, local_neutral):
        self.lag = lag
        self.local_neutral = local_neutral
        self.fallback = False
        self.pending = deque()
        self.applied = 0.0

    def at(self, time, publication):
        if publication is not None:
            command, self.fallback = publication
            if self.local_neutral and self.fallback:
                self.pending.clear()
                self.applied = 0.0
            else:
                self.pending.append((time+self.lag, command))
        while self.pending and self.pending[0][0] <= time:
            _, self.applied = self.pending.popleft()
        return self.applied


class HistoryCommand:
    """Direct issue-time selection, independent of the FIFO implementation."""

    def __init__(self, lag, local_neutral):
        self.lag = lag
        self.local_neutral = local_neutral
        self.times = []
        self.commands = []
        self.latest_invalidation = None
        self.fallback = False

    def at(self, time, publication):
        if publication is not None:
            command, self.fallback = publication
            self.times.append(time)
            self.commands.append(command)
            if self.local_neutral and self.fallback:
                self.latest_invalidation = time
        i = bisect_right(self.times, time-self.lag)-1
        if i < 0 or (self.latest_invalidation is not None and self.times[i] <= self.latest_invalidation):
            return 0.0
        return self.commands[i]
