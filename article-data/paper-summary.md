# CCPSO-R paper summary

**Paper:** Sun, Lyu, Shi. *Cooperative coevolution of real predator robots and virtual robots in the pursuit domain.* arXiv:1901.07865v2 (preprint accepted by Applied Soft Computing).
**Source for this file:** the PDF, the `-text.txt` copy, and the screenshots of every figure and table (`figure-1.png` … `figure-13.png`, `table-1.png` … `table-3.png`) in this folder. All were read. Section 10 below digests every figure and table, so the images don't need to be opened again for routine questions.
**Purpose:** course replication project. The goal is to reproduce the experiments and compare results, not to extend the paper.

---

## 1. Problem being studied

The **pursuit domain** (predator-prey problem) is a classic testbed for multi-agent coordination. A team of predators has to catch a prey on a grid.

The paper's version of the problem:

| Aspect | Choice in the paper |
|---|---|
| World | **Bounded** grid, not toroidal. The authors argue that a torus allows tricks that don't work in a real, infinite world (Fig. 1). |
| Moves | **Diagonal game**: 8 directions plus (presumably) staying still. Korf's terminology. |
| Collisions | No two robots may share a cell. When a robot moves diagonally, **orthogonal obstacles** are taken into account (Fig. 2) **[FIG]**. |
| Capture | The prey is captured when **every available orthogonal neighbour of the prey is occupied by a predator** (Fig. 3). This is harder than the common "a predator steps onto the prey's cell" definition. |
| Turn order | The prey moves first. Then predators move **one by one in a fixed order** (index 1..Ns). |
| Information | Everyone sees every robot's position. There is **no explicit communication**, so coordination is implicit. |
| Prey speed | The prey moves only 90% of the time, so predators are faster on average. |

## 2. The idea

The authors treat pursuit as an **optimization problem**. There are no hand-written pursuit rules. Instead a fitness function scores how good a configuration of the whole predator team is, and the predators follow it greedily, one step at a time. It is an **online** algorithm with no training phase.

**Cooperative coevolution:** there are `Ns` subpopulations, one per predator. Each has `Np` individuals (20 in the experiments).
- **Individual 1 of each subpopulation = the real robot.** These are the actual predators.
- **Individuals 2..Np = virtual robots.** They sample the neighbourhood of "their" real robot and act as its action space.
- A candidate position is scored by building a full team (the other real robots plus the candidate in the slot of robot i) and applying the fitness function. This is the standard cooperative-coevolution evaluation.
- Real robots are treated as part of the changing environment by the other subpopulations. There is no central controller.

## 3. Fitness function (minimized, lower is better)

For individual `j` of subpopulation `i`, with the team made of the other real robots plus the candidate:

```
f_ij = f_repel * ( f_closure + f_expanse + f_uniformity )                    (2)
```

| Term | Definition | Intent |
|---|---|---|
| `f_repel` (3) | `exp(-2·(NND − Dmin))` if `NND < Dmin`, else `1`. `NND` is the nearest distance from the candidate to the **real** predators of the *other* subpopulations. `Dmin = 1`. | Collision avoidance. It is a multiplicative penalty. |
| `f_closure` (4) | `inconv(p_prey, conv(team))`: **0** if the prey is strictly inside the convex hull of the team, **0.5** if it is on the hull boundary, **1** otherwise. | The prey should be encircled. |
| `f_expanse` (5) | `(1/Ns) · ( Σ_{k≠i} |p_k − p_prey| + |p_candidate − p_prey| )`, i.e. the mean distance from the team to the prey. The norm is not stated (**ambiguous**: L1 or L2). | Predators should stay close to the prey. |
| `f_uniformity` (6) | Split the world into 4 bins by a horizontal and a vertical line through the prey. `std([N11, N12, N21, N22])` over the predator counts per bin. A predator exactly on a split line counts **½ in each of the two adjacent bins**. | Predators should spread evenly around the prey. |
| `f_uniformity` (7), alternative | A 3×3 split (Fig. 6b) **[FIG]**. `std([N12,N21,N23,N32]) + std([N11,N13,N31,N33])`, the axial plus the diagonal uniformity. | Fixes a **deadlock** that Eq. 6 causes. In the deadlock all predators stop forever in a configuration that Eq. 6 scores as perfect but that is not a capture (Fig. 6a). The text says (7) replaces (6) "in such situations" and **never says exactly when**. |

