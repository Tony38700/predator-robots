import csv
import os

RUNS_PATH = os.path.join("results", "runs.csv")
FIELDS = ("experiment", "variant", "n_predators", "prey", "seed", "captured", "steps", "seconds")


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
