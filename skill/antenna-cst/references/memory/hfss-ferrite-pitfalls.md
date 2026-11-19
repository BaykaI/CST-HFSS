---
name: hfss-ferrite-pitfalls
description: "How to model gyrotropic ferrite (Faraday phase shifter) in HFSS 2024 R2 via PyAEDT — bias syntax that works, units traps, 2-mode ports, verified vs CST (28.10.2026)"
metadata:
  node_type: memory
  type: project
  originSessionId: 0d8339a5-f683-4826-8340-7a4b2238ef28
  modified: 2026-10-28T16:45:08.562Z
---

Faraday phase shifter Ka (article microwave-e.ru «Модернизация антенной решётки»): project `C:\Users\koste\HFSS\Faraday_PS_Ka34.aedt`
(designs Faraday_Ka34 = rod, Faraday_PW = plane-wave Floquet reference), scripts `scripts/faraday_ka_*.py`, results `results_faraday_ka\`.

**What works (verified against CST 2024 and Polder theory):**
- Material: `odefinition_manager.AddMaterial([... "saturation_mag:=", "2200gauss", "lande_g_factor:=", "2", "delta_H:=", "20Oe"])`
  — value is 4πMs (gauss or tesla both OK; a unitless "2200" breaks the solve).
- Bias: `oboundary.AssignMagneticBias(["NAME:MagBias","IsUniformBias:=",True,"Bias:=","79.58","XAngle:=","0deg",...,"Objects:=",["ferrite"]])`
  — **Bias must be a plain number in A/m**: with "79.58A_per_meter" or a design variable HFSS logs
  «unexpected unit type on Internal Bias» and the field is silently ignored (no gyrotropy). Angles are tensor-CS rotations
  (docs): 0/0/0 = +z, XAngle 180 = −z, (0,90,0) = +x. Variables in angles are rejected.
- Remanent (latched) state = Ms·|m| with Hin = 1 Oe (79.58 A/m): HFSS uses the saturated Polder tensor at any H, same as
  the CST recipe. Plane-wave Floquet test: 64–81° vs theory 72–78°.
- Two-mode wave ports in a square guide: build props with `hfss._create_boundary(name, props, "Wave Port")`, Modes dict with
  IntLine Start/End as **numeric** "mm" strings (expressions like "-s/2" fail), AlignmentGroup 1, UseLineModeAlignment True.
- `SolutionData.get_expression_data(expr, "real"/"imag")` returns (x, y); `data_real` does not exist in PyAEDT 1.6.
- `create_linear_count_sweep(name=...)` may produce "Sweep_XXXX" — look the name up in `existing_analysis_sweeps`.
- AEDT drops the gRPC link after a license hiccup ("Удаленный хост принудительно разорвал…"); reconnect with new_desktop=True, remove_lock=True.
- **Distributed sweep hang (28.10.2026):** after a few runs HFSS «Solving Distributed» (local MPI) died with «Unable to create child
  process hf3d / launch of solvers via MPI failed»; the next state sat forever at sweep start with 0 % CPU. Fix: `analyze_setup(...,
  cores=8, tasks=1, use_auto_settings=False)` (single process, no MPI). If the desktop then says «Simulation ... is already running»,
  call `hfss.stop_simulations(clean_stop=False)` first. Check for the hang with process CPU time (not growing) + pyaedt log.
- **New material via odefinition_manager is invisible to PyAEDT's cache**: `create_box(material="LiFerriteSat")` silently gives
  vacuum → «Magnetic Bias can only be assigned to Ferrite 3D objects». After AddMaterial call `h.materials._load_from_project()`
  and set `obj.material_name` explicitly. Transverse bias +x = angles (0, 90°, 0).
- `edit_sources` fails in designs with MagBias (PyAEDT lists bias as a source) → `osolution.EditSources([[...], ["Name:=","P1:1","Magnitude:=","1W","Phase:=","0deg"], ...])`.
- Far-field data: `post.get_solution_data(["rEX","rEY","GainTotal"], setup_sweep_name=<discrete sweep with saved fields>,
  domain=<sphere>, report_category="Far Fields", primary_sweep_variable="Theta", variations={"Freq":[..],"Phi":[..],"Theta":["All"]})`.
- A failed boolean leaves an «Unclassified» object; `object_names` doesn't list it and new bodies get `_1/_2` suffixes → clear
  all groups via `oeditor.GetObjectsInGroup("Unclassified")` + Delete. Refresh ids (`refresh_all_ids`) before picking faces
  after booleans, and never assign Radiation to internal faces (rod/air interface) → «internal radiation boundary».
- Element physics (28.10.2026): dielectric rod (ε10, Ø2) launched from a dielectric-filled metal guide reflects −8…−12 dB;
  any air gap between ceramic and metal (counterbore, flare) → air-gap effect, section goes below cutoff, |Γ| ≈ 0 dB.
  Fix that worked: rod collar Ø3,2 outside the flange (−11…−23 dB); square→round: same-ε round neck (Ø1,64) then ε step.
- **Array cell (29.10.2026):** a cylindrical housing inside a square Floquet cell leaves slots between neighbours → slot
  waveguide resonances (27 dB loss); make the housing fill the cell. Two air regions (front/back) each need their own
  lattice pairs or the Floquet port fails («perimeter must be covered by primary/secondary»). Dense dielectric-rod layer
  (collar Ø ≥ 2,4 in 4,85 pitch) has narrow guided-mode resonances that move with collar size; Ø2,8×1 pushed it to 36 GHz.
  Stop a stuck solve via `hfss.stop_simulations()` (killing python processes is refused by the sandbox).
- **Element matching found 31.10.2026:** in the Floquet cell a λ/4 step Ø2,4×1 (ε10) right at the flange plus collar
  Ø2,7×1 gave |Γ| ≤ −15 dB over 32,4–35,3 GHz and IL ≤ 1,5 dB over 32–36 GHz; ε5/ε7 inserts between cone and collar,
  longer cone, blunter tip all made it worse. Interpolating sweep sometimes fails for one state → retry as Discrete.
- **Manufacturability (31.10.2026):** a radial air gap of only 0,01 mm between ε10 ceramic and the bore wall ruins
  matching (|Γ| median −23 → −13 dB; 0,02 mm → −8 dB), and a monotonic re-profile (Ø2,2 everywhere) without retuning
  is worse too. Working idea: metallize the ceramic's side surface (fired Ag, like the ferrite rod) so the waveguide wall
  is the plating; bores become plain round holes with clearance; parts = pin (cone+collar+flange step), insert, neck.
  ε tolerance: 9,7 hurts (|Γ| max −5,9 dB), 10,3 is fine → specify ε 10 ± 0,2. Without the absorber, cross-pol worst
  −16,7 dB (≤ −20 dB over 93 % of band). Shorter cones (12, 9 mm) were worse at normal AND oblique incidence.
- PyAEDT: `add_material` is skipped when the material exists, so an ε variant silently reuses the old value — always set
  `permittivity` on `h.materials[name]`. Floquet ports with 2 modes are invalid once a grating lobe enters the band
  (sinθ ≥ λ/a − 1): for a = 4,85 mm the 60° scan breaks above 33,1 GHz. Scan at 30° shows blindness dips (≈10 dB) near
  32 and 34,6 GHz from the rod layer.

- `export_3d_model` (STEP) fails with a vague «command execution error» when the file name is Cyrillic — export with
  a Latin name and rename afterwards. Don't export into a folder other scripts use for results (`step/` held json).
- Metallized ceramic check (31.10.2026): `"gap_c":0.02,"met":1` (Perfect E on ceramic side faces) → median |Γ| −21,7 dB
  vs −22,8 ideal and −7,8 bare; 0,05 mm → −16,6 dB. Longer cone 24 mm helps the 30° scan dip but adds a 30 dB normal-
  incidence resonance — keep 18 mm.

**Physics trap:** rotation from |S21yx|/|S21xx| is folded mod 90°/180°. Rod 1,45×1,45 mm ε15, 4πMr 2200 G at 34 GHz gives
7,2°/mm (CST = HFSS), so Lf 25 mm = 180° rotation = 360° CP phase; folded it looked like «no effect». Unfold with an Lf scan.
Polder plane-wave estimate overestimates the filled guide ≈3× near cutoff (f/fc 1,27).

Related: [[pyaedt-setup-quirks]], [[ferrite-ps-kit]], [[cst-python-quirks]].

**Long runs (01.11.2026):** Maxwell 3D Transient with vector hysteresis (descending-branch BH curve) on rod+yokes with
0,25 mm length mesh = 300k tets → ~3 min/step, 200 steps ≈ 10 h. I launched it blind and the user was unhappy.
ALWAYS do a 3–5 step trial first, measure time/step, coarsen mesh (0,5 mm is enough for segment-averaged Mz), and check
progress (profile file `Name='Time - …'`) in the first 10–15 min instead of waiting for the completion notification.
- **Pulse control (01.11.2026):** Maxwell Transient + descending-branch BH = vector hysteresis; staircase after one reset
  is valid (wipe-out; ±5 G vs separate cycles). Yokes of the rod's own Li ferrite with smaller cross-section (1,74 vs
  2,10 mm²) hold only 0,9 Mr → 325°. LiZn-ferrite yokes (4πMs 4000) push the rod to 1,08 Mr → Lf 26 mm gives ≥ 360° over
  32–36 GHz, 5 bit all codes, pulse tolerance ±0,13 A·turn. If a script dies before release_desktop the project stays
  open — attach with `aedt_process_id`; killing AEDT processes is refused by the sandbox.
- **Unified Maxwell→HFSS project (19.11.2026, FV_Faraday_Ka34_edinyi.aedt):** HFSS design added into the Maxwell project;
  link = project dataset. AEDT gotchas: MagBias "Bias" ignores expressions (stored as 0); project variable defined as
  pwl($ds,$Tp) is rejected, but ferrite saturation_mag = "pwl($ds_Mabs, $Tp)*1gauss" is accepted → parametric on $Tp works.
  Sign of M: keep bias +z, use |M| and read T_LL for M<0, T_RR for M>0 (T_RR(−M) = T_LL(+M)); insert the zero-crossing
  point into the |M| dataset or interpolation across zero is wrong. Output vars can't reference project vars; atan2 is
  stored in radians (displayed deg) → wrap with +2*pi, export ×180/π. Maxwell parametric saves fields only for the
  nominal → take 4πM = FluxLinkage/(N·A) (matched field to 0,03 %); Maxwell output vars can't use pwl(dataset, transient qty).
  Dynamic result: 2 V/40 turns → ~140 G/µs, 0–360° at 34 GHz by Tp ≈ 0…33 µs after −8 V/10 µs reset; 6 µs pause too short
  (residual current, ~3 µs dead time).

**Pulse reset volt-seconds (19.11.2026):** Maxwell pulse_dyn starts with the rod at +4πMs (≈ +2930 G). Full reset to −Ms needs ≈ 50 V·µs on 40 turns (ΔΨ = 2·Ms·A·N + IR drop). −10 V × 4 µs (40 V·µs) left the rod at +160 G, which made the whole 10 V run useless. Use −10 V × 8 µs (or −8 V × 10 µs). At +10 V the rod goes from −Ms to +Ms in ≈ 5 µs, so the Tp range is 0…6 µs. Check 4πM vs time at Tp = 0 before trusting the sweep.