## 4. Algorithm (Algorithm 1, per time step, after the prey moves)

Subpopulations are processed **in index order**. Robot `i` sees the already-updated positions of robots `< i` and the old positions of robots `> i`.

For each subpopulation `i`:
1. **Re-evaluate** the whole subpopulation, because other robots moved. Personal bests are **not inherited** (reset). The global best is recomputed.
2. For each virtual robot `j ≥ 2`, run one **PSO step** and evaluate its fitness:
   ```
   v = nnd( w·v + c1·r1·(pbest − p) + c2·r2·(gbest − p) )               (8, 9)
   p = nbn( p + v , p_real )                                           (10)
   ```
   - `nnd(·)` snaps the velocity to the nearest of the **8 unit directions** (by angle). Every robot therefore moves **one cell at a time**, so no path planning is needed.
   - `nbn(·)` **clamps** the position back into the **constrained vicinity** of the real robot, to the nearest boundary cell. The vicinity is "the minimum square that can accommodate the specified number of virtual robots" (Fig. 8) **[FIG]**.
   - `w = 1`, `c1 = c2 = 2`. These are Shi & Eberhart's recommended values. `r1, r2 ~ U(0,1)`.
3. **Diversity maintenance:** a newly generated individual replaces its parent only if it is **not worse** (greedy acceptance).
4. If the number of **unique** virtual positions in the subpopulation `< Tv` (`Tv = 9`), **re-initialise the virtual robots** around the real robot and re-evaluate them.
5. **Move the real robot** one step toward the subpopulation's global best:
   ```
   v_real = nnd( gbest − p_real );  p_real = p_real + v_real             (13, 14)
   ```
6. Evaluate the real robot's fitness together with the other real robots.
7. If the real robot has become the subpopulation's global best, **re-initialise the virtual robots**.
8. Else, if the real robot has **not moved for more than 5 iterations** while not being the global best (a deadlock), **add random noise** to its position and re-evaluate.

After all subpopulations have moved, if the **whole swarm has been still for more than 10 iterations** and the prey is not captured (a local optimum), **add random noise to all real robots** and re-evaluate.

The loop stops when the prey is captured or at the time limit (1000 steps).

## 5. Prey types (generality test)

| Prey | Behaviour |
|---|---|
| **Still** | Never moves. |
| **Random** | Moves to a uniformly random next position. |
| **Linear** | Picks, at the start, the direction (out of 8) with the **fewest predators**. It then moves in a straight line. It only recomputes the direction when it is on a map edge. If a predator blocks it, it **waits**. |
| **Linear smart** | Like linear, but when blocked it steps to the unoccupied neighbour **closest in angle** to its current direction, then resumes the original direction. |

The authors' expected difficulty ranking is still < random < linear < linear smart.

## 6. Experimental protocol

**Experiment 1: reliability and scalability (30×30 world)**
- Predator swarm sizes: **4, 8, 12, 16, 24**.
- The prey starts at the **centre** of the world. Predators start at random, non-overlapping positions.
- **100 test cases**, random seeds **1..100**. **Max 1000 time steps.**
- Metrics: **number of captures**, **average number of moves** to capture, **standard deviation** of the moves.
- Parameters: `Np = 20`, `Dmin = 1`, `w = 1`, `c1 = c2 = 2`, `Tv = 9`, prey moves 90% of the time, deadlock threshold 5 iterations, swarm-converged threshold 10 iterations.

**Experiment 2: comparison with MAPS (Undeger & Polat, 2010)**
- MAPS is a dynamic path planning and task allocation algorithm. It assigns the prey's possible escape directions to predators by enumerating the `(n−1)!` assignments.
- Same setup as Experiment 1, except for the swarm sizes (**4 and 8** only), the grid sizes (**30×30 and 150×150**) and the capture rule.
- **Capture is redefined** as "a predator occupies the prey's cell", which is MAPS's definition. For CCPSO-R the authors argue that when the prey is adjacent to a predator and they share common neighbours (Fig. 13) **[FIG]**, the prey is effectively captured, because predators move after the prey. The exact detection rule is **under-specified**.
- Both algorithms run in the **same scenarios** (same initial predator and prey positions).
- A **t-test at the 5% significance level** compares them (the test variant is not stated).
- The authors rewrote MAPS in MATLAB from the original C++ code, which Dr. Undeger shared with them. **That code is not available to us.**

