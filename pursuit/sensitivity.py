import argparse
import dataclasses
import os

from .config import Config
from .exp1 import PREY_KINDS, run_grid
from .reference import TABLE1
from .report import summarise
from . import store

VARIANTS = {
    "baseline": {},
    "diag_both": {"diag_rule": "both"},
    "count_halfplane": {"heading_count": "halfplane"},
    "edge_on_wall": {"edge_rule": "on_wall"},
    "heading_tie_first": {"heading_tie": "first"},
    "heading_any": {"heading_in_bounds": False},
    "eq6": {"uniformity_mode": "eq6"},
    "eq7": {"uniformity_mode": "eq7"},
    "smart_unoccupied": {"smart_blocked": "unoccupied"},
    "smart_tie_random": {"smart_blocked": "tie_random"},
    "smart_tie_fewer": {"smart_blocked": "tie_fewer_predators"},
    "expanse_l1": {"expanse_norm": "l1"},
    "std_sample": {"std_ddof": 1},
    "hull_outside": {"degenerate_edge": False},
    "step_best_legal": {"illegal_step": "best_legal"},
    "vel_random": {"init_velocity": "random"},
    "r_axis": {"r_mode": "axis"},
    "tie_last": {"gbest_tie": "last"},
    "noise_r2": {"noise_radius": 2},
    "pbest_inherit": {"pbest_inherit": True},
}


def build_config(name):
    overrides = {}
    for part in name.split("+"):
        overrides.update(VARIANTS[part])
    return dataclasses.replace(Config(), **overrides)


def table(results, predators, prey_kinds):
    cols = [(n, p) for n in predators for p in prey_kinds]
    head = "| Variant | " + " | ".join(f"{n} / {p}" for n, p in cols) + " |"
    sep = "|---|" + "---|" * len(cols)
    lines = [head, sep]
    paper = [f"{TABLE1[n][p][0]:.1f} ({TABLE1[n][p][1]:.1f})" for n, p in cols]
    lines.append("| **paper** | " + " | ".join(paper) + " |")
    for name, summary in results.items():
        cells = []
        for key in cols:
            s = summary.get(key)
            cells.append("-" if not s else f"{s['mean']:.1f} ({s['std']:.1f}) {s['captures']}/{s['runs']}")
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=list(VARIANTS))
    ap.add_argument("--predators", type=int, nargs="+", default=[4, 8])
    ap.add_argument("--prey", nargs="+", default=list(PREY_KINDS), choices=PREY_KINDS)
    ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    args = ap.parse_args()

    out_dir = os.path.join("results", args.tag)
    results = {}
    for name in args.variants:
        path = os.path.join(out_dir, f"{name}.csv")
        print(f"variant {name}", flush=True)
        run_grid(args.predators, args.prey, range(1, args.runs + 1), build_config(name),
                 args.workers, path, progress=False)
        results[name] = summarise(load(path))
    md = ("Cells: mean moves (std) captures/runs.\n\n" + table(results, args.predators, args.prey) + "\n")
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(md)


if __name__ == "__main__":
    main()
