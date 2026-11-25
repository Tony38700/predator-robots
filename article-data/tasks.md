# Replication tasks: CCPSO-R in the pursuit domain

Reference: [paper-summary.md](paper-summary.md). Course requirements: [draft.txt](draft.txt) (Planning, then Implementation, then side-by-side comparison and analysis).

**Goal:** replicate the paper's experiments as faithfully as possible, show our results next to the published ones with the same metrics, and explain where and why they agree or differ. Results that differ from the paper are valid as long as the limitations are stated.

Legend: `[ ]` to do, `[x]` done, `[~]` deferred (Experiment 2 / MAPS, out of scope for now). **[DECISION]** means the paper is silent or ambiguous and we must pick and document a choice. **[FIG]** means the answer is in a figure that must be read by eye in the PDF.

---

## Phase 0: Planning (deliverable: planning material)

- [x] **0.1 Write the paper-vs-replication matrix** (it can live in the report). Columns: item, paper, ours, kept / adapted, effect on comparison. Rows:

| Item | Paper | Ours (initial plan) | Status |
|---|---|---|---|
| Metaheuristic | PSO-based cooperative coevolution (CCPSO-R) | same | kept |
| Baseline | MAPS (Undeger & Polat 2010), author-rewritten MATLAB from C++ | own re-implementation from the MAPS paper | **adapted**, the highest risk |
| Instances | Random scenarios, seeds 1..100, prey at the centre | seeds 1..100 in our language's RNG | **adapted**, identical seeds don't give identical layouts across languages |
| Worlds | 30×30 (Exp. 1 and 2), 150×150 (Exp. 2) | same | kept |
| Swarm sizes | 4, 8, 12, 16, 24 (Exp. 1); 4, 8 (Exp. 2) | same | kept |
| Prey types | still, random, linear, linear smart | same | kept (definitions need decisions, see Q-list) |
| Parameters | Np=20, Dmin=1, w=1, c1=c2=2, Tv=9, prey moves 90%, deadlock 5, converged 10 | same | kept |
| Stop criterion | capture or 1000 steps | same | kept |
| Runs | 100 per configuration | 100 per configuration (optionally more as an extra) | kept |
| Metrics | captures, mean moves, std moves; t-test p-value (Exp. 2) | same | kept |
| Language and hardware | not reported | team's choice | n/a |

- [~] **0.2 Obtain the MAPS paper** (Undeger & Polat, *Multi-agent real-time pursuit*, Auton. Agents Multi-Agent Syst. 21(1), 2010, doi:10.1007/s10458-009-9102-0). Without it Experiment 2 cannot be replicated. If it can't be obtained, say so and scope the replication to Experiment 1 (the course text allows a reduced scope: "o recorte"). **Deferred (Experiment 2 / MAPS out of scope).**
- [x] **0.3 Decide on the authors' public code** (`github.com/LijunSun90/pursuitCCPSOR`). Recommendation: implement from the paper first. Use their code, if at all, only to settle ambiguities, and **cite it and disclose that in the report**. Decide as a team and write the decision down. Decision: implemented from the paper alone; the authors' code was not used.
- [x] **0.4 Choose the stack.** Recommendation: Python with numpy, plus numba or a small C/C++ core for the hot loop. Hull and fitness evaluation are called `Ns × Np` times per step. See the cost estimate in 6.1.
- [x] **0.5 Read the figures** that carry rules. Done: every figure and table is digested in `paper-summary.md`, section 10. It settled Q2, Q10 (bin boundaries only), Q12 and gave a reading for Q3. Q1 is still open.
- [x] **0.6 Resolve the open questions below** (at least provisionally) before coding the affected module.

---

## Phase 1: Environment (grid world and prey)

