import argparse
import statistics as st

from . import store
from .reference import TABLE1

PREY_KINDS = ("still", "random", "linear", "linear_smart")
PREY_LABEL = {"still": "Still", "random": "Random", "linear": "Linear", "linear_smart": "Linear smart"}


def summarise(data):
    out = {}
    for key, rows in data.items():
        steps = [s for _, c, s in rows if c]
        out[key] = {
            "runs": len(rows),
            "captures": sum(c for _, c, _ in rows),
            "mean": st.mean(steps) if steps else float("nan"),
            "std": st.stdev(steps) if len(steps) > 1 else float("nan"),
            "median": st.median(steps) if steps else float("nan"),
            "steps": steps,
        }
    return out


def comparison_markdown(summary):
    sizes = sorted({n for n, _ in summary})
    lines = ["# Experiment 1: published vs replicated results (30x30 world)", "",
             "Each cell: **ours** / paper (difference of the means in %). "
             "Captures are out of the number of runs.", ""]
    for metric, idx, title in (("mean", 0, "Average number of moves"), ("std", 1, "Standard deviation of moves")):
        lines += [f"## {title}", "", "| Predators | " + " | ".join(PREY_LABEL[p] for p in PREY_KINDS) + " |",
                  "|---|" + "---|" * len(PREY_KINDS)]
        for n in sizes:
            cells = []
            for p in PREY_KINDS:
                s = summary.get((n, p))
                if not s:
                    cells.append("-")
                    continue
                ref = TABLE1[n][p][idx]
                ours = s[metric]
                diff = (ours - ref) / ref * 100
                cells.append(f"**{ours:.2f}** / {ref:.2f} ({diff:+.0f}%)")
            lines.append(f"| {n} | " + " | ".join(cells) + " |")
        lines.append("")
    lines += ["## Number of captures (ours; the paper has 100/100 everywhere)", "",
              "| Predators | " + " | ".join(PREY_LABEL[p] for p in PREY_KINDS) + " |",
              "|---|" + "---|" * len(PREY_KINDS)]
    for n in sizes:
        cells = []
        for p in PREY_KINDS:
            s = summary.get((n, p))
            cells.append(f"{s['captures']}/{s['runs']}" if s else "-")
        lines.append(f"| {n} | " + " | ".join(cells) + " |")
    lines += ["", "## Median moves (ours; the paper does not report medians)", "",
              "| Predators | " + " | ".join(PREY_LABEL[p] for p in PREY_KINDS) + " |",
              "|---|" + "---|" * len(PREY_KINDS)]
    for n in sizes:
        cells = [f"{summary[(n, p)]['median']:.1f}" if (n, p) in summary else "-" for p in PREY_KINDS]
        lines.append(f"| {n} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--experiment", default="exp1")
    ap.add_argument("--variant", default="baseline")
    ap.add_argument("--out", default="results/exp1_comparison.md")
    args = ap.parse_args()
    summary = summarise(store.load(args.experiment, args.variant))
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(comparison_markdown(summary))
    print(f"written {args.out}")


if __name__ == "__main__":
    main()
