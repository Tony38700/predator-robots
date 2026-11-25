# Replication of CCPSO-R, Experiment 1: results and analysis

**Replicated paper:** L. Sun, C. Lyu, Y. Shi, *Cooperative coevolution of real predator robots and virtual robots in the pursuit domain*, arXiv:1901.07865v2 (Applied Soft Computing). The algorithm, the problem setup and the published numbers belong to the authors. This report is an independent re-implementation written from the paper, done as a course project, to compare our results with theirs.

**Scope:** Experiment 1 only (CCPSO-R alone, 30×30 world). Experiment 2, the comparison with MAPS, is not part of this report because the MAPS paper was not available to implement it.

**Version note:** this is the second version of the results ("v2"). The first version used an arbitrary tie-break in the prey's heading rule that steered the prey into a corner. It was found during the investigation described in section 5 and replaced by random tie-breaking. The first version is archived in `results/v1/`.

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

Where the article is silent we made explicit, documented choices. There are 24 such decisions in the decision log (`article-data/tasks.md`), each marked as taken from the paper, inferred from it, or assumed. Section 5 shows which of them matter.

---

## 2. Results

1999 of the 2000 episodes (5 swarm sizes × 4 prey types × 100 seeds) captured the prey. The single failure is one seed with 4 predators and the linear smart prey, which was not captured within 1000 steps. The paper reports 100/100 in every configuration. Among captured runs the longest needed 846 steps (4 predators, linear smart prey).

### Average number of moves to capture (ours / paper, z-score of the difference)

| Predators | Still | Random | Linear | Linear smart |
|---|---|---|---|---|
| 4 | 27.78 / 30.45 (−1.0) | 59.01 / 49.84 (+1.6) | 43.07 / 46.90 (−0.8) | 163.01 / 204.06 (−1.6) |
| 8 | 17.30 / 22.22 (−3.2) | 34.56 / 33.78 (+0.2) | 25.55 / 42.24 (−3.4) | 86.06 / 121.82 (−2.5) |
| 12 | 16.36 / 20.47 (−3.0) | 23.30 / 24.52 (−0.7) | 19.84 / 30.19 (−3.9) | 58.85 / 76.78 (−2.0) |
| 16 | 13.19 / 17.36 (−3.9) | 21.95 / 18.36 (+2.1) | 20.36 / 25.62 (−2.0) | 42.41 / 49.85 (−1.2) |
| 24 | 12.74 / 15.06 (−1.7) | 15.90 / 14.06 (+2.2) | 17.40 / 19.67 (−0.9) | 30.32 / 35.40 (−1.3) |

The z-score is `(ours − paper) / sqrt(s_ours²/100 + s_paper²/100)`. It is only a descriptive yardstick: the distributions are right-skewed (see the box plots), so it should not be read as a formal test.

### Standard deviation of moves (ours / paper)

| Predators | Still | Random | Linear | Linear smart |
|---|---|---|---|---|
| 4 | 19.65 / 19.94 | 43.73 / 36.87 | 37.33 / 31.89 | 173.42 / 198.93 |
| 8 | 7.17 / 13.38 | 22.44 / 23.04 | 15.96 / 46.58 | 85.63 / 111.92 |
| 12 | 8.00 / 11.36 | 12.09 / 13.41 | 9.75 / 24.94 | 50.74 / 72.84 |
| 16 | 4.38 / 9.65 | 12.53 / 11.28 | 12.21 / 23.56 | 37.76 / 50.05 |
| 24 | 8.41 / 10.69 | 5.94 / 6.15 | 10.18 / 21.88 | 20.90 / 32.59 |

### Figures

![Average moves to capture: replication against the paper, per prey type](figures/exp1_compare.png)

*Average moves against swarm size, log scale. Blue is the replication with 95% confidence intervals (1.96 standard errors), orange is the paper.*

![Distribution of moves to capture](figures/exp1_boxplot.png)

*Replication of the article's Fig. 10: box plots of the 100 runs per configuration.*

The same comparison with percentage differences and median moves is in `results/exp1_comparison.md`. Every run of every experiment is in `results/runs.csv` (columns experiment, variant, n_predators, prey, seed, captured, steps, seconds); the figures are drawn by `analysis.ipynb`.

---

## 3. Where the results agree with the paper