- [x] **1.1 Bounded `W×H` grid**, coordinates integer, 8-connected moves.
- [x] **1.2 Move legality:** stay inside the map, never enter an occupied cell, handle diagonal moves with the orthogonal-obstacle rule **[DECISION Q1, FIG 2]**.
- [x] **1.3 Capture test (primary definition):** every available (in-map) orthogonal neighbour of the prey is occupied by a predator **[DECISION Q2]**. Provide it as a pure function with unit tests, including the prey on an edge and on a corner.
- [~] **1.4 Capture test (MAPS definition):** a predator occupies the prey's cell, with the CCPSO-R adaptation from Sect. 4.2.1 **[DECISION Q3, FIG 13]**. **Deferred (Experiment 2 / MAPS out of scope).**
- [x] **1.5 Turn loop:** the prey moves first (skips its turn 10% of the time). Predators then move in index order. Each predator's choice sees the already-updated positions of lower-index predators.
- [x] **1.6 Four prey classes** with unit tests:
  - still
  - random (**Q4**)
  - linear: initial direction = the one of 8 with the fewest predators (**Q5**), recomputed only on a map edge, waits when blocked
  - linear smart: when blocked, steps to the free neighbour with minimum angle to its heading, then resumes
- [x] **1.7 Scenario generator:** the prey at the centre, `N` predators placed uniformly at random on distinct free cells, seeded per test case (seeds 1..100). Store each scenario so MAPS and CCPSO-R can run on **identical** initial states, as in Exp. 2.
- [x] **1.8 Logging hook:** per-run record of the seed, captured (bool), steps, and optionally the trajectories (for sanity plots like Fig. 12).

## Phase 2: Fitness function (module by module)

Minimize `f = f_repel · (f_closure + f_expanse + f_uniformity)`.

- [x] **2.1 `f_repel`:** `NND` = minimum Euclidean distance from the candidate to the real predators of the **other** subpopulations. Return `exp(-2(NND − Dmin))` if `NND < Dmin`, else 1. `Dmin = 1`. Check whether the prey is included in `NND` **[DECISION Q6]**. Note that with `Dmin = 1` on an integer grid, the penalty only triggers on overlap (`NND = 0`).
- [x] **2.2 `f_closure`:** convex hull of the team positions (the other real robots plus the candidate). Return 0 inside, 0.5 on the boundary, 1 outside. Define the behaviour for degenerate hulls (fewer than 3 points, collinear points) **[DECISION Q7]**. Use exact integer arithmetic for the "on boundary" test.
- [x] **2.3 `f_expanse`:** mean distance from the team to the prey (Eq. 5) **[DECISION Q8: L1 vs L2]**.
- [x] **2.4 `f_uniformity`, Eq. 6:** 4 bins around the prey, with robots on a split line counted ½ in each adjacent bin, then the standard deviation of the 4 counts. Test with the Fig. 5b example, which must give `N11 = N12 = N21 = N22 = 1`. Choose the population or the sample std **[DECISION Q9]**.
- [x] **2.5 `f_uniformity`, Eq. 7:** the 3×3 bin variant (axial std plus diagonal std). The bins are along the edges of the prey's cell (Fig. 6b), so no half-counting is needed. Test with the Fig. 6a deadlock state: Eq. 6 must give 0, Eq. 7 must not. The switching rule is still **[DECISION Q10]**.
- [x] **2.6 Compose the fitness** and write unit tests with hand-computed cases: a perfect encirclement scores about 0 for closure and uniformity, a far-away team scores 1 for closure, and a team stacked on one side has a high uniformity std.
- [x] **2.7 Keep the fitness modular** (each term a separate function, weights not hard-coded) so ablations are possible.

## Phase 3: CCPSO-R algorithm

