"""How large a rise in safe success H2's analysis can detect with a given number of paired episodes.

H2 (paper/hypotheses.md) runs the same seeds with force feedback off and on, and is met on a task when the 95%
bootstrap interval of the mean paired difference lies above zero. This simulates that analysis over a grid of off
and on rates and of the correlation between the two outcomes of one seed. It prints the probability of detection,
and the smallest rise that is detected four times in five. No simulator, no GPU.

Usage: .venv/bin/python scripts/power.py [--episodes 30 100] [--experiments 4000]
"""

import argparse

import numpy as np

N_BOOT, ALPHA = 2000, 0.05  # as solarbench.eval.stats.bootstrap_ci
OFF = (0.0, 0.05, 0.10)  # H1 expects at most 10% safe success without force
RISES = (0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40)  # 0.0 shows how often the analysis sees a rise that is not there
CORRELATIONS = (0.0, 0.25, 0.5)  # between a seed's outcome with force off and with force on


def power(n: int, off: float, on: float, rho: float, experiments: int, seed: int = 0) -> float:
    """The share of simulated experiments of ``n`` paired episodes in which the interval lies above zero."""
    rng = np.random.default_rng(seed)
    both = off * on + rho * np.sqrt(off * (1 - off) * on * (1 - on))
    both = min(max(both, 0.0, off + on - 1), off, on)
    gained, lost = on - both, off - both  # a seed that succeeds only with force on, only with force off
    counts = rng.multinomial(n, [gained, lost, 1 - gained - lost], size=experiments)
    plus, minus = counts[:, :1], counts[:, 1:2]
    # resample each experiment's n differences N_BOOT times: how many +1 and how many -1 each resample holds
    up = rng.binomial(n, plus / n, size=(experiments, N_BOOT))
    down = rng.binomial(n - up, minus / np.maximum(n - plus, 1))
    # bootstrap_ci takes the sorted resampled means at index ALPHA/2 * N_BOOT as the lower bound; that mean is above
    # zero exactly when no more than that many resamples are at or below zero
    return float(((up <= down).sum(axis=1) <= int(ALPHA / 2 * N_BOOT)).mean())


def smallest_rise(n: int, off: float, rho: float, experiments: int, target: float = 0.8) -> float:
    """The smallest rise, to one percentage point, detected with probability ``target`` (bisection)."""
    lo, hi = 0, round((1 - off) * 100)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if power(n, off, off + mid / 100, rho, experiments) >= target else (mid, hi)
    return hi / 100


def main() -> None:
    parser = argparse.ArgumentParser(description="What H2's analysis can detect with n paired episodes.")
    parser.add_argument("--episodes", type=int, nargs="+", default=[30, 100])
    parser.add_argument("--experiments", type=int, default=4000, help="simulated experiments per cell")
    args = parser.parse_args()
    for n in args.episodes:
        print(f"\n{n} paired episodes: probability that H2's interval lies above zero")
        print("  off rate  correlation  " + "".join(f"  +{rise:.2f}" for rise in RISES) + "   smallest rise at 80%")
        for off in OFF:
            for rho in CORRELATIONS if off else CORRELATIONS[:1]:  # nothing succeeds, nothing to correlate
                cells = "".join(f"  {power(n, off, off + rise, rho, args.experiments):5.0%}" for rise in RISES)
                print(f"  {off:8.2f}  {rho:11.2f}  {cells}   +{smallest_rise(n, off, rho, args.experiments):.2f}")
    print(f"\n{args.experiments} experiments per cell, so a probability is good to about "
          f"{1.96 * 0.5 / args.experiments ** 0.5:.0%}. One task and one model; H2 asks for both tasks.")


if __name__ == "__main__":
    main()
