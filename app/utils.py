from contextlib import contextmanager
from time import perf_counter


@contextmanager
def timer():
    t0 = perf_counter()
    try:
        yield lambda: (perf_counter() - t0)
    finally:
        pass
