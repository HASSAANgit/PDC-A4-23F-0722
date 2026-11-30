"""Runs everything end-to-end:  python src/main.py   (add --quick for a fast smoke test)"""
import csv
import os
import sys
import time

import metrics
import plot
from workload import parallel_primes, serial_primes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = [10**6, 10**7, 10**8]
PROCS = [1, 2, 4, 8]
REPEATS = 5
KNOWN = {10**6: 78498, 10**7: 664579, 10**8: 5761455}  # pi(n) for correctness checks


def timed(fn, *a):
    t = time.perf_counter()
    r = fn(*a)
    return r, time.perf_counter() - t


def main():
    quick = "--quick" in sys.argv
    sizes = [10**5, 10**6] if quick else SIZES
    reps = 2 if quick else REPEATS
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    path = os.path.join(ROOT, "results", "raw_timings.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["workload", "n", "p", "run", "time_sec"])
        for n in sizes:
            for run in range(1, reps + 1):
                r, t = timed(serial_primes, n)
                if n in KNOWN:
                    assert r == KNOWN[n], f"serial wrong for n={n}: {r}"
                w.writerow(["primes_serial", n, 1, run, f"{t:.6f}"])
            print(f"serial   n={n:.0e} done", flush=True)
            for p in PROCS:
                for run in range(1, reps + 1):
                    r, t = timed(parallel_primes, n, p)
                    if n in KNOWN:
                        assert r == KNOWN[n], f"parallel wrong for n={n}, p={p}: {r}"
                    w.writerow(["primes_parallel", n, p, run, f"{t:.6f}"])
                f.flush()
                print(f"parallel n={n:.0e} p={p} done", flush=True)
    metrics.main()
    plot.main()


if __name__ == "__main__":
    main()