- **Reliability:** capture in 1999 of 2000 episodes, with no change to the algorithm between scenarios. This is the paper's main claim and it essentially reproduces; the one timeout is noted above.
- **Scalability:** the average moves decrease as predators are added for every prey type. The curves for still, random and linear smart are monotone, as in the paper. The linear prey is monotone except for a negligible bump (19.8 moves at 12 predators, 20.4 at 16).
- **4 predators:** all four prey types are within two standard errors of the paper (z between −1.6 and +1.6), including the linear smart prey (163 against 204 moves).
- **Random prey:** matches at 4, 8 and 12 predators and is within about 20% at 16 and 24.
- **Largest swarms:** with 24 predators every prey type is within about 15% of the paper, three of the four within two standard errors.
- **Long tails:** the linear smart prey with 4 predators shows the heavy tail of the paper's Fig. 10: our longest captured run is 846 steps (the paper's plot shows outliers up to about 920) and 24 of the 99 captured runs need more than 200 steps.
- **Linear smart is the hardest prey** at every swarm size, as in the paper.
- **Counts:** 11 of 20 mean values are within two standard errors of the published ones.

## 4. Where the results diverge

- **Direction of the differences:** in 9 of the 20 cells the difference exceeds two standard errors, and in 7 of those 9 our predators are *faster*. The two exceptions are random prey at 16 and 24 predators, where ours are about 20% and 13% slower.
- **The differences concentrate at 8 and 12 predators** for the still, linear and linear smart prey, where ours need 20% to 40% fewer moves (for example linear: 25.6 against 42.2 moves at 8 predators, z = −3.4).
- **Standard deviations** are lower than the paper's in 17 of the 20 cells, markedly so for the linear prey at 8 or more predators (for example 16.0 against 46.6 at 8 predators). The paper's linear prey has longer tails there. The three cells where ours is higher are 4 predators with random and linear prey and 16 predators with random prey.
- **Failures:** one 4-predator linear smart run hits the 1000-step cap. The paper reports none, so its own tails are probably shorter than ours at the very top end for that cell.
- **Difficulty ranking:** the paper states that prey difficulty goes still < random < linear < linear smart "in general", although its own Table 1 has exceptions. In our results, linear is easier than random at 4, 8, 12 and 16 predators (barely at 16: 20.4 against 21.9). In the paper, linear is easier than random only at 4 predators, and at 24 predators random is easier than still. Linear smart is the hardest in both.
- **Spread:** the standard deviation of the linear smart prey falls with the swarm size in the paper (199, 112, 73, 50, 33) and in ours (173, 86, 51, 38, 21).

---

## 5. What changed since the first version, and what may explain the remaining differences

### The tie-break artefact (first version)

The first version produced much easier smart and linear prey than the paper (linear smart with 4 predators: 59 moves against 204). The cause was an arbitrary choice of ours: the prey heads for the direction with the fewest predators, and when several directions tie it took the first one in a fixed order (N, NE, E, ...). With 4 predators, 4 to 6 of the 8 sectors are empty, so the prey headed north in 70 of 100 runs and was steered into a corner, mostly the top-right one: **63 of 100 captures were in a corner** (47 in the top-right alone), where only 2 predators are needed. Breaking ties at random removes the bias (22 corner captures, spread over the four corners; 47 captures in the open field). The article does not specify the tie-break, so this is a defect in our assumption, not a finding about the paper.

| Linear smart, moves | 4 predators | 8 | 12 | 16 | 24 |
|---|---|---|---|---|---|
| First version (first in order) | 59.1 | 57.1 | 48.9 | 41.4 | 33.0 |
| This version (random tie-break) | 163.0 | 86.1 | 58.9 | 42.4 | 30.3 |
| Paper | 204.1 | 121.8 | 76.8 | 49.9 | 35.4 |

Still and random prey are unaffected. The first version had 9 of 20 cells within two standard errors, this one has 11.

### Sensitivity analysis

To find out which other unspecified details matter, we changed one decision at a time and re-ran 4 and 8 predators on all prey types (and all swarm sizes for linear smart), all against the new baseline. These runs were **not** used to tune the baseline. Details are in the decision log and in `results/sens_*/`.

![Linear smart prey, 4 predators: effect of each change](figures/sens_linear_smart_4.png)

*Average moves for the linear smart prey with 4 predators, one bar per variant. The orange line is the paper (204), the dark line is our baseline (163).*

![Linear smart prey across swarm sizes](figures/sens_linear_smart_sizes.png)

*Linear smart prey, all swarm sizes: the paper, our baseline, and two variants that moved the result.*

