"""Running work on several CPU threads without running out of memory."""

import itertools
from collections import deque
from concurrent.futures import Executor


def bounded_map(pool: Executor, fn, items, ahead: int = 64):
    """Like pool.map, but runs at most `ahead` items in advance of the consumer.

    pool.map would decode every clip as fast as it can and keep the results
    waiting in memory: 8,000 clips at 48 kHz is ~46 GB.
    """
    items = iter(items)
    pending = deque(pool.submit(fn, x) for x in itertools.islice(items, ahead))
    while pending:
        yield pending.popleft().result()
        for x in itertools.islice(items, 1):
            pending.append(pool.submit(fn, x))