- [x] **3.1 Data structures:** `Ns` subpopulations, each with `Np = 20` individuals (position, velocity, personal best position and fitness) plus the subpopulation's global best. Individual index 0 is the real robot.
- [x] **3.2 `nnd(v)`:** snap a vector to the nearest of the 8 unit directions (Eq. 11) **[DECISION Q11 for `v = 0`]**.
- [x] **3.3 Vicinity and `nbn` (Eq. 12):** the constrained vicinity around the real robot, and clamping to the nearest boundary cell **[DECISION Q12, FIG 8]**. Also decide what to do with cells outside the map.
- [x] **3.4 Virtual-robot initialisation and re-initialisation** around the real robot, inside the vicinity **[DECISION Q13]**. Initial velocities **[DECISION Q14]**.
- [x] **3.5 PSO update for virtual robots** (Eqs. 8–10): `w = 1`, `c1 = c2 = 2`, fresh `r1, r2 ~ U(0,1)` each update (per robot, scalar vs per-dimension is another small choice, **Q15**).
- [x] **3.6 Greedy acceptance:** a new position replaces the old one only if its fitness is **not worse** (the first bullet of the diversity mechanism).
- [x] **3.7 Cooperative evaluation:** build the team (the other real robots plus the candidate in slot `i`) and score it. Respect the **priority order**: lower-index real robots have already moved this step.
- [x] **3.8 Per-step re-evaluation** (Algorithm 1, line 4): recompute fitness for the whole subpopulation, **reset** the personal bests (no inheritance) and recompute the global best.
- [x] **3.9 Real-robot update** (Eqs. 13–14): move one step toward the subpopulation's global best. Check that the target step is legal; the behaviour when it is illegal is not in the paper **[DECISION Q16]**.
- [x] **3.10 Diversity maintenance** (all four):
  - unique virtual positions `< Tv = 9` → re-initialise virtual robots
  - real robot becomes the global best → re-initialise virtual robots
  - real robot not the global best and still for more than 5 iterations → random noise on it **[DECISION Q17]**
  - whole swarm still for more than 10 iterations and not captured → random noise on all real robots
- [x] **3.11 Main loop** (Algorithm 1): per time step, one PSO iteration per subpopulation, in index order, then a capture test, up to 1000 steps. One "iteration" is taken to be one time step **[DECISION Q18]**.
- [x] **3.12 Sanity tests:**
  - 4 predators vs a still prey on a small map: it should capture.
  - No two robots ever share a cell, in any step of any run.
  - No robot ever leaves the map.
  - Determinism: the same seed gives the same trajectory.
- [x] **3.13 Deadlock check:** reproduce the Fig. 6a deadlock with Eq. 6 only, then confirm that Eq. 7 (or the diversity mechanisms) resolves it. This validates the fitness design.

## Phase 4: MAPS baseline (Experiment 2)

- [~] **4.1 Study the MAPS paper** and write a short spec: how the escape directions are computed, the dynamic path planning (A*-like?), the assignment step that enumerates `(n−1)!` permutations, tie-breaking, and the observation range. **Deferred (Experiment 2 / MAPS out of scope).**
- [~] **4.2 Implement MAPS** under the same environment rules (bounded grid, 8-connected, prey first, predators sequential, the same 90% prey speed). **Deferred (Experiment 2 / MAPS out of scope).**
- [~] **4.3 Validate against the paper's own MAPS numbers** (Table 2). If our MAPS is far from them, treat that as an implementation problem to investigate before comparing anything. **Deferred (Experiment 2 / MAPS out of scope).**
- [~] **4.4 Share scenarios:** run MAPS and CCPSO-R on the identical stored scenarios. **Deferred (Experiment 2 / MAPS out of scope).**

## Phase 5: Experiments

### Experiment 1 (30×30, primary capture definition)

- [x] **5.1 Run the grid:** swarm sizes {4, 8, 12, 16, 24} × prey {still, random, linear, linear smart} × seeds 1..100 = 2000 runs, max 1000 steps.
- [x] **5.2 Record** the number of captures, and the mean and std of moves over the captured runs. State how failed runs are treated (in the paper all runs captured).
- [x] **5.3 Produce** a table in the same layout as the paper's Table 1, a box plot (as Fig. 10) and a bar graph of the means (as Fig. 11).

### Experiment 2 (MAPS comparison)

- [~] **5.4 Run the grid:** worlds {30×30, 150×150} × swarm {4, 8} × prey (4 types) × seeds 1..100, for both MAPS and CCPSO-R, with the position-occupying capture definition. **Deferred (Experiment 2 / MAPS out of scope).**
- [~] **5.5 Produce** a table in the layout of Table 2 and the paired comparison. **Deferred (Experiment 2 / MAPS out of scope).**
- [~] **5.6 Statistics:** a t-test at the 5% level for each of the 16 scenarios **[DECISION Q19]**. Report the p-values next to the paper's Table 3 and count the scenarios where CCPSO-R is significantly better (the paper says 11 of 16). **Deferred (Experiment 2 / MAPS out of scope).**

### Reproducibility

- [x] **5.7 Fix and record** the seeds, library versions, language version and hardware. Put all configuration in one file.
- [x] **5.8 Report the runtime** per run (the paper gives none, so this is extra information, not a comparison point).

