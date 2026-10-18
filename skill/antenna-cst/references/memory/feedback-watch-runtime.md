---
name: feedback-watch-runtime
description: "Always track CST run time - estimate before launch, check the solver's time estimate in the first minutes, avoid parallel oversubscription, use fast scouting models"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 840aaf6e-1a11-4b94-867e-2d0ce2a24745
  modified: 2026-10-14T10:33:07.567Z
---

Always keep an eye on calculation time. Estimate cost before launching, check the solver's predicted time within the first few minutes, and tell the user if a run is long.

**Why:** On 14.10.2026 three full-feed Vivaldi models (cable + balun + ferrites, 0.45 ps time step, 58k steps) ran in parallel with 16 threads each on a 16-core Ryzen 9 7950X. CST predicted 6400 s each. The user noticed it first and asked whether to optimize; they were stopped after about 25 min.

**How to apply:**
- Before launching CST, estimate cells and time step. Small features (cable 0.3 mm, rim spheres) shrink the step.
- Run TD solvers sequentially with all cores, not in parallel. 3×16 threads on 16 cores gives no speed gain and makes each run about 3× longer.
- For size and shape scouting, use a simplified model: an ideal feed (two-wire line, quarter-model symmetry, renormalized to 50 Ω; [[viv12kv-hv-vivaldi]] vivlib.build ≈ 1 min). Use the detailed feed only for checking the chosen variant.
- Within the first 5–10 min of a run, read the solver's predicted time in output.txt or the CST window and report it.
- Also: the machine has an RTX 4070 SUPER, but CST GPU acceleration is turned off.

Related: [[cst-python-pitfalls]], [[cst-dc-cluster]].
