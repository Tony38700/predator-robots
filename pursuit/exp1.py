import argparse
import dataclasses
import os
import time
from multiprocessing import Pool

from .config import Config
from .episode import run_episode
from . import store

SWARM_SIZES = (4, 8, 12, 16, 24)
PREY_KINDS = ("still", "random", "linear", "linear_smart")


def _job(args):
    prey, n, seed, cfg = args
    t0 = time.perf_counter()
    res = run_episode(prey, n, seed, cfg)
    return (n, prey, seed, int(res.captured), res.steps, round(time.perf_counter() - t0, 3))


def run_grid(swarm_sizes, prey_kinds, seeds, cfg, workers, experiment, variant, progress=True):
    jobs = [(p, n, s, cfg) for n in swarm_sizes for p in prey_kinds for s in seeds]
    jobs.sort(key=lambda j: (-j[1], j[0] != "linear_smart", j[2]))
    t0 = time.perf_counter()
    rows = []
    with Pool(workers) as pool:
        for k, row in enumerate(pool.imap_unordered(_job, jobs, chunksize=1), 1):
            rows.append(row)
            if progress and (k % 100 == 0 or k == len(jobs)):
                print(f"  {k}/{len(jobs)} episodes, {time.perf_counter() - t0:.0f}s", flush=True)
    rows.sort(key=lambda r: (r[0], PREY_KINDS.index(r[1]), r[2]))
    store.save(experiment, variant, rows)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predators", type=int, nargs="+", default=list(SWARM_SIZES))
    ap.add_argument("--prey", nargs="+", default=list(PREY_KINDS), choices=PREY_KINDS)
    ap.add_argument("--runs", type=int, default=100, help="seeds 1..RUNS (paper: 100)")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--uniformity", default="switch", choices=("switch", "eq6", "eq7"))
    ap.add_argument("--variant", default="baseline")
    args = ap.parse_args()

    cfg = dataclasses.replace(Config(), uniformity_mode=args.uniformity)
    print(f"config: {cfg}")
    run_grid(args.predators, args.prey, range(1, args.runs + 1), cfg, args.workers, "exp1", args.variant)
    print(f"stored in {store.RUNS_PATH}")


if __name__ == "__main__":
    main()