## 7. Reference results to compare against

### Table 1: Experiment 1, 30×30 world, 100 cases (clean extraction)

Captures were **100/100 in every cell.**

| Predators | Metric | Still | Random | Linear | Linear smart |
|---|---|---|---|---|---|
| 4 | Avg moves | 30.450 | 49.840 | 46.900 | 204.060 |
| 4 | Std | 19.943 | 36.867 | 31.886 | 198.927 |
| 8 | Avg moves | 22.220 | 33.780 | 42.240 | 121.820 |
| 8 | Std | 13.384 | 23.039 | 46.583 | 111.922 |
| 12 | Avg moves | 20.470 | 24.520 | 30.190 | 76.780 |
| 12 | Std | 11.364 | 13.414 | 24.943 | 72.839 |
| 16 | Avg moves | 17.360 | 18.360 | 25.620 | 49.850 |
| 16 | Std | 9.648 | 11.277 | 23.560 | 50.048 |
| 24 | Avg moves | 15.060 | 14.060 | 19.670 | 35.400 |
| 24 | Std | 10.688 | 6.151 | 21.879 | 32.588 |

**The published numbers do not follow the paper's own ranking in a few cells.** Examples:
- With 4 predators, linear (46.9) is *easier* than random (49.84).
- With 24 predators, still (15.06) is *harder* than random (14.06).

The ranking is only a general trend. Don't treat a violation as a bug in the replication.

### Table 2: CCPSO-R vs MAPS, average moves (100 cases)

Verified against the screenshot `table-2.png`. In the paper, the better value of each MAPS/CCPSO-R pair is bold. Columns are the number of predators (4 or 8).

| World | Prey | Algorithm | Avg 4 | Avg 8 | Std 4 | Std 8 |
|---|---|---|---|---|---|---|
| 30×30 | Still | MAPS | 7.09 | 4.87 | 3.777 | 2.751 |
| 30×30 | Still | CCPSO-R | **6.5** | **4.66** | **2.819** | **2.271** |
| 30×30 | Random | MAPS | 9.01 | 6.78 | 6.973 | 5.868 |
| 30×30 | Random | CCPSO-R | **8.3** | **6.04** | **3.335** | **2.828** |
| 30×30 | Linear | MAPS | 17.89 | 10.55 | **6.977** | 8.184 |
| 30×30 | Linear | CCPSO-R | **16.9** | **7.71** | 8.487 | **5.695** |
| 30×30 | Linear smart | MAPS | 17.84 | 10.55 | **7.102** | 8.211 |
| 30×30 | Linear smart | CCPSO-R | **16.92** | **7.75** | 8.474 | **5.723** |
| 150×150 | Still | MAPS | 36.6 | 26.16 | 18.229 | 14.633 |
| 150×150 | Still | CCPSO-R | **33.37** | **23.07** | **13.9** | **10.992** |
| 150×150 | Random | MAPS | 38.62 | 28.55 | 18.968 | 16.516 |
| 150×150 | Random | CCPSO-R | **35.84** | **26.07** | **13.654** | **11.401** |
| 150×150 | Linear | MAPS | 99.33 | 64.29 | 44.576 | 37.918 |
| 150×150 | Linear | CCPSO-R | **82.75** | **41.32** | **30.274** | **29.684** |
| 150×150 | Linear smart | MAPS | 99.19 | 64.37 | 44.849 | 37.814 |
| 150×150 | Linear smart | CCPSO-R | **82.84** | **41.44** | **30.192** | **29.798** |

Two things stand out. First, MAPS has a lower std than CCPSO-R in 2 of the 30×30 cells (linear and linear smart, 4 predators). Second, in 30×30 with 4 predators the mean-moves gap between the two algorithms is small (under 1 move for still and random prey), which fits the non-significant p-values in Table 3.

