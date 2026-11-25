# Replication of CCPSO-R, Experiment 1: results and analysis

**Replicated paper:** L. Sun, C. Lyu, Y. Shi, *Cooperative coevolution of real predator robots and virtual robots in the pursuit domain*, arXiv:1901.07865v2 (Applied Soft Computing). The algorithm, the problem setup and the published numbers belong to the authors. This report is an independent re-implementation written from the paper, done as a course project, to compare our results with theirs.

**Scope:** Experiment 1 only (CCPSO-R alone, 30×30 world). Experiment 2, the comparison with MAPS, is not part of this report because the MAPS paper was not available to implement it.

---

## 1. What was replicated

The paper treats the pursuit problem as an optimisation problem. Each of `Ns` predators owns a subpopulation of 20 individuals. Individual 1 is the real robot. The other 19 are virtual robots that explore a 5×5 neighbourhood of the real robot with particle swarm optimisation, and the real robot moves one step toward the best virtual position found. A fitness function with four terms (collision avoidance, closure by the convex hull, swarm expanse, uniformity around the prey) scores a complete team. The prey is captured when every in-map orthogonal neighbour of the prey is occupied by a predator.

### Paper versus replication

| Item | Paper | Replication | Status |
|---|---|---|---|
| Algorithm | CCPSO-R | CCPSO-R | Kept |
| World | 30×30, bounded, 8-direction moves | Same | Kept |
| Capture | All available orthogonal neighbours occupied | Same | Kept |
| Swarm sizes | 4, 8, 12, 16, 24 | Same | Kept |
| Prey types | Still, random, linear, linear smart | Same, with our own reading of the rules the article leaves open | Kept, partly adapted |
| Test cases | 100 per configuration, seeds 1..100, max 1000 steps | 100 per configuration, seeds 1..100, max 1000 steps | Kept |
| Initial layout | Prey at the centre, predators uniformly at random | Same, but our random generator differs, so the same seed gives a different layout | Adapted |
| Parameters | Np=20, Dmin=1, w=1, c1=c2=2, Tv=9, prey moves 90% of the time, deadlock after 5 still iterations, swarm-converged after 10 | Same | Kept |
| Metrics | Number of captures, mean and std of moves | Same (std is the sample std over captured runs) | Kept |
| Language and hardware | Not reported | Python 3.12, standard library for the algorithm, 8 worker processes | n/a |

Where the article is silent we made explicit, documented choices. There are 24 such decisions in the decision log (`article-data/tasks.md`), each marked as taken from the paper, inferred from it, or assumed. The most consequential assumptions are listed in section 5.

---

## 2. Results

All 2000 episodes (5 swarm sizes × 4 prey types × 100 seeds) captured the prey, so the number of captures is **100/100 in every configuration**, as in the paper. The longest episode needed 429 steps, well below the 1000-step limit.

### Average number of moves to capture (ours / paper, z-score of the difference)

| Predators | Still | Random | Linear | Linear smart |
|---|---|---|---|---|
| 4 | 27.78 / 30.45 (−1.0) | 59.01 / 49.84 (+1.6) | 36.39 / 46.90 (−2.7) | 59.11 / 204.06 (−7.1) |
| 8 | 17.30 / 22.22 (−3.2) | 34.56 / 33.78 (+0.2) | 27.30 / 42.24 (−3.1) | 57.09 / 121.82 (−5.2) |
| 12 | 16.36 / 20.47 (−3.0) | 23.30 / 24.52 (−0.7) | 21.51 / 30.19 (−3.1) | 48.88 / 76.78 (−3.2) |
| 16 | 13.19 / 17.36 (−3.9) | 21.95 / 18.36 (+2.1) | 21.48 / 25.62 (−1.6) | 41.44 / 49.85 (−1.3) |
| 24 | 12.74 / 15.06 (−1.7) | 15.90 / 14.06 (+2.2) | 17.66 / 19.67 (−0.8) | 33.00 / 35.40 (−0.6) |

The z-score is `(ours − paper) / sqrt(s_ours²/100 + s_paper²/100)`. It is only a descriptive yardstick: the distributions are right-skewed (see the box plots), so it should not be read as a formal test.

### Standard deviation of moves (ours / paper)

| Predators | Still | Random | Linear | Linear smart |
|---|---|---|---|---|
| 4 | 19.65 / 19.94 | 43.73 / 36.87 | 21.52 / 31.89 | 44.84 / 198.93 |
| 8 | 7.17 / 13.38 | 22.44 / 23.04 | 14.65 / 46.58 | 54.87 / 111.92 |
| 12 | 8.00 / 11.36 | 12.09 / 13.41 | 12.54 / 24.94 | 46.76 / 72.84 |
| 16 | 4.38 / 9.65 | 12.53 / 11.28 | 12.46 / 23.56 | 39.07 / 50.05 |
| 24 | 8.41 / 10.69 | 5.94 / 6.15 | 9.17 / 21.88 | 26.28 / 32.59 |

