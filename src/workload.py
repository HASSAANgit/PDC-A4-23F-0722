"""Workload: count primes <= n (Option 2). Serial and parallel (multiprocessing) versions."""
import math
import numpy as np
from multiprocessing import Pool


def serial_primes(n):
    """Fastest serial version: odd-only numpy sieve. Index i represents number 2*i+3."""
    if n < 2:
        return 0
    if n == 2:
        return 1
    size = (n - 1) // 2
    sieve = np.ones(size, dtype=bool)
    for i in range((math.isqrt(n) - 3) // 2 + 1):
        if sieve[i]:
            q = 2 * i + 3
            sieve[(q * q - 3) // 2::q] = False
    return int(sieve.sum()) + 1  # +1 for the prime 2


def _base_primes(limit):
    """Small primes up to limit (odd only) used by every worker."""
    s = np.ones(limit + 1, dtype=bool)
    s[:2] = False
    for i in range(2, math.isqrt(limit) + 1):
        if s[i]:
            s[i * i::i] = False
    return [int(x) for x in np.nonzero(s)[0] if x > 2]


def _segment(args):
    """Count primes among odd numbers 2*i+3 for i in [lo, hi)."""
    lo, hi, n = args
    seg = np.ones(hi - lo, dtype=bool)
    v0 = 2 * lo + 3
    for q in _base_primes(math.isqrt(n)):
        m = max(q * q, ((v0 + q - 1) // q) * q)
        if m % 2 == 0:
            m += q
        idx = (m - 3) // 2 - lo
        if idx < hi - lo:
            seg[idx::q] = False
    return int(seg.sum())


def parallel_primes(n, p):
    """Split the odd-number index range into 4*p segments and sieve them with p workers."""
    if n < 2:
        return 0
    if n == 2:
        return 1
    size = (n - 1) // 2
    tasks_n = 4 * p
    step = -(-size // tasks_n)
    tasks = [(lo, min(lo + step, size), n) for lo in range(0, size, step)]
    with Pool(p) as pool:
        counts = pool.map(_segment, tasks)
    return sum(counts) + 1
