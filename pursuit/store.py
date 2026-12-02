import csv
import gzip
import os

RUNS_PATH = os.path.join("results", "runs.csv")
TRACE_DIR = os.path.join("results", "traces")
FIELDS = ("experiment", "variant", "n_predators", "prey", "seed", "captured", "steps", "seconds",
          "noise_deadlock", "noise_swarm", "evals", "evals_eq7")
EVENT_FIELDS = ("n_predators", "prey", "seed", "step", "order", "robot", "kind", "x_from", "y_from", "x_to", "y_to")
STEP_FIELDS = ("n_predators", "prey", "seed", "step", "evals", "evals_eq7", "noise_deadlock", "swarm_noise",
               "team_eq6_zero")


def read_all(path=RUNS_PATH):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def save(experiment, variant, rows, path=RUNS_PATH):
    new = [dict(zip(FIELDS, (experiment, variant) + tuple(r))) for r in rows]
    replaced = {(r["experiment"], r["variant"], str(r["n_predators"]), r["prey"]) for r in new}
    kept = [r for r in read_all(path)
            if (r["experiment"], r["variant"], r["n_predators"], r["prey"]) not in replaced]
    merged = kept + [{k: str(v) for k, v in r.items()} for r in new]
    merged.sort(key=lambda r: (r["experiment"], r["variant"], int(r["n_predators"]), r["prey"], int(r["seed"])))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(merged)
    os.replace(tmp, path)


def load(experiment, variant, path=RUNS_PATH):
    data = {}
    for row in read_all(path):
        if row["experiment"] == experiment and row["variant"] == variant:
            key = (int(row["n_predators"]), row["prey"])
            data.setdefault(key, []).append((int(row["seed"]), int(row["captured"]), int(row["steps"])))
    return data


def trace_paths(experiment, variant, directory=TRACE_DIR):
    base = os.path.join(directory, f"{experiment}__{variant}")
    return base + "__events.csv.gz", base + "__steps.csv.gz"


def save_trace(experiment, variant, events, steps, directory=TRACE_DIR):
    os.makedirs(directory, exist_ok=True)
    ev_path, st_path = trace_paths(experiment, variant, directory)
    for path, fields, rows in ((ev_path, EVENT_FIELDS, events), (st_path, STEP_FIELDS, steps)):
        with gzip.open(path, "wt", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(fields)
            writer.writerows(rows)