| Decision (article is silent or ambiguous) | Finding against the baseline |
|---|---|
| **What the real robot does when its step toward the best position is illegal** (take the best legal step instead of staying) | The largest remaining effect. Everything becomes much easier: linear smart with 4 predators 49 against 163, with 8 predators 30 against 86; random prey with 4 predators 33 against 59. |
| **Diagonal moves blocked when *both* orthogonal cells are occupied** (instead of either) | Linear and linear smart become much easier (4 predators, smart: 56 against 163). The paper's Fig. 12 also supports the "either" rule we use. |
| **Prey may choose a heading that points off the map** | Easier (4 predators, smart: 84 against 163; 8 predators: 34 against 86). |
| **What the smart prey does when blocked** (any unoccupied neighbour, ignoring the diagonal rule) | Harder: 243 against 163 at 4 predators (with 9 of 100 runs not captured), 145 against 86 at 8, 59 against 30 at 24. Overshoots the paper at 16 and 24 predators. Tie-breaking alone changes little (170 and 181 against 163 at 4 predators). |
| **Norm used in the swarm expanse** (L1 instead of L2) | Mixed: still prey with 4 predators 17.2 against 27.8 (paper 30.4), linear smart with 4 predators 198 against 163 (paper 204). |
| **When Eq. 7 replaces Eq. 6 for uniformity** | Still prey with 4 predators: 27.8 (our rule), 34.2 (Eq. 6 only), 61.1 (Eq. 7 only), paper 30.4. Small effect on the other prey. |
| **Tie-breaking for the global best** (highest index instead of the real robot) | Still prey with 4 predators 17.9 against 27.8, little elsewhere. |
| **Heading counted over a half-plane, heading recomputed only when the wall is ahead** | Linear smart with 4 predators 189 and 198 against 163, within about 1.4 standard errors of the baseline, so not clearly different. Together they give 252 and 6 of 100 runs not captured. |
| Initial velocity, `r1, r2` per axis, sample versus population std | Up to about 35% in single cells (random prey with 4 predators: 40.6, 38.2, 44.5 against 59.0). |
| Size of the random noise, inheriting personal bests, degenerate convex hull | Within about 12%. |

Reading of the analysis:

1. **The tie-break was by far the largest artefact,** and after fixing it every prey type is within two standard errors of the paper with 4 predators.
2. **The first version suggested that the "wall ahead" heading rule was the main prey-side factor.** With the corner bias gone, that rule changes results by about 25% or less and is not clearly different from the baseline. The earlier conclusion was an interaction with the bias and has been withdrawn.
3. **The remaining gap (20 to 40% faster at 8 and 12 predators) is not removed by any single variant.** Variants that make the prey harder bring 8 and 12 predators closer but overshoot at other sizes (the unoccupied-neighbour rule), and variants that change the predators mostly make everything easier.
4. **Several unspecified details change results by 20% to over 70%,** so differences of that size between a replication and the paper should not be read as errors in either.
5. With 100 seeds a mean with a standard deviation of 40 has a standard error of about 4, and for the linear smart prey with 4 predators it is about 17, so differences under roughly 10% (about 30% there) are within noise.

---

## 6. Limitations

- **Different random streams.** The same seeds do not give the same initial layouts as the authors had. The comparison is therefore between two samples of 100 layouts, not between identical scenarios.
- **Assumed rules.** Many details were not specified (24 logged decisions). The ones that matter most for the comparison are the prey's heading rules, the smart prey's behaviour when blocked, and what a predator does when its intended step is illegal.
- **A flaw found and corrected after the fact.** The first version's tie-break was a hidden bias. We found it only because the result looked implausible. Other biases of the same kind could remain in rules we have not examined.
- **No access to the authors' code or run logs,** so we cannot tell exactly where the remaining gap comes from.
- **Distribution shape.** The distributions of moves are long-tailed. Means and standard deviations, the only statistics the paper reports, are sensitive to a few very long runs, so a handful of episodes can explain much of a difference.
- **Experiment 2 not replicated.** Nothing in this report supports or contradicts the paper's comparison with MAPS.

## 7. Conclusions the replication supports

- The paper's central claim that CCPSO-R captures reliably in this setting **reproduces**: 1999 of 2000 episodes ended in a capture, across all prey types and swarm sizes.
- The scalability trend **reproduces**: more predators means fewer moves for every prey type, and the long-tailed behaviour of the linear smart prey with few predators reproduces too.
- Quantitatively the replication is **within two standard errors of the paper in 11 of 20 cells** and in all four prey types with 4 predators. Where it differs it is mostly faster than the paper (7 of 9 cells), with the largest differences at 8 and 12 predators.
- Replication detail matters: an unspecified tie-break in the prey changed the 4-predator linear smart result by a factor of almost three. This supports the view that the article under-specifies the prey.
- We cannot claim, from these data, that the paper's numbers are wrong or that ours are more accurate.

---

## 8. Reproducing this report

Python 3.12.5. The algorithm uses only the standard library. Plots use matplotlib 3.9.3 and the tests use pytest 8.3.5.

```
python -m pytest
python -m pursuit.exp1
python -m pursuit.report
python -m pursuit.sensitivity --variants baseline edge_on_wall --predators 4 8 12 16 24 --prey linear_smart
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```

The full run of 2000 episodes took about 16 minutes of summed CPU time, 135 seconds of wall time on 8 worker processes. Parameters are in `pursuit/config.py`; each variant in the sensitivity analysis is a named set of overrides in `pursuit/sensitivity.py`, and `heading_tie_first` reproduces the first version's prey.