### Figures

![Average moves to capture: replication against the paper, per prey type](figures/exp1_compare.png)

*Average moves against swarm size, log scale. Blue is the replication with 95% confidence intervals (1.96 standard errors), orange is the paper.*

![Distribution of moves to capture](figures/exp1_boxplot.png)

*Replication of the article's Fig. 10: box plots of the 100 runs per configuration.*

The tables for the median moves, and the same comparison with percentage differences, are in `results/exp1_comparison.md`. Every run is in `results/exp1_runs.csv`.

---

## 3. Where the results agree with the paper

- **Reliability:** 100% capture for all four prey types and all five swarm sizes, with no change to the algorithm between scenarios. This is the paper's main claim and it reproduces.
- **Scalability:** the average moves decrease as predators are added, for every prey type. All four of our curves are monotone, as in the paper.
- **Random prey:** the replication matches the paper at 4, 8 and 12 predators (z between −0.7 and +1.6) and stays within about 20% at 16 and 24.
- **Largest swarms:** with 24 predators every prey type is within about 15% of the paper, and the linear and linear smart means are within 0.8 standard errors.
- **Linear smart is the hardest prey** at every swarm size, as in the paper.
- **Counts:** 9 of 20 mean values are within two standard errors of the published ones.

## 4. Where the results diverge

- **Direction of the differences:** in 11 of the 20 cells the difference exceeds two standard errors, and in 9 of those 11 our predators are *faster* than the published ones. The two exceptions are random prey at 16 and 24 predators.
- **Linear smart prey with few predators is the largest gap:** 59 against 204 moves at 4 predators (z = −7.1), 57 against 122 at 8 predators (z = −5.2). The paper's linear smart prey is much harder to catch when few predators chase it. The paper's standard deviations for these cells (199 and 112) are also far larger than ours (45 and 55), which fits a distribution with a much longer tail. The paper's box plot (Fig. 10) shows outliers up to about 920 steps, while our longest run for this prey was 429 steps.
- **Still and linear prey:** ours are 15% to 35% faster in most cells at 8 to 16 predators.
- **Standard deviations** are lower than the paper's in 18 of the 20 cells, and much lower for the linear prey (for example 14.65 against 46.58 at 8 predators). This again points to shorter tails in our runs.
- **Difficulty ranking:** the paper states that prey difficulty goes still < random < linear < linear smart "in general", although its own Table 1 has exceptions. In our results, linear is easier than random at 4, 8, 12 and 16 predators (barely at 16: 21.48 against 21.95). In the paper, linear is easier than random only at 4 predators, and at 24 predators random is easier than still. The extremes at most sizes (still easiest, linear smart hardest) hold in both.
- **Spread does not shrink monotonically** for the linear smart prey in our data (44.8, 54.9, 46.8, 39.1, 26.3), unlike the paper's.

---

## 5. What may explain the differences: sensitivity analysis

The main results use choices fixed in advance. To find out which unspecified details matter, we changed one decision at a time and re-ran 4 and 8 predators on all prey types (and all swarm sizes for linear smart). These runs were **not** used to tune the baseline. Full details are in the decision log and in `results/sens_*/`.

![Linear smart prey, 4 predators: effect of each change](figures/sens_linear_smart_4.png)

*Average moves for the linear smart prey with 4 predators, one bar per variant. The orange line is the paper (204), the dark line is our baseline (59).*

![Linear smart prey across swarm sizes](figures/sens_linear_smart_sizes.png)

*Linear smart prey, all swarm sizes, for the paper, our baseline and the two variants that moved the result the most.*

| Decision (article is silent or ambiguous) | Finding |
|---|---|
| **When the linear prey recomputes its heading** (only when the cell ahead is off the map, instead of on every step spent on a map edge) | The largest effect. Linear smart goes from 59 to 216 at 4 predators, and across all five swarm sizes it gives 216, 99, 74, 50, 42 against the paper's 204, 122, 77, 50, 35. It makes the plain linear prey twice too slow at 4 predators (94 against 47) and 4 of 100 smart-prey runs then do not capture. A likely contributor, not a full explanation. |
| How the linear prey counts predators to choose a heading (half-plane instead of a 45° sector) | Raises linear smart from 59 to 97 at 4 predators. |
| What the smart prey does when blocked (any unoccupied neighbour, ignoring the diagonal rule) | Raises linear smart from 59 to 88 at 4 predators. Tie-breaking alone barely matters. |
| Diagonal moves blocked when *both* orthogonal cells are occupied (instead of either) | Makes the linear and linear smart prey much easier (tested at 4 and 8 predators), the wrong direction. Fig. 12 of the paper also supports "either". |
| Norm used in the swarm expanse (L1 instead of L2) | Up to about 40% change, for example 4 predators with still prey: 17.2 against 27.8 (paper 30.4). |
| What the real robot does when its step toward the best position is illegal (take the best legal step instead of staying) | Up to about 50% easier, in every cell tested (4 and 8 predators, all prey). |
| When Eq. 7 replaces Eq. 6 for uniformity | 4 predators with still prey: 27.8 (our rule), 34.2 (Eq. 6 only), 61.1 (Eq. 7 only), paper 30.4. |
| Tie-breaking for the global best | Still prey at 4 predators: 17.9 against 27.8. |
| Initial velocity, `r1, r2` per axis, size of the random noise, inheriting personal bests, degenerate convex hull, sample versus population std | Each changes results by about 25% or less, mostly much less. |

