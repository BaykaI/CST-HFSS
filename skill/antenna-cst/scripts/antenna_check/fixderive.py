p = r"C:\WORK\antenna_check\parrun.py"
s = open(p, encoding="utf-8").read()
old = '''    z = p["L_return"] * math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z + 3.0), 1)'''
new = '''    z = p["L_return"] * math.cos(math.radians(p["alpha_return"]))
    # clearance must account for both copper widths, otherwise wider ground strips
    # trip the macro's "signal and ground copper touch" guard
    need = z + p["w_gnd"] / 2.0 + p["w_arm"] / 2.0 + 1.5
    p["L_feed"] = round(max(49.0, need), 1)'''
if old in s:
    s = s.replace(old, new); open(p, "w", encoding="utf-8").write(s)
print("derive fixed:", "need = z +" in open(p, encoding="utf-8").read())
