p = r"C:\WORK\antenna_check\dcsweep_test.py"
s = open(p, encoding="utf-8").read()
if "SetSimulationType" not in s:
    s = s.replace('  With ParameterSweep\n    .DeleteAllSequences',
                  '  With ParameterSweep\n    .SetSimulationType "Frequency"\n    .DeleteAllSequences')
    open(p, "w", encoding="utf-8").write(s)
print("SetSimulationType present:", "SetSimulationType" in open(p, encoding="utf-8").read())
