p = r"C:\WORK\antenna_check\sweep2.py"
s = open(p, encoding="utf-8").read()
old = '\'  Print #f, "signal_vol=" & Solid.GetVolume("Antenna:Signal")\n\''
new = ('\'  On Error Resume Next\n\'\n'
       '            \'  Print #f, "nshapes=" & Solid.GetNumberOfShapes\n\'\n'
       '            \'  Print #f, "signal_vol=" & Solid.GetVolume("Antenna:Signal")\n\'')
if "nshapes" not in s:
    s = s.replace(old, new, 1)
    s = s.replace('\'  Print #f, "ground_vol=" & Solid.GetVolume("Antenna:Ground")\n\'',
                  '\'  Print #f, "ground_vol=" & Solid.GetVolume("Antenna:Ground")\n\'\n'
                  '            \'  On Error GoTo 0\n\'', 1)
    open(p, "w", encoding="utf-8").write(s)
print("nshapes present:", "nshapes" in open(p, encoding="utf-8").read())