### Table 3: t-test p-values, CCPSO-R vs MAPS (5% level)

| Predators | Prey | 30×30 p | Sig. | 150×150 p | Sig. |
|---|---|---|---|---|---|
| 4 | Still | 0.013848 | Yes | 0.0062804 | Yes |
| 4 | Random | 0.13224 | No | 0.02533 | Yes |
| 4 | Linear | 0.10273 | No | 7.3641e-05 | Yes |
| 4 | Linear smart | 0.11762 | No | 9.8947e-05 | Yes |
| 8 | Still | 0.13084 | No | 0.0017754 | Yes |
| 8 | Random | 0.11016 | No | 0.027238 | Yes |
| 8 | Linear | 0.00018443 | Yes | 1.3396e-11 | Yes |
| 8 | Linear smart | 0.00020334 | Yes | 1.1589e-11 | Yes |

CCPSO-R is significantly better in **11 of 16** scenarios. The wins concentrate where there are more predators, smarter prey and bigger worlds.

## 8. What the paper concludes

- CCPSO-R captures reliably (100%) for all four prey types and all swarm sizes. It needs no changes between scenarios.
- More predators means fewer moves and a smaller spread, so it is scalable and stable.
- Under MAPS's easier capture definition, CCPSO-R still does as well as MAPS or better, especially in big worlds with many predators.
- MAPS is faster to compute, but its `(n−1)!` enumeration limits it to small swarms. CCPSO-R scales better in the number of predators. The authors give no runtime numbers.
- Self-declared limitations: the fixed predator order, sequential rather than synchronous moves, and the embedded loop over virtual robots, which could be parallelised.

## 9. Things the paper does NOT say (see `tasks.md`, section "Open questions")

Programming language and hardware, runtime, the initial velocity, the noise magnitude, whether a diagonal move is blocked by one or by both adjacent orthogonal obstacles, the exact moment Eq. 7 replaces Eq. 6, the t-test variant, what exactly a "move" counts, and the full MAPS algorithm. All of these are decisions we will have to make and document. The figures settled two earlier doubts: the vicinity is 5×5 (Fig. 8) and the 3×3 bin boundaries of Eq. 7 (Fig. 6b).

---

## 10. Digest of every figure and table

Each entry says what the image shows and what it settles for the implementation.

### Fig. 1: toroidal-world trick (`figure-1.png`)
- **(a)** A 5×5 grid. The prey (red star) has an arrow pointing north. Three predators (blue squares) are around it: one west, one east and one south-west, plus one at the bottom edge. The prey is about to escape north.
- **(b)** The same state with the predators' moves drawn as arrows. Lighter squares show the new positions. The predator at the bottom moves *down*, off the bottom edge, and re-enters from the top because the world wraps around. That lets it land on the cell north of the prey.
- **Why it matters:** it justifies the **bounded** world. In a real, infinite world the predator could not do that. Nothing to implement; it is a motivation figure.

### Fig. 2: orthogonal obstacles (`figure-2.png`)
- A 5×5 grid with a robot at the centre, labelled "current position" for both a predator and a prey. **Four grey cells**, the orthogonal neighbours (N, S, E, W), are marked as "orthogonal obstacles". Four arrows point to the **diagonal** neighbours (NE, NW, SE, SW).
- **Meaning:** an occupied orthogonal cell interferes with the diagonal moves next to it. This is the "no corner cutting" rule. The figure shows all four orthogonals blocked at once, so it does **not** say whether *one* blocked orthogonal cell is enough to forbid a diagonal move, or *both* adjacent ones are needed. **Still open (Q1).** The usual reading is "either one blocks".

### Fig. 3: capture examples (`figure-3.png`)
Three 5×5 grids, all with 4 predators in the paper's caption, but note what is actually shown:
- **(a)** Prey in the open, in the middle. All **4** orthogonal neighbours are occupied. Captured.
- **(b)** Prey on the **left edge**. Only **3** orthogonal neighbours exist (N, E, S) and all 3 are occupied. A fourth predator is elsewhere and does not matter. Captured.
- **(c)** Prey in the **bottom-left corner**. Only **2** orthogonal neighbours exist (N, E), both occupied. Captured.
- **Settles Q2:** off-map neighbours are simply not counted, so a corner prey needs 2 predators and an edge prey needs 3.

