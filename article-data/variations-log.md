# Log of runs and variations

Updated by hand after each run. **Complete** means all 20 cells (4 prey types x 5 swarm sizes) with 100 seeds, as required by `experiment-protocol.md`. Only complete runs enter the plots in `analysis.ipynb`. Gap = mean absolute gap to the paper's Table 1 over the 20 cells (the average moves, in percent); signed gap is negative when our predators are faster.

## Reference

| Run | Stored as | Status |
|---|---|---|
| Baseline (no rule changed; not a variation) | `exp1` / `baseline` | Complete, gap 18.2%, signed -12.9% |
| Baseline copy from the first sensitivity runs | `sensitivity` / `baseline` | Duplicate, ignored |

## Single-rule variations (all complete, ranked by gap)

| # | Variation | Config change | Question | Stored as | Gap | Signed gap |
|---|---|---|---|---|---|---|
| 1 | Smart prey: ties to least crowded cell | `smart_blocked=tie_fewer_predators` | Q24 | `sensitivity` / `smart_tie_fewer` | 16.5% | -11.2% |
| 2 | Eq. 6 only | `uniformity_mode=eq6` | Q10 | `sensitivity` / `eq6` | 17.0% | +3.2% |
| 3 | Inherit pbest | `pbest_inherit=True` | Q23 | `sensitivity` / `pbest_inherit` | 17.2% | -12.8% |
| 4 | Heading: at wall only | `edge_rule=on_wall` | Q21 | `sensitivity` / `edge_on_wall` | 17.3% | -10.4% |
| 5 | Sample std | `std_ddof=1` | Q9 | `sensitivity` / `std_sample` | 17.4% | -15.8% |
| 6 | Hull: outside | `degenerate_edge=False` | Q7 | `sensitivity` / `hull_outside` | 18.1% | -12.8% |
| 7 | Noise radius 2 | `noise_radius=2` | Q17 | `sensitivity` / `noise_r2` | 18.5% | -13.4% |
| 8 | Smart prey: random ties | `smart_blocked=tie_random` | Q24 | `sensitivity` / `smart_tie_random` | 18.5% | -13.2% |
| 9 | Random velocity | `init_velocity=random` | Q14 | `sensitivity` / `vel_random` | 20.1% | -20.1% |
| 10 | r1, r2 per axis | `r_mode=axis` | Q15 | `sensitivity` / `r_axis` | 20.4% | -20.4% |
| 11 | Heading: half-plane | `heading_count=halfplane` | Q5 | `sensitivity` / `count_halfplane` | 21.0% | -15.5% |
| 12 | Smart prey: any free cell | `smart_blocked=unoccupied` | Q24 | `sensitivity` / `smart_unoccupied` | 21.8% | +0.9% |
| 13 | Heading ties: first in order | `heading_tie=first` | Q5 | `sensitivity` / `heading_tie_first` | 22.3% | -17.0% |
| 14 | Ties: last index | `gbest_tie=last` | Q20 | `sensitivity` / `tie_last` | 22.6% | -19.6% |
| 15 | Expanse L1 | `expanse_norm=l1` | Q8 | `sens1000` / `expanse_l1` (seeds 1 to 100 used) | 26.8% | -26.7% |
| 16 | Off-map headings | `heading_in_bounds=False` | Q22 | `sensitivity` / `heading_any` | 29.7% | -24.4% |
| 17 | Best legal step | `illegal_step=best_legal` | Q16 | `sens1000` / `step_best_legal` (seeds 1 to 100 used) | 36.4% | -36.4% |
| 18 | Diagonal: both cells | `diag_rule=both` | Q1 | `sensitivity` / `diag_both` | 38.5% | -38.5% |
| 19 | Eq. 7 only | `uniformity_mode=eq7` | Q10 | `sensitivity` / `eq7` | 46.4% | +13.8% |

Notes:
- "Smart prey: ..." variations change only the linear smart prey's sidestep when its straight path is blocked (Q24). They have nothing to do with the number of predators. `smart_tie_fewer` breaks ties in direction by choosing the cell with the fewest adjacent predators.
- The baseline is 18.2%, so ranks 1 to 8 are within about 2 points of it, which is probably within the noise of 100 seeds per cell.
- The heading and smart-prey rules (ranks 1, 4, 8, 11, 12, 13, 16) gave results identical to the baseline for the still and random prey in every cell, so they only change the linear prey types. `diag_both` changes all prey types, which means the diagonal rule also affects predator moves.
- The older copies `sensitivity` / `expanse_l1` and `sensitivity` / `step_best_legal` (4 and 8 predators only) are superseded by the 1000-seed runs and ignored.

## Combined variations (all complete, ranked by gap)

| Variation | Stored as | Gap | Signed gap |
|---|---|---|---|
| Smart prey: any free cell + Heading: half-plane | `smart_unoccupied+count_halfplane` | 16.4% | -8.4% |
| Heading: half-plane + Heading: at wall only | `count_halfplane+edge_on_wall` | 23.2% | -4.9% |
| Smart prey: any free cell + Heading: at wall only | `smart_unoccupied+edge_on_wall` | 25.4% | +5.0% |
| Smart prey: any free cell + half-plane + at wall only | `smart_unoccupied+count_halfplane+edge_on_wall` | 36.4% | +14.2% |
| Heading: half-plane + Diagonal: both | `count_halfplane+diag_both` | 38.5% | -38.5% |
| Heading: half-plane + at wall only + Diagonal: both | `count_halfplane+edge_on_wall+diag_both` | 38.5% | -38.5% |
| Heading: at wall only + Diagonal: both | `edge_on_wall+diag_both` | 38.6% | -38.6% |

Gap by prey type for the closest combination (Smart prey: any free cell + Heading: half-plane): still 18.1%, random 11.7%, linear 27.8%, linear smart 8.0%. It is the closest run on linear smart, and worse than the baseline on linear (22.8%). Combinations with `diag_both` behave like `diag_both` alone.

## Chronology

1. 22 Nov: baseline, full grid (`exp1`).
2. 22 Nov: first sensitivity analysis, about 25 variants at 100 seeds, partial coverage (4 and 8 predators, some prey types only).
3. 30 Nov: `step_best_legal` and `expanse_l1`, full grid at 1000 seeds (`sens1000`).
4. 30 Nov: the 9 uniform predator-side variations completed to the full grid (`eq6`, `eq7`, `std_sample`, `hull_outside`, `vel_random`, `r_axis`, `noise_r2`, `tie_last`, `pbest_inherit`).
5. 30 Nov: the other 8 single-rule variations completed to the full grid (`diag_both`, `count_halfplane`, `heading_any`, `edge_on_wall`, `heading_tie_first`, `smart_unoccupied`, `smart_tie_random`, `smart_tie_fewer`).
6. 30 Nov: the 7 combined variations completed to the full grid.

## Plots

The line plot shows the paper, the baseline and the top 3 runs by gap over the 20 cells: Smart prey: any free cell + Heading: half-plane (16.4%), Smart prey: ties to least crowded cell (16.5%) and Eq. 6 only (17.0%). The bar plot shows the paper against the closest run. A table in the notebook gives the gap per prey type. Both plots are in `analysis.ipynb`.

## Next to decide

- Whether to keep ranking over all 20 cells or per prey type: the top runs differ from the baseline only on a few prey types.
- Whether to add untried rules or combine the top ones (for example `smart_tie_fewer` with `eq6`); none queued.