## Phase 6: Comparison and analysis (deliverable)

- [x] **6.1 Side-by-side tables and charts:** published vs ours, same metrics, same conditions. Put the absolute difference and the relative difference next to each cell.
- [x] **6.2 Check the qualitative claims**, not only the numbers:
  - 100% capture everywhere
  - more predators means fewer moves and a smaller std
  - the difficulty ranking still < random < linear < linear smart holds in general (and the paper's own exceptions, noted in `paper-summary.md` Table 1, show whether we reproduce them)
  - CCPSO-R vs MAPS: the advantage grows with more predators, smarter prey and bigger worlds
- [x] **6.3 Explain divergences.** Candidate causes to examine:
  - different RNG, so different initial layouts
  - our resolutions of the ambiguities (Q-list)
  - our MAPS differing from the authors' MATLAB version
  - tie-breaking and ordering effects in the fitness
  - the capture detection rule used in Exp. 2
- [x] **6.4 Sensitivity checks (optional but valuable):** vary one ambiguous choice at a time (Eq. 6 vs 7, L1 vs L2 expanse, vicinity size, noise magnitude) and show how much the results move. This gives the analysis an evidence base for "which factors may explain the differences".
- [x] **6.5 State the limitations and what conclusions the replication supports.**
- [x] **6.6 Write the report** with an honest statement that this is a replication and that the algorithm belongs to Sun, Lyu and Shi. Cite the paper and MAPS.

**Cost estimate for 3.x:** per time step, `Ns × Np` fitness evaluations, each with a convex hull over `Ns` points. At 24 predators, 20 individuals and up to 1000 steps per run, that is roughly 480 evaluations per step. Across 2000 runs this is a lot for pure Python, which is why 0.4 recommends a compiled core.

---

## Open questions and decisions (decision log)

Every question now has a decision. **Source** says where the decision comes from, so we can show the teacher which parts the article specifies and which it leaves open:
- **Paper**: the article (text, equation or figure) answers it.
- **Paper (inferred)**: not stated outright, but the article's text or numbers point to it.
- **Assumed**: the article is silent, so we chose a default. These are reported as "information not specified in the article".
- **Paper + assumed**: the article answers part of it, and we filled in the rest.

**Answered** = YES once a decision is recorded, whatever its source.

| # | Question | Where | Source | Decision | Answered |
|---|---|---|---|---|---|
| Q1 | Exact rule for diagonal moves blocked by orthogonal obstacles | Sect. 2, Fig. 2 | Assumed | The article only says orthogonal obstacles are "considered" for diagonal moves, and Fig. 2 shows all four orthogonal cells blocked at once. **A diagonal move is blocked if either of the two adjacent orthogonal cells is occupied** (no corner cutting). Sensitivity: "both" instead of "either". **Evidence:** Fig. 12(c)-(d) shows a prey heading south-east being stopped by one orthogonal predator and moving south, which only happens under "either". **Sensitivity result (v2 baseline):** "both" makes linear and linear smart much easier (4 predators: linear 25.8 vs 43.1, linear smart 55.8 vs 163.0; 8 predators: linear smart 31.6 vs 86.1), the opposite direction from the paper. Keep "either". | YES |
| Q2 | "Available" orthogonal neighbours: are off-map cells excluded? | Sect. 2, Fig. 3 | Paper | Fig. 3 shows it: off-map neighbours are not counted. A corner prey needs 2 predators, an edge prey 3, an open-field prey 4. | YES |
| Q3 | Capture detection under the MAPS definition (Exp. 2) | Sect. 4.2.1, Fig. 13 | Paper + assumed | The article defines it as "the prey's position is occupied by a predator" and argues (Fig. 13) that a predator adjacent to the prey captures it if the prey stays or moves to a common neighbour. **Assumed detection:** after the prey moves, if some predator can legally step onto the prey's cell, it does, and that step counts as the capture. Exp. 1 keeps the encirclement definition. | YES |
| Q4 | Random prey: which moves are possible | Sect. 4 | Paper + assumed | The article says "uniform distribution" over its next position. **Assumed:** uniform over the legal moves among the 8 neighbours (staying still is not an option). The 10% skip rule still applies. | YES |
| Q5 | Linear prey: how "the direction with the minimum number of predators" is counted | Sect. 4 | Assumed | Count predators in the 45° angular sector around the prey centred on each of the 8 directions. Ties: chosen at random among the equally empty headings. **Sensitivity result (v2 baseline):** counting predators in the half-plane ahead of each direction instead of a 45° sector: 4 predators linear 48.0 vs 43.1, linear smart 189.3 (98/100 captured) vs 163.0; 8 predators linear smart 83.1 vs 86.1. Within about 1 standard error of the baseline, so not clearly different. **History of the tie-break:** the first version broke ties by taking the first direction in the order N, NE, E, SE, S, SW, W, NW. With 4 predators, 4 to 6 of the 8 sectors are always empty, so this chose north in 70 of 100 runs, north-east in 17, east in 11 and south-east in 2. The prey was steered into a corner, where capture needs only 2 predators: 63 of 100 captures were in a corner, 47 of them the top-right one. Random tie-breaking removes the bias (22 corner captures, spread over all four corners, 47 captures in the open field) and moves linear smart with 4, 8, 12, 16, 24 predators from 59, 57, 49, 41, 33 to 163, 86, 59, 42, 30 (paper 204, 122, 77, 50, 35) and linear from 36, 27, 22, 21, 18 to 43, 26, 20, 20, 17 (paper 47, 42, 30, 26, 20). The first-in-order rule was an arbitrary assumption that the article does not support; random ties favour no direction. **Random ties are now the baseline**; the first-in-order rule is the variant `heading_tie_first`, and the old results are in `results/v1/`. | YES |
| Q6 | Is the prey in `NND` of `f_repel`? Can a candidate sit on the prey's cell? | Eq. 3 | Paper (inferred) | The article defines `NND` against "all the real predator robots in the other subpopulations", so the prey is **not** included. It also says no collisions are allowed between any robots, so a candidate **cannot occupy the prey's cell** (an illegal position). | YES |
| Q7 | Closure for degenerate hulls (fewer than 3 points, collinear) | Eq. 4 | Assumed | The prey counts as "on the edge" (0.5) if it lies on the segment or equals a hull point, otherwise "outside" (1). Exact integer arithmetic. **Sensitivity result (v2 baseline):** treating degenerate hulls as "outside" (1) changes only 4 predators / linear smart (167.9 vs 163.0, within noise); every other cell tested is identical. Negligible. | YES |
| Q8 | The norm in `f_expanse` | Eq. 5 | Assumed | The article writes the absolute-value bars without a subscript. **Euclidean (L2)**, which matches the Euclidean distance the article states for `NND`. Sensitivity: L1. **Sensitivity result (v2 baseline):** L1 changes some cells a lot and others little. 4 predators: still 17.2 vs 27.8 (paper 30.4), random 43.6 vs 59.0 (paper 49.8), linear 30.3 vs 43.1 (paper 46.9), linear smart 197.6 vs 163.0 (paper 204.1); 8 predators: still 15.3 vs 17.3, random 25.9 vs 34.6, linear 23.3 vs 25.6, linear smart 71.1 vs 86.1. | YES |
| Q9 | Population or sample standard deviation | Eqs. 6, 7 | Assumed | Population std (divide by N). Sensitivity: sample std (divide by N−1, the MATLAB default). **Sensitivity result (v2 baseline):** 4 predators: still 30.6 vs 27.8, random 44.5 vs 59.0, linear 39.2 vs 43.1, linear smart 144.2 vs 163.0; 8 predators: 16.9 vs 17.3, 32.6 vs 34.6, 24.3 vs 25.6, 94.9 vs 86.1. Up to about 25% in one cell, otherwise about 12% or less. | YES |
| Q10 | Bins of Eq. 7, and when Eq. 7 replaces Eq. 6 | Sect. 3.1, Fig. 6 | Paper + assumed | **Bins (Paper, Fig. 6b):** dashed lines along the edges of the prey's cell give a 3×3 grid with the prey's cell in the middle (not counted); axial bins N12, N21, N23, N32; corner bins N11, N13, N31, N33. **Switching (Assumed):** the article only says Eq. 7 replaces Eq. 6 "in such situations". We use Eq. 6, and Eq. 7 whenever Eq. 6 evaluates to 0. At a true capture both are 0. At the Fig. 6a deadlock only Eq. 7 is nonzero. Sensitivity: always Eq. 6, always Eq. 7. **Sensitivity result (v2 baseline):** the choice visibly changes the still and random prey. 4 predators / still: switch 27.8, Eq. 6 only 34.2, Eq. 7 only 61.1 (paper 30.4); 8 predators / still: 17.3, 25.2, 23.8 (paper 22.2). Linear smart with 4 predators: 163.0, 168.1 (97/100 captured), 182.6. Eq. 6 only gives slightly slower still prey than the paper, Eq. 7 only is much too slow. | YES |
| Q11 | `nnd(v)` when the velocity is zero | Eq. 11 | Assumed | The robot stays in place (a zero step). | YES |
| Q12 | Vicinity of the real robot | Eq. 12, Fig. 8 | Paper | Fig. 8: a **5×5 square** centred on the real robot, with a 16-cell boundary ring that `nbn` snaps to. `Tv = 9` is a separate parameter. Near the map edge the vicinity is clipped to the map (assumed; the article doesn't say). | YES |
| Q13 | Initial and re-initialised virtual positions | Sect. 3.2 | Assumed | Uniform random inside the 5×5 vicinity, clipped to the map, duplicates allowed (the "unique virtual positions" test implies duplicates occur). | YES |
| Q14 | Initial velocities | Eq. 8 | Assumed | Zero. The first move of each virtual robot is then driven by the personal-best and global-best attraction terms. **Sensitivity result (v2 baseline):** a random unit initial velocity: 4 predators / random 40.6 vs 59.0, still 28.1 vs 27.8, linear 39.8 vs 43.1, linear smart 143.0 vs 163.0; 8 predators / linear smart 69.5 vs 86.1. Up to about 30%. | YES |
| Q15 | One `r1, r2` per robot or one per coordinate | Eq. 8 | Assumed | The article says "uniformly distributed random numbers", so one scalar pair per robot per update, as written. **Sensitivity result (v2 baseline):** one pair per axis: 4 predators / still 24.4 vs 27.8, random 38.2 vs 59.0, linear smart 154.6 vs 163.0; 8 predators / linear smart 87.9 vs 86.1. Up to about 35% in one cell. | YES |
| Q16 | The real robot's target step is illegal (occupied or blocked) | Eq. 13 | Assumed | The real robot stays where it is for that step. **Sensitivity result (v2 baseline):** the alternative "take the legal step that gets closest to the target, if any gets closer" makes every tested cell easier. 4 predators: random 33.1 vs 59.0, linear 28.2 vs 43.1, linear smart 49.0 vs 163.0; 8 predators: linear 20.2 vs 25.6, linear smart 30.0 vs 86.1 (paper 121.8). The article does not say, and this is the largest effect among the remaining predator-side choices. | YES |
| Q17 | Form and size of the "random noise" (deadlock, local optimum) | Alg. 1 | Assumed | A single random **legal** step in one of the 8 directions, applied to the real robot (deadlock) or to every real robot in index order (local optimum). **Sensitivity result (v2 baseline):** a jump to a random free cell within radius 2: 4 predators / random 51.9 vs 59.0, linear 44.2 vs 43.1, linear smart 163.9 vs 163.0; 8 predators / linear smart 88.3 vs 86.1. Within about 12%. | YES |
| Q18 | What an "iteration" is for the 5 and 10 thresholds, and what a "move" is in the metrics | Sect. 4.1, Alg. 1 | Paper (inferred) | One pass of the `while` loop in Algorithm 1 is one **time step**, and the limit is 1000 time steps, so iteration = time step. "Still for over 5 (or 10) iterations" is read as more than 5 (or 10) consecutive steps without moving. **Moves = time steps until capture.** | YES |
| Q19 | Which t-test | Sect. 4.2.2 | Paper (inferred) | The article says only "t-test". Recomputing a two-sample (Welch) test from the means and standard deviations in Table 2 gives p-values far larger than the published ones, e.g. about 0.2 against 0.0138 (30×30, still, 4 predators) and about 0.003 against 7.4e-5 (150×150, linear, 4). That fits a **paired** test over the shared scenarios. **Primary: paired t-test.** Also report Welch as a check. | YES |
| Q20 | Ties when choosing the subpopulation's global best | Sect. 3.2 | Assumed | The lowest index wins, so the real robot (index 1) takes ties. A new individual replaces its parent when its fitness is not worse (ties accepted), as the article says. **Sensitivity result (v2 baseline):** letting the highest index win ties: 4 predators still 17.9 vs 27.8, random 46.8 vs 59.0, linear 50.0 vs 43.1, linear smart 166.2 vs 163.0; 8 predators 15.4 vs 17.3, 32.9 vs 34.6, 24.1 vs 25.6, 88.1 vs 86.1. Matters mainly for the still prey. | YES |
| Q21 | When the linear prey recomputes its heading | Sect. 4 | Paper (inferred) | The article says the prey recomputes "only when the prey locates on edges of the map", so the heading is recomputed on every step spent on an edge cell. Sensitivity: recompute only when the cell ahead is outside the map. **Sensitivity result (v2 baseline):** with random heading ties this rule has a small effect. 4 predators: linear 53.9 vs 43.1, linear smart 198.3 vs 163.0 (paper 46.9 and 204.1); 8 predators: 26.4 and 85.4 vs 25.6 and 86.1. Across 4, 8, 12, 16, 24 predators, linear smart gives 198, 85, 54, 48, 33 (baseline 163, 86, 59, 42, 30; paper 204, 122, 77, 50, 35), within about 1.4 standard errors of the baseline. **History:** with the old first-in-order tie-break this rule looked like the largest prey-side factor (linear smart with 4 predators 216 vs 59). That was an interaction with the tie-break bias (see Q5), not a real effect, and the earlier conclusion is withdrawn. | YES |
| Q22 | Can the linear prey pick a heading that points off the map | Sect. 4 | Assumed | No: only headings whose next cell is on the map are considered, otherwise the prey could freeze against a wall. Sensitivity: allow all 8 headings. **Sensitivity result (v2 baseline):** allowing off-map headings makes the prey easier. 4 predators: linear 36.7 vs 43.1, linear smart 83.7 vs 163.0; 8 predators: linear smart 34.0 vs 86.1. | YES |
| Q23 | Do personal bests carry over between iterations | Sect. 4.1 | Paper | The article states they do not and says both options performed competitively. Baseline: not inherited. **Sensitivity result (v2 baseline):** inheriting changes the means by about 10% or less in every cell tested (for example 4 predators / linear smart 156.6 vs 163.0; 8 predators / linear smart 91.3 vs 86.1), which agrees with the article's remark. | YES |
| Q24 | What the smart prey does when its way is blocked | Sect. 4 | Paper + assumed | The article says it "moves to an unoccupied neighbor which has the minimum angle distance with its current direction and then it continues its movement in its previous direction". **Baseline:** candidates are the legal moves (free cell, in map, diagonal rule respected), best angle wins, ties go to the first direction in the order N, NE, E, SE, S, SW, W, NW. Heading unchanged afterwards. **Sensitivity results (v2 baseline; linear smart, 4, 8, 12, 16, 24 predators; paper 204, 122, 77, 50, 35):** baseline 163, 86, 59, 42, 30. Any unoccupied in-map neighbour, diagonal rule ignored for the sidestep: 243 (91/100 captured at 4 predators), 145, 95, 74, 59, which is harder everywhere and overshoots the paper at 16 and 24 predators. Random tie-breaking: 170, 79, 64, 43, 27. Ties toward the cell with fewer adjacent predators: 181, 93, 65, 42, 35. Only the unoccupied-neighbour reading changes the difficulty noticeably. Combined with the "wall ahead" heading rule: 261 (98/100 captured at 4 predators), 134, 90, 83, 76; combined with half-plane counting: 218 (95/100), 126, 78, 42, 40. | YES |

### Information the article does not specify (to present to the teacher)

These are the **Assumed** items above. We filled them with the defaults in the table, will keep them in one config file, and will test a few as sensitivity checks:
- Diagonal-move blocking rule (Q1), the detection mechanism under the MAPS definition (Q3), the random prey's move set (Q4), and the linear prey's direction counting (Q5).
- Degenerate convex hulls (Q7), the norm in `f_expanse` (Q8), and the std normalisation (Q9).
- When Eq. 7 replaces Eq. 6 (Q10), and the vicinity at the map edge (Q12).
- PSO details: initial virtual positions and velocities (Q13, Q14), scalar or per-coordinate `r1, r2` (Q15), behaviour when a step is illegal (Q16), the noise (Q17), and tie-breaking (Q20).
- Also missing from the article: the programming language and hardware, the runtime, and the full MAPS algorithm (the authors used code obtained from MAPS's original author).
- Prey details added after the sensitivity runs: when exactly the linear prey recomputes its heading (Q21) and whether it may choose an off-map heading (Q22).

### Sensitivity findings (Experiment 1, 100 seeds per cell, 4 and 8 predators; all swarm sizes for the linear and linear smart prey)

The main result is the baseline built from the choices above. The sensitivity runs change one decision at a time and are reported as an analysis of which unspecified details matter. They were not used to tune the baseline toward the paper's numbers. **They were all rerun after the tie-break change (v2); the first-version runs are in `results/v1/`.**

Raw episodes of every variant are in `results/runs.csv` (experiment `sensitivity`, one `variant` per row group) and are plotted by `analysis.ipynb`. Rerun with `python -m pursuit.sensitivity --variants <names> --predators 4 8 --prey <kinds>`; variant names are listed in `pursuit/sensitivity.py`.

| Group | Decision | Effect on mean moves | Verdict |
|---|---|---|---|
| Prey | Q5 tie-break among equally empty headings | First-in-order vs random: linear smart with 4 predators 59 vs 163 (paper 204); linear 36 vs 43 (paper 47). The first-in-order rule steered the prey into a corner (63 of 100 captures) | Largest artefact found; fixed in the baseline |
| Predator | Q16 illegal step toward the global best | Up to about -70% (4 predators / linear smart 49 vs 163), easier in every tested cell | Matters most among the remaining choices |
| Prey | Q1 either vs both blocked cells | "Both" much easier (4 predators / linear smart 56 vs 163) | Keep "either" (also supported by Fig. 12) |
| Prey | Q22 off-map headings | Easier (4 predators / linear smart 84 vs 163) | Not a candidate explanation |
| Prey | Q24 smart prey blocked behaviour | Unoccupied-neighbour reading: +50% to +95% harder (4 predators 243 vs 163, 24 predators 59 vs 30); tie-breaking within about 15% | Matters only through the unoccupied-neighbour reading |
| Predator | Q8 L1 vs L2 in the expanse | Mixed: 4 predators / still 17.2 vs 27.8, linear smart 198 vs 163 | Matters |
| Predator | Q10 Eq. 6/7 switch | 4 predators / still: 27.8, 34.2, 61.1 | Matters for still and random prey |
| Predator | Q20 tie-breaking for the global best | 4 predators / still 17.9 vs 27.8 | Matters for the still prey |
| Prey | Q5 sector vs half-plane counting, Q21 heading recompute rule | Linear smart with 4 predators 189 and 198 vs 163; within about 1.4 standard errors | Not clearly different (Q21 was the largest effect in v1, an interaction with the tie-break bias) |
| Predator | Q9 std normalisation, Q14 initial velocity, Q15 `r1, r2` | Up to about 35% in single cells | Second-order |
| Predator | Q17 noise, Q23 inherited personal bests, Q7 degenerate hull | About 12% or less | Negligible |

Main conclusions:
- With random heading ties, every prey type is within two standard errors of the paper with 4 predators, and 11 of the 20 cells overall.
- No single variant removes the remaining gap at 8 and 12 predators, where our predators are 20% to 40% faster for the still, linear and linear smart prey.
- With 100 seeds the standard error of a mean with std 40 is about 4 (about 17 for linear smart with 4 predators), so smaller differences are within noise.

Not yet tested: other conditions for the Q10 switch beyond the variants above, and prey behaviour near corners beyond the heading rules already varied.

---

## Suggested order of work

1. Phase 0 (including the figure reading and getting the MAPS paper), then Phase 1.
2. Phase 2, with tests. This is the part that most shapes the behaviour.
3. Phase 3, validated on small cases (3.12, 3.13).
4. Phase 5, Experiment 1, and compare to Table 1.
5. Phase 4 and Experiment 2, if the MAPS paper is available.
6. Phase 6.