### Fig. 4: convex hull (`figure-4.png`)
Illustration taken from a geometry textbook: (a) a non-convex region around a point cloud, (b) a convex region (an ellipse) around it, (c) the **convex hull**, the tightest convex polygon around the points. Only a definition aid for Eq. 4.

### Fig. 5: uniformity bins, Eq. 6 (`figure-5.png`)
- **(a)** The map is divided by one **horizontal** and one **vertical** dashed line, both passing **through the prey's cell centre**. The four quadrants are labelled `N11` (top-left), `N12` (top-right), `N21` (bottom-left), `N22` (bottom-right).
- **(b)** Example: the prey with 4 predators on its 4 orthogonal neighbours, so every predator sits **on a dashed line**. Each predator is split ½ and ½ between the two adjacent quadrants, so every quadrant gets 1, i.e. `N11 = N12 = N21 = N22 = 1` and the std is 0.
- **Settles:** the quadrants are defined by lines through the prey's cell; an on-line predator counts 0.5 in each of two bins.

### Fig. 6: the deadlock and the 3×3 split, Eq. 7 (`figure-6.png`)
- **(a)** The deadlock state: the prey in the middle of a 5×5 view; two predators on the diagonal neighbours above it (up-left and up-right), and two predators **stacked directly below** the prey (both on the vertical split line). Under Eq. 6 this configuration scores 0 (a "perfect" uniformity): the two upper predators give 1 each to the top bins, and the two lower ones, on the vertical line, give ½ + ½ each to the bottom bins, so all four bins hold 1. But the prey is clearly **not** captured, and the predators stay frozen.
- **(b)** The alternative **3×3 split**. The dashed lines are drawn along the **edges of the prey's cell** (not through its centre). This gives nine regions: `N11 N12 N13 / N21 [prey] N23 / N31 N32 N33`. The centre region is the prey's own cell and is not counted. `N12, N21, N23, N32` are the four "axial" regions (the full row or column strips above, left of, right of and below the prey) and `N11, N13, N31, N33` are the four "diagonal" corner regions.
- **Settles:** the bin boundaries for Eq. 7. Because the lines fall between cells, no predator is ever on a boundary, so no ½ counting is needed in this variant. Applying Eq. 7 to (a): axial counts `[0,0,0,2]` and diagonal counts `[1,1,0,0]`, so both stds are nonzero and the deadlock state is no longer scored as perfect. **Still open:** exactly when Eq. 7 is used instead of Eq. 6 (always? only in some states?). The paper only says "in such situations".

### Fig. 7: fitness evaluation of one candidate (`figure-7.png`)
A diagram. Columns are subpopulations 1 … `Ns`; rows are individuals 1 … `Np`. A blue box (row 1) is the **real predator**; green stars (rows 2 … `Np`) are **virtual robots**. A red polyline connects the **real robot of every subpopulation except `i`** to the **virtual robot `j` of subpopulation `i`**. That connected set is the complete team that is scored by Eq. 2.
**Settles:** the candidate is evaluated *in place of* the real robot `i`; all other slots hold their current real robots.

### Fig. 8: vicinity and `nbn` (`figure-8.png`)
- A grid with the real robot (blue square) at the centre of a **dashed square**. The dashed square is **5×5 cells**. Blue dots mark the **16 boundary cells** of that square (the ring), which are the "boundary neighbours" `p_b`.
- A green virtual robot sits outside the square, up and to the right. A dashed green line runs from it toward the real robot and ends at the **circled boundary cell** (the top-right corner of the ring). That circled cell is `nbn(p, p_real)`: the out-of-range virtual robot is pulled back to the **nearest boundary cell** of the vicinity.
- **Settles Q12:** the vicinity is a **5×5 square** centred on the real robot (19 virtual robots fit in the 24 non-centre cells; a 3×3 would hold only 8). The `Tv = 9` threshold is a separate parameter, the "number of grids of a 3×3 vicinity".
- Not shown: the behaviour near the map edge.

