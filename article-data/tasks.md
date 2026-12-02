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

## Open questions and decisions

The decision log (Q1 to Q24, the items the article does not specify, and the sensitivity findings) is in [questions.md](questions.md).



---

## Suggested order of work

1. Phase 0 (including the figure reading and getting the MAPS paper), then Phase 1.
2. Phase 2, with tests. This is the part that most shapes the behaviour.
3. Phase 3, validated on small cases (3.12, 3.13).
4. Phase 5, Experiment 1, and compare to Table 1.
5. Phase 4 and Experiment 2, if the MAPS paper is available.
6. Phase 6.
