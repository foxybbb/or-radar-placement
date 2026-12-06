# Optimal placement of distributed 60 GHz radar modules on a mobile robot

## Model in one paragraph

Candidate mounting poses `p = (j, psi)` (point on the body outline × yaw) are binary variables `x_p`.
Two installed modules form a virtual aperture; its effective baseline `B_pqd` towards a point `s_d` sets the
resolution `Δθ ≈ κ / B`. The problem is bi-objective: minimise cost `Σ c_p x_p` and maximise the guaranteed
baseline `η` over the critical sector ahead. It is a location set covering problem (LSCP) with a cost-bottleneck
objective, solved exactly by the ε-constraint method: for each level ε the cheapest layout with `η ≥ ε` (followed by a lexicographic step that maximises η at that cost) is a
0-1 covering MILP (formulation **F2**, pair variables `y_pq`). The textbook formulation **F1** uses one
variable per pair and direction and is kept for comparison.

## Results (synthetic 0.8 × 0.6 m body, not the real robot)

| Instance | Modules | η, m |
|---|---|---|
| Base, 168 poses (5 cm grid, 3 yaws) | 7 | 0.44 |
| 84 poses (10 cm grid) | 8 | 0.27 |
| 280 poses (5 yaws) | 6 | 0.48 |
| Critical sector ±20° | 6 | 0.44 |
| Triple coverage in the sector | 9 | 0.44 |
| Field of view ±35° | 9, 10, 11 | 0.31, 0.35, 0.37 |
| Body 1.2 × 0.8 m | 7, 9 | 0.42, 0.59 |

| Poses | F1 variables `s_pqd`, d in C | F1: one point | F2: whole front |
|---|---|---|---|
| 84 | 1,592 | 5.2 s | 2.3 s |
| 168 | 7,753 | 113.5 s | 5.3 s |
| 280 | 23,938 | 34.1 s | 21.8 s |

With 7 modules and η = 0.44 m, the predicted resolution ahead (from the baseline proxy, not yet validated) is about 0.6° (phase-coherent, κ = λ) to 3.5°
(κ = ΔR), against about 57° for a single module. Solver: HiGHS via `scipy.optimize.milp`.

Sensitivity: the result "7 modules" holds for 72 directions (5° grid) on the 1.5 m ring. On a 1° grid the exact front is 8 : 0.32 m, 9 : 0.42 m, 11 : 0.44 m; with a field of view of ±35° the minimum is 9 modules, with ±20° 13 to 17. The ±45° field of view is an assumption.

## Repository layout

| Path | Content |
|---|---|
| `03_prototype/proto_placement.py` | Geometry (visibility, near-field pair baselines) and the F1 / F2 MILP formulations |
| `03_prototype/scaling_proto.csv` | Problem size and solve time, F1 vs F2 (84 / 168 / 280 poses) |
| `03_prototype/front_variants*.csv` | Pareto fronts for design variants (grid, field of view, body size, sector) |
| `03_prototype/physics_scales.csv` | λ/B, ΔR/B, far-field distance, grating lobes |
| `03_prototype/verify_placement.py` | Independent checks: exact body occlusion, exact front (distinct ε levels + lexicographic step), dense coverage check |
| `03_prototype/verify_*.csv` | Exact fronts for 12 variants (incl. 2° / 1° direction grids, rings 0.75 / 5 m), field-of-view sweep, coverage of a 7-module layout off the design ring |
| `03_prototype/fig_proto_front.png` | Cheapest covering layout and cost–η fronts |
| `04_diagrams/diagrams.py` | Script that draws the explanatory diagrams |
| `04_diagrams/*.png` | Diagrams: module, virtual aperture, robot geometry, model sets, objective plane with ε level |

`proto_placement.py` provides `build_instance`, `solve_F1` and `solve_F2`; the CSV files are the outputs of
prototype runs with these functions.

## Running

```bash
pip install -r requirements.txt
# cheapest layout with guaranteed baseline >= 0.3 m on the 168-pose instance (prints cost 7)
python -c "import sys; sys.path.insert(0, '03_prototype'); import proto_placement as pp; I = pp.build_instance(step=0.05); r = pp.solve_F2(I, 0.3); print(round(r['cost']), r['status'])"
cd 04_diagrams && python diagrams.py
```
