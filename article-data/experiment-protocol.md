# Experiment protocol: what stays fixed in every run

Every run that goes into the comparison with the paper uses exactly the setup of the first experiment (the baseline). A run differs from the baseline only in the unspecified rules it changes (the questions in `questions.md`). The plots compare runs only when they share this protocol.

## Fixed setup (the same in every run)

| Item | Value | Source |
|---|---|---|
| Board | 30 x 30 | paper, Experiment 1 |
| Prey types | still, random, linear, linear smart (all four) | paper |
| Swarm sizes | 4, 8, 12, 16, 24 predators (all five) | paper |
| Cells per run | 4 prey types x 5 swarm sizes = 20 | paper |
| Seeds | 1 to 100 per cell (100 episodes per cell, 2000 per run) | paper (100 runs) |
| Stop | capture, or 1000 steps | paper |
| Prey moves | with probability 0.9 per step, prey first, then predators in order | paper |
| Population | Np = 20 per subpopulation (1 real, 19 virtual) | paper |
| PSO | w = 1, c1 = c2 = 2, Dmin = 1, Tv = 9 | paper |
| Deadlock / converged swarm | more than 5 / more than 10 still iterations | paper |
| Real robot vicinity | 5 x 5 (radius 2) | paper |
| Capture | every in-map orthogonal neighbour of the prey occupied | paper |
| Step counted | one move of the whole team (Q18) | assumed |
| Storage | `results/runs.csv`, same parallel runner | |

## The unspecified rules (the only things that may change)

The baseline value is in `pursuit/config.py` (`Config()` defaults). A variation changes one of these, or a combination of them, and nothing else.

| Config field | Question | Baseline value | Alternatives already tried |
|---|---|---|---|
| `diag_rule` | Q1 | `either` | `both` |
| `heading_count` | Q5 | `sector` | `halfplane` |
| `heading_tie` | Q5 | `random` | `first` |
| `degenerate_edge` | Q7 | `True` | `False` (hull_outside) |
| `expanse_norm` | Q8 | `l2` | `l1` |
| `std_ddof` | Q9 | `0` | `1` |
| `uniformity_mode` | Q10 | `switch` | `eq6`, `eq7` |
| `init_velocity` | Q14 | `zero` | `random` |
| `r_mode` | Q15 | `scalar` | `axis` |
| `illegal_step` | Q16 | `stay` | `best_legal` |
| `noise_radius` | Q17 | `1` | `2` |
| `gbest_tie` | Q20 | `real` | `last` |
| `edge_rule` | Q21 | `on_edge` | `on_wall` |
| `heading_in_bounds` | Q22 | `True` | `False` |
| `pbest_inherit` | Q23 | `False` | `True` |
| `smart_blocked` | Q24 | `min_angle` | `unoccupied`, `tie_random`, `tie_fewer_predators` |

## How to run one variation

```
python -m pursuit.sensitivity --variants <name> --predators 4 8 12 16 24 --prey still random linear linear_smart --runs 100 --experiment sensitivity
```

Rules for storing and plotting:
- Results go to `results/runs.csv` under experiment `sensitivity` and the variant name. Saving a variant replaces its earlier rows, so a rerun overwrites the old partial one.
- Combined variants use `+` in the name (for example `smart_unoccupied+count_halfplane`).
- The baseline is `exp1` / `baseline`. It is not a variation: it is the reference with every unspecified rule at its default, and the one every variation is judged against.
- A variation enters the plots only when it has all 20 cells with 100 seeds. Runs with more seeds are cut to seeds 1 to 100 by the notebook.
- Do not change any fixed parameter to bring a variation closer to the paper.