### Follow-up: why the 4-predator linear smart prey was so much easier

The main results above were produced before this check. Looking at where the prey is captured showed an artefact in our own prey. With 4 predators, 4 to 6 of the prey's 8 heading sectors are empty, and our tie-break took the first empty one in a fixed order (N, NE, E, ...). The prey headed north in 70 of 100 runs and was steered into a corner, mostly the top-right one: **63 of 100 captures were in a corner** (47 in the top-right alone), where only 2 predators are needed. Choosing among the empty sectors at random removes the bias (22 corner captures, spread over the four corners) and moves the 4-predator results much closer to the paper:

| Moves, 4 predators | Baseline (first in order) | Random tie-break | Paper |
|---|---|---|---|
| Linear | 36.4 (21.5) | 43.1 (37.3) | 46.9 (31.9) |
| Linear smart | 59.1 (44.8) | 163.0 (173.4) | 204.1 (198.9) |

Across swarm sizes the random tie-break gives 163, 86, 59, 42, 30 for the linear smart prey (paper 204, 122, 77, 50, 35). One of 100 runs with 4 predators was not captured within 1000 steps. The first-in-order rule was an arbitrary assumption of ours, not something the article states, so this is a defect in our assumption rather than a finding about the paper. The main tables in section 2 still use the original rule. Details: `results/sens_tie/` and the Q5 row of the decision log.

Reading of the analysis:

1. **No single change reproduces all the hard-prey columns.** Apart from the tie-break just described, the best-matching variant for the linear smart prey misses on the linear prey at 4 predators.
2. **The largest gaps come from the prey, not from the predator algorithm.** Every predator-side variant, tested alone, leaves the 4-predator linear smart result between 42 and 68 moves, against 204 in the paper.
3. **Several unspecified details change results by 20% to 50%,** so differences of that size between a replication and the paper should not be read as errors in either.
4. With 100 seeds, a mean with a standard deviation of 40 has a standard error of about 4, so differences under roughly 10% in the sensitivity tables are within noise.

---

## 6. Limitations

- **Different random streams.** The same seeds do not give the same initial layouts as the authors had. The comparison is therefore between two samples of 100 layouts, not between identical scenarios.
- **Assumed rules.** Many details were not specified (24 logged decisions). The ones that matter most for the comparison are the linear prey's heading rules and the smart prey's behaviour when blocked.
- **No access to the authors' code or run logs,** so we cannot tell whether the gap in the linear smart prey comes from the prey, from the algorithm, or from a metric difference such as how a move is counted.
- **Distribution shape.** The distributions of moves are long-tailed. Means and standard deviations, the only statistics the paper reports, are sensitive to a few very long runs, so a handful of episodes can explain much of a difference.
- **Experiment 2 not replicated.** Nothing in this report supports or contradicts the paper's comparison with MAPS.

## 7. Conclusions the replication supports

- The paper's central claim that CCPSO-R captures reliably in this setting **reproduces**: 2000 of 2000 episodes ended in a capture, across all prey types and swarm sizes.
- The scalability trend **reproduces**: more predators means fewer moves for every prey type.
- Quantitatively the replication is **close for random prey and for large swarms, and faster than the paper for the other prey types**, with the biggest divergence for the linear smart prey chased by few predators.
- The divergences are consistent with the paper under-specifying how the linear and smart prey behave. The sensitivity analysis shows that these details alone can change difficulty by a factor of two to four.
- We cannot claim, from these data, that the paper's numbers are wrong or that ours are more accurate.

---

## 8. Reproducing this report

Python 3.12.5. The algorithm uses only the standard library. Plots use matplotlib 3.9.3 and the tests use pytest 8.3.5.

```
python -m pytest
python -m pursuit.exp1 --out results/exp1_runs.csv
python -m pursuit.report results/exp1_runs.csv --out-dir results
python -m pursuit.figures
python -m pursuit.sensitivity --variants baseline edge_on_wall --predators 4 8 12 16 24 --prey linear_smart --tag my_check
```

The full run of 2000 episodes took about 17 minutes of summed CPU time, spread over 8 worker processes. Parameters are in `pursuit/config.py`; each variant in the sensitivity analysis is a named set of overrides in `pursuit/sensitivity.py`.
