"""Reads results/metrics.csv and writes all plots to figures/."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)


def _lines(ax, m, col, ylabel, title, ideal=False, log=False):
    for n, g in m.groupby("n"):
        ax.plot(g.p, g[col], marker="o", label=f"n = {n:.0e}")
    if ideal:
        ps = sorted(m.p.unique())
        ax.plot(ps, ps, "k--", label="Ideal linear speedup")
    ax.set_xlabel("Number of processes p")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_xticks(sorted(m.p.unique()))
    if log:
        ax.set_yscale("log")
    ax.grid(True, alpha=0.3)
    ax.legend()


SPECS = [
    ("exec_time_vs_p.png", "T_P", "Parallel execution time T_P (s)", "Execution time vs. p", False, True),
    ("speedup_vs_p.png", "speedup", "Speedup S = T_S / T_P (dimensionless)", "Speedup vs. p", True, False),
    ("efficiency_vs_p.png", "efficiency", "Efficiency E = S / p (dimensionless)", "Efficiency vs. p", False, False),
    ("overhead_vs_p.png", "overhead", "Total overhead T_o = p*T_P - T_S (s)", "Total overhead vs. p", False, False),
]


def main():
    m = pd.read_csv(os.path.join(ROOT, "results", "metrics.csv"))
    for fn, col, yl, t, ideal, log in SPECS:
        fig, ax = plt.subplots(figsize=(6, 4.2))
        _lines(ax, m, col, yl, t, ideal, log)
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, fn), dpi=150)
        plt.close(fig)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
    for ax, (fn, col, yl, t, ideal, log) in zip(axes.ravel(), SPECS):
        _lines(ax, m, col, yl, t, ideal, log)
    fig.suptitle("Parallel prime counting - performance dashboard", fontsize=14)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "dashboard.png"), dpi=150)
    plt.close(fig)
    print("Figures saved to", FIG)


if __name__ == "__main__":
    main()
