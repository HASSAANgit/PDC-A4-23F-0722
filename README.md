# PDC Assignment 4 - Parallel Prime Counting

Roll number: 23F-0722

Option 2: Count primes up to n. Serial NumPy sieve and parallel segmented sieve using multiprocessing.

## Machine specifications (benchmark environment)
These measurements were collected in a Debian execution environment, not on the student’s VMware installation.
```text
Model name:                              INTEL(R) XEON(R) PLATINUM 8573C
CPU(s):                                  5
Core(s) per socket:                      5
Socket(s):                               1
Thread(s) per core:                      1
Mem:           5.8Gi       1.2Gi       4.7Gi        12Ki        66Mi       4.6Gi
Linux-6.18.57-x86_64-with-glibc2.41
cpu.max: 400000 100000
memory.max: 4294967296
```

## Installation and execution
```bash
python -m pip install -r requirements.txt
python src/main.py
```

## Results
```text

=== Performance metrics (median times) ===
        n  p    T_S    T_P  speedup  efficiency   cost  overhead  serial_fraction
  1000000  1 0.0010 0.0115   0.0885      0.0885 0.0115    0.0105              NaN
  1000000  2 0.0010 0.0164   0.0622      0.0311 0.0328    0.0317          31.1788
  1000000  4 0.0010 0.0172   0.0592      0.0148 0.0688    0.0678          22.1880
  1000000  8 0.0010 0.0271   0.0376      0.0047 0.2165    0.2154          30.2338
 10000000  1 0.0183 0.0219   0.8365      0.8365 0.0219    0.0036              NaN
 10000000  2 0.0183 0.0187   0.9807      0.4904 0.0374    0.0190           1.0393
 10000000  4 0.0183 0.0300   0.6106      0.1527 0.1200    0.1017           1.8502
 10000000  8 0.0183 0.0372   0.4922      0.0615 0.2978    0.2794           2.1789
100000000  1 0.2262 0.3211   0.7044      0.7044 0.3211    0.0949              NaN
100000000  2 0.2262 0.1715   1.3191      0.6595 0.3429    0.1168           0.5162
100000000  4 0.2262 0.1073   2.1072      0.5268 0.4293    0.2032           0.2994
100000000  8 0.2262 0.1003   2.2539      0.2817 0.8028    0.5766           0.3642

=== Bonus: problem size to maintain E >= 0.6 as p doubles ===
  p=2: E=0.66 >= 0.6 already at n=1e+08
  p=4: E=0.53 < 0.6; estimated n needed ~ 1.35e+08 (1.3x current)
  p=8: E=0.28 < 0.6; estimated n needed ~ 3.82e+08 (3.8x current)
```

## Figures
![dashboard](figures/dashboard.png)
![efficiency_vs_p](figures/efficiency_vs_p.png)
![exec_time_vs_p](figures/exec_time_vs_p.png)
![overhead_vs_p](figures/overhead_vs_p.png)
![speedup_vs_p](figures/speedup_vs_p.png)

## Analysis
The workload counts primes up to n using an odd-only sieve. The serial version allocates a Boolean array for odd candidates and crosses out multiples of each prime up to the square root of n. The parallel version uses segmented sieving: each process receives independent ranges of odd candidates, constructs a local sieve, and returns its count. The parent adds the counts and includes the prime 2. The known counts for the three input sizes were checked on every run. Each timing includes the complete function call, including pool creation and shutdown for the parallel version. The median of five repetitions reduces sensitivity to occasional scheduling delays.

The highest observed speedup was 2.254 for n=100000000 and p=8. At the largest input the measurements were p=1: S=0.704, E=0.704, p=2: S=1.319, E=0.660, p=4: S=2.107, E=0.527, p=8: S=2.254, E=0.282. At the smallest input efficiency ranged from 0.005 to 0.088. The ideal speedup assumes that the work divides evenly and has no communication or synchronization cost. In practice the parent creates processes, serializes task arguments, schedules independent segments, collects results and performs a final reduction. Workers also recompute the small base primes. Those costs are particularly important when the optimized serial sieve already completes quickly.

As the input grows, useful work can amortize process startup and task dispatch, but shared cache and memory bandwidth can limit scalability. The segmented algorithm also differs from the full-array serial sieve in its memory access pattern, so speedup reflects both algorithmic and hardware effects. Increasing p does not guarantee faster execution: workers can compete for CPU time, memory and cache, especially under a CPU quota or when workers outnumber available cores. Efficiency is speedup divided by p, and total overhead is the aggregate processor time minus serial execution time. The Amdahl fraction is an effective estimate, not a direct measurement of inherently serial instructions. Values above one can result when parallel overhead makes execution slower than serial. The efficiency threshold extrapolation assumes approximately linear serial work and fixed overhead at the largest measured size; it is an illustrative estimate, not a validated prediction. The plots therefore describe strong scaling on the measured environment and should not be generalized to every machine.