### Fig. 9: priority scheduler (`figure-9.png`)
Same diagram as Fig. 7, with a pink "Priority Scheduler" arrow on top pointing from subpopulation 1 toward `Ns`. It says: subpopulation 1 has the highest priority and moves first, `Ns` last. Priority = subpopulation index.

### Fig. 10: box plot of moves (`figure-10.png`)
Twenty boxes, one per (swarm size, prey) pair, for swarm sizes 4, 8, 12, 16, 24 and prey still, random, linear, linear_smart. Y axis: moves to capture, 0 to 900+. What to check:
- The dominant box is **4 predators / linear_smart**: median about 150, interquartile range roughly 55 to 260, whiskers up to ~540, and outliers up to about **920** (just under the 1000-step cap).
- Its neighbour, 8 / linear_smart, has median about 80 and outliers to about 500.
- All other boxes are small (medians mostly below 50), with a handful of outliers up to about 180 (24 / linear) and 350 (12 / linear_smart).
- Spread shrinks as predators are added.
- The distributions are **right-skewed with long tails**, which is why the mean is above the median and the std is large. Compare medians and quartiles too, not only means.

### Fig. 11: bar graph of the means (`figure-11.png`)
Grouped bars of Table 1's average moves: prey type on the X axis (still, random, linear, linear_smart), one bar per swarm size (4 blue, 8 orange, 12 yellow, 16 purple, 24 green). Reads: linear_smart with 4 predators is about 204, and every group falls as predators are added. A pure re-plot of Table 1, so no new data.

### Fig. 12: one pursuit episode (`figure-12.png`)
Nine snapshots of a 30×30 map against the **linear smart** prey, with the time step printed in the corner: **0, 6, 10, 11, 12, 16, 17, 35, 40**. Red star = prey, blue squares = real predators, green dots = virtual robots.
- At step 0 there are about 6 predators scattered, each with a ~5×5 cloud of green virtual dots. The prey starts at the centre.
- Steps 6–16: the prey runs south-east in a straight line; at step 10–11 a predator blocks it, so it sidesteps south (11) and then continues in its heading (12). At 16 it reaches the **bottom edge**.
- Step 17: the prey picks a new heading (north).
- Step 35: the prey is captured, with the team clustered around it. Step 40: the swarm **converges** into a tight cluster around the capture position.
- **Takeaways:** the virtual-robot clouds follow the real robots around; the team funnels in from a spread-out start; the episode is consistent with the prey rules in Section 5. Useful as a **visual sanity check** for our own plots.

### Fig. 13: capture under the MAPS definition (`figure-13.png`)
Three 5×5 examples with one predator (blue) and the prey (red). Grey cells are **"common neighbours"**: cells that are adjacent to both predator and prey. Arrows show prey moves "causing capture".
- **Example 1:** the predator is diagonally adjacent (down-left of the prey). The common neighbours are the cell **west** and the cell **south** of the prey. If the prey moves to either one (or stays), the predator can step onto it.
- **Example 2:** the predator is directly west of the prey. The common neighbours are **north** and **south** of the prey.
- **Example 3:** the predator is directly south of the prey. The common neighbours are **west** and **east**.
- **Meaning:** whenever a predator is adjacent (8-neighbourhood) to the prey after the prey's turn, the prey is captured if it stays or moves into a common neighbour, because the predator moves next and can take the prey's new cell. At most 2 common neighbours exist.
- **Reading for implementation (Q3):** the simplest faithful implementation is "a predator steps onto the prey's cell, using the normal legal-move rules". The sizes of the averages in Table 2 (about 6.5 moves for 4 predators on 30×30) are consistent with that.

### Table 1: main results (`table-1.png`)
Matches the Table 1 transcription in Section 7 exactly. Captures are 100 in every one of the 20 cells.

### Table 2: CCPSO-R vs MAPS (`table-2.png`)
Now fully verified and transcribed in Section 7, including the bold = better marks. The paper bolds the lower value of each pair.

### Table 3: t-test (`table-3.png`)
Matches the Table 3 transcription in Section 7. There are 16 scenarios, and 11 are significant at 5%. All 8 of the 150×150 scenarios are significant. In 30×30, only 4-predator/still, 8-predator/linear and 8-predator/linear-smart are.
