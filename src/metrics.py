"""Metrics engine: reads results/raw_timings.csv, writes results/metrics.csv, prints table."""
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "results", "raw_timings.csv")
OUT = os.path.join(ROOT, "results", "metrics.csv")


def speedup(ts, tp):
    return ts / tp


def efficiency(s, p):
    return s / p


def cost(p, tp):
    return p * tp


def overhead(p, tp, ts):
    return p * tp - ts


def serial_fraction(s, p):
    """Karp-Flatt / Amdahl serial fraction; undefined for p = 1."""
    if p == 1:
        return float("nan")
    return (1.0 / s - 1.0 / p) / (1.0 - 1.0 / p)


def compute():
    df = pd.read_csv(RAW)
    med = df.groupby(["workload", "n", "p"])["time_sec"].median().reset_index()
    ser = med[med.workload.str.endswith("serial")].set_index("n")["time_sec"]
    par = med[med.workload.str.endswith("parallel")]
    rows = []
    for _, r in par.iterrows():
        n, p, tp = int(r.n), int(r.p), r.time_sec
        ts = ser[n]
        s = speedup(ts, tp)
        rows.append(dict(n=n, p=p, T_S=ts, T_P=tp, speedup=s, efficiency=efficiency(s, p),
                         cost=cost(p, tp), overhead=overhead(p, tp, ts),
                         serial_fraction=serial_fraction(s, p)))
    m = pd.DataFrame(rows).sort_values(["n", "p"]).reset_index(drop=True)
    m.to_csv(OUT, index=False)
    return m


def isoefficiency_estimate(m, target=0.6):
    """Bonus: estimate n needed for E >= target as p doubles.
    Isoefficiency: E >= target  <=>  T_S >= K * T_o with K = target/(1-target).
    Using the largest measured n, T_S grows ~linearly with n, T_o is taken as measured,
    so n_needed = n_max * K * T_o / T_S (capped below by n_max when already satisfied)."""
    K = target / (1 - target)
    nmax = m.n.max()
    lines = []
    for p in sorted(m.p.unique()):
        if p == 1:
            continue
        r = m[(m.n == nmax) & (m.p == p)].iloc[0]
        need = nmax * K * max(r.overhead, 0) / r.T_S
        if r.efficiency >= target:
            lines.append(f"p={p}: E={r.efficiency:.2f} >= {target} already at n={nmax:.0e}")
        else:
            lines.append(f"p={p}: E={r.efficiency:.2f} < {target}; estimated n needed ~ {need:.2e} "
                         f"({need / nmax:.1f}x current)")
    return lines


def main():
    m = compute()
    print("\n=== Performance metrics (median times) ===")
    print(m.to_string(index=False, float_format=lambda x: f"{x:.4f}" if abs(x) < 1000 else f"{x:.3e}"))
    print("\n=== Bonus: problem size to maintain E >= 0.6 as p doubles ===")
    for l in isoefficiency_estimate(m):
        print(" ", l)
    return m


if __name__ == "__main__":
    main()
