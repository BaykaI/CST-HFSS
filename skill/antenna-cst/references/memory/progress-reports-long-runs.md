---
name: progress-reports-long-runs
description: "For every long CST/HFSS/Maxwell run, report progress to the user every 5 minutes via a Monitor (user explicitly asked to always do this)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 0d8339a5-f683-4826-8340-7a4b2238ef28
  modified: 2026-11-01T08:45:40.549Z
---

On any big CST / HFSS / Maxwell calculation (anything longer than ~10 min), report progress to the user every 5 minutes
while it runs: a short line with how far it is (time step N of M, states/levels done of total, ports/frequencies), the
current pace and the expected finish time, plus any error lines.

**Why:** 01.11.2026 the user said «сейчас ты даешь отчеты каждые 5 минут во время расчета, занеси в память, так очень удобно
и я хочу чтобы всегда так было при больших расчетах CST HFSS». Before that I had launched a Maxwell transient blind and only
noticed after 4,5 h that it would take 10 h.

**How to apply:**
- Before the full run, do a short trial (a few steps/one state) to measure time per step and give an ETA up front.
- Launch the run with Bash `run_in_background`, then arm a `Monitor` with a loop `sleep 300; echo "<time> <progress> <errors>"`
  (timeout 30 min, re-arm on expiry while the run is still going). Progress sources: Maxwell transient — the
  `*.profile` file in `<project>.aedtresults/<design>.results` (`Name='Time - …s'`); HFSS/CST — my own log lines
  per state/level (`grep -c готово`), CST — the solver log / result files.
- The filter must also catch failures (Traceback, Error, MSG), so silence never hides a crash.
- After each event, answer in 1–2 sentences in Russian: progress, pace, ETA; flag at once if the pace is worse than the trial.

Related: [[hfss-ferrite-pitfalls]], [[antenna-cst-user-rules]].

03.11.2026: интервал 30 мин вместо 5 («отчеты не раз в 5 а раз в 30 давай»), затем в тот же день 15 мин («Отчеты 15 минут»). Окончание и ошибки — сообщать сразу.
